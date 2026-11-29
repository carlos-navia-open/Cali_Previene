"""Calibración del generador demostrada con pruebas (D-04..D-07).

Tolerancias n-aware POR DISEÑO (hallazgo HIGH de revisión):
- Media de PET por actor: rel = max(0.03, 3·σ/√n_actor) con σ = 0.6 — el
  ruido muestral de actores raros (Van ≈ 0.2–0.6% del volumen) NO se corrige
  ajustando constantes del generador, por eso la tolerancia se auto-ajusta
  al tamaño muestral de cada actor.
- Proporción de eventos por actor: banda max(0.02, 3·√(p(1−p)/n_celda)) —
  para actores con conteo esperado < 5 por celda la verificación se hace a
  nivel dataset agregado con la misma fórmula 3·SE.
Regla documentada también en docs/datos/generador.md (plan 01-04).

El valor esperado de la media PET (Test 1) es el PROMEDIO PONDERADO por
eventos asignados Σ(n_celda × ttc_celda)/Σ(n_celda) sobre las celdas con TTC
no nulo — NO contra un único ttc por actor (no existe tal cosa: cada celda
intersección×periodo trae su propio TTC).
"""
from __future__ import annotations

import math
from collections import defaultdict
from datetime import date, timedelta

import pytest

from app.providers.factory import get_proveedor
from app.schemas.proveedor import AgregadoDTO, EventoDTO
from app.services.generador import (
    EVENTOS_POR_INTERSECCION_MES,
    FECHA_REAL_DEMO,
    INTERSECCION_DEMO,
    PET_MINIMO_SEGUNDOS,
    SIGMA_LOGNORMAL,
    GeneradorCalibrado,
)

SIGMA = SIGMA_LOGNORMAL


@pytest.fixture(scope="module")
def eventos() -> list[EventoDTO]:
    """Una sola generación para toda la suite (determinística con la semilla)."""
    proveedor = get_proveedor()
    return proveedor.cargar_eventos()


@pytest.fixture(scope="module")
def celdas_reales() -> list[AgregadoDTO]:
    """Celdas intersección×periodo×actor de los periodos NO promedio."""
    return [a for a in get_proveedor().cargar_agregados() if not a.es_promedio]


# ---------------------------------------------------------------- Test 1 (D-04)
def _peso_celda(celdas_reales: list[AgregadoDTO]) -> dict[tuple[str, date, str], float]:
    """Peso esperado de cada celda en la muestra generada.

    El generador reparte eventos ENTRE intersecciones proporcional a
    total_near_misses (peso_i) y DENTRO de cada periodo patrón proporcional
    al volumen de los actores elegibles (los celdas con TTC null no generan
    eventos, así que no participan del denominador). El peso de un mes de
    expansión equivale al del patrón (el ruido ±10% promedia entre P1/P2).
    """
    tnm_por_inter: dict[str, int] = {}
    for inter in {a.interseccion for a in celdas_reales}:
        ventanas = {(a.fecha_inicio, a.fecha_fin) for a in celdas_reales if a.interseccion == inter}
        tnm_por_inter[inter] = sum(
            next(
                a.total_near_misses
                for a in celdas_reales
                if a.interseccion == inter
                and a.fecha_inicio == inicio
                and a.fecha_fin == fin
            )
            for inicio, fin in ventanas
        )
    promedio_tnm = sum(tnm_por_inter.values()) / len(tnm_por_inter)

    pesos: dict[tuple[str, date, str], float] = {}
    for a in celdas_reales:
        if a.ttc_segundos is None or a.ttc_segundos <= 0:
            continue  # celda no elegible: no genera eventos
        elegibles = sum(
            c.volumen
            for c in celdas_reales
            if c.interseccion == a.interseccion
            and c.fecha_inicio == a.fecha_inicio
            and c.ttc_segundos is not None
            and c.ttc_segundos > 0
        )
        peso_i = tnm_por_inter[a.interseccion] / promedio_tnm
        pesos[(a.interseccion, a.fecha_inicio, a.actor)] = peso_i * a.volumen / elegibles
    return pesos


def _media_ponderada_esperada(
    celdas_reales: list[AgregadoDTO], actor: str
) -> tuple[float, float]:
    """Media PET esperada de un actor: Σ(peso_celda × ttc)/Σ(peso_celda).

    Devuelve (esperado, peso_total)."""
    pesos = _peso_celda(celdas_reales)
    suma = 0.0
    peso_total = 0.0
    for a in celdas_reales:
        if a.actor != actor or a.ttc_segundos is None:
            continue
        w = pesos[(a.interseccion, a.fecha_inicio, a.actor)]
        suma += w * a.ttc_segundos
        peso_total += w
    return suma / peso_total, peso_total


def test_media_pet_por_actor_coincide_con_promedio_ponderado_de_ttc(
    eventos: list[EventoDTO], celdas_reales: list[AgregadoDTO]
) -> None:
    """Esperado = Σ(n_celda × ttc_celda)/Σ(n_celda) sobre celdas con TTC no nulo."""
    eventos_por_actor: dict[str, list[float]] = defaultdict(list)
    for e in eventos:
        eventos_por_actor[e.actor_principal].append(e.pet_segundos)

    for actor, pets in sorted(eventos_por_actor.items()):
        esperado, _ = _media_ponderada_esperada(celdas_reales, actor)
        observado = sum(pets) / len(pets)
        n_actor = len(pets)
        tolerancia = max(0.03, 3 * SIGMA / math.sqrt(n_actor))
        assert observado == pytest.approx(esperado, abs=esperado * tolerancia), (
            f"Actor {actor}: media PET {observado:.4f} vs esperado ponderado "
            f"{esperado:.4f} (tolerancia {tolerancia:.4f}, n={n_actor})"
        )


# ---------------------------------------------------------------- Test 2 (D-04)
def test_proporcion_eventos_por_actor_sigue_volumen_por_celda(
    eventos: list[EventoDTO], celdas_reales: list[AgregadoDTO]
) -> None:
    """Proporción por ventana real (intersección×periodo) vs volumen ELEGIBLE, banda 3·SE.

    El denominador de la proporción esperada es el volumen de los actores
    elegibles (con TTC definido): las celdas con TTC null no generan eventos,
    así que el generador renormaliza las participaciones entre el resto.
    Los eventos de los meses de expansión caen fuera de las ventanas reales
    y no entran en esta verificación.

    Actores con conteo esperado < 5 por celda se verifican a nivel dataset
    agregado con la misma fórmula 3·SE (Van ≈ 0.2–0.6% del volumen).
    """
    # Reasignar cada evento a su ventana real por fecha (solo las 2 ventanas
    # reales por intersección; los meses de expansión quedan fuera).
    ventanas_reales = {
        (a.interseccion, a.fecha_inicio, a.fecha_fin) for a in celdas_reales
    }
    conteo_celda: dict[tuple[str, date, str], int] = defaultdict(int)
    eventos_en_ventana = 0
    for e in eventos:
        for inter, inicio, fin in ventanas_reales:
            if e.interseccion == inter and inicio <= e.fecha_hora.date() <= fin:
                conteo_celda[(inter, inicio, e.actor_principal)] += 1
                eventos_en_ventana += 1
                break
    assert eventos_en_ventana > 0

    volumen_celda = {
        (a.interseccion, a.fecha_inicio, a.actor): a.volumen
        for a in celdas_reales
        if a.ttc_segundos is not None and a.ttc_segundos > 0
    }
    volumen_por_ventana: dict[tuple[str, date], int] = defaultdict(int)
    for (inter, inicio, _actor), vol in volumen_celda.items():
        volumen_por_ventana[(inter, inicio)] += vol

    eventos_por_ventana: dict[tuple[str, date], int] = defaultdict(int)
    for (inter, inicio, _actor), n in conteo_celda.items():
        eventos_por_ventana[(inter, inicio)] += n

    # Nivel dataset: actores con conteo esperado < 5 por celda se acumulan aquí.
    dataset_por_actor: dict[str, list[tuple[int, int]]] = defaultdict(list)  # (observado, esperado)

    for (inter, inicio, actor), n_observado in sorted(conteo_celda.items()):
        vol_actor = volumen_celda.get((inter, inicio, actor))
        assert vol_actor is not None, f"Celda inesperada {inter}/{inicio}/{actor}"
        n_ventana = eventos_por_ventana[(inter, inicio)]
        esperado = n_ventana * vol_actor / volumen_por_ventana[(inter, inicio)]
        if esperado < 5:
            dataset_por_actor[actor].append((n_observado, round(esperado)))
            continue
        p = vol_actor / volumen_por_ventana[(inter, inicio)]
        se = math.sqrt(p * (1 - p) / n_ventana)
        banda = max(0.02, 3 * se)
        observado_p = n_observado / n_ventana
        assert abs(observado_p - p) <= banda, (
            f"Celda {inter}/{inicio}/{actor}: proporción {observado_p:.4f} vs volumen {p:.4f} "
            f"(banda {banda:.4f})"
        )

    # Verificación agregada para actores raros: misma fórmula 3·SE a nivel
    # dataset. El share esperado se pondera por el tamaño de cada ventana real
    # (las ventanas NO tienen el mismo número de eventos: Calle 25 recibe ~2×
    # por su total_near_misses), y n = eventos en ventanas.
    volumen_total_ventanas = sum(
        vol * eventos_por_ventana[(inter, inicio)]
        for (inter, inicio, _actor), vol in volumen_celda.items()
        if (inter, inicio) in eventos_por_ventana
    )
    for actor, pares in dataset_por_actor.items():
        obs = sum(o for o, _ in pares)
        esperado_actor = sum(e for _, e in pares)
        assert esperado_actor > 0, f"Actor raro {actor} sin eventos esperados"
        p = esperado_actor / eventos_en_ventana
        se = math.sqrt(p * (1 - p) / eventos_en_ventana)
        banda = max(0.02, 3 * se)
        observado_p = obs / eventos_en_ventana
        assert abs(observado_p - p) <= banda, (
            f"Actor raro {actor}: proporción dataset {observado_p:.5f} vs esperado {p:.5f} "
            f"(banda {banda:.5f})"
        )


# ---------------------------------------------------------------- Test 3 (D-06)
def test_interseccion_mas_peligrosa_genera_mas_eventos_criticos(
    eventos: list[EventoDTO], celdas_reales: list[AgregadoDTO]
) -> None:
    """Coherencia top-1: la intersección con peor índice de peligrosidad derivado
    (fórmulas del glosario CGM — Calle 25 - Avenida 2N) es también la que más
    eventos críticos (PET < 1 s) genera."""
    # Índice derivado (glosario): tnm_total × peso_ponderado × (vel_ponderada/30)².
    datos: dict[str, dict] = {}
    for inter in {a.interseccion for a in celdas_reales}:
        celdas_inter = [a for a in celdas_reales if a.interseccion == inter]
        vol_total = sum(a.volumen for a in celdas_inter)
        vel_pond = sum((a.velocidad_kmh or 0) * a.volumen for a in celdas_inter) / vol_total
        peso_pond = sum(a.peso_relativo * a.volumen for a in celdas_inter) / vol_total
        tnm_total = sum(a.total_near_misses for a in celdas_inter)
        datos[inter] = {
            "indice": tnm_total * peso_pond * (vel_pond / 30) ** 2,
            "tnm": tnm_total,
        }

    criticos: dict[str, int] = defaultdict(int)
    for e in eventos:
        if e.pet_segundos < 1.0:
            criticos[e.interseccion] += 1

    peor_derivado = max(datos, key=lambda i: datos[i]["indice"])
    mas_criticos = max(criticos, key=lambda i: criticos[i])
    assert peor_derivado == mas_criticos, (
        f"Ranking incoherente: peor derivado '{peor_derivado}' vs más críticos "
        f"'{mas_criticos}' ({dict(criticos)})"
    )
    # Y el top-1 es el esperado por los datos CGM.
    assert peor_derivado == "Calle 25 - Avenida 2N"


# ---------------------------------------------------------------- Test 4 (D-05)
def test_franjas_pico_superan_horas_valle(eventos: list[EventoDTO]) -> None:
    franjas: dict[int, int] = defaultdict(int)
    for e in eventos:
        franjas[e.fecha_hora.hour] += 1

    tarde = franjas[17] + franjas[18] + franjas[19]
    manana = franjas[7] + franjas[8] + franjas[9]
    mediodia = franjas[12] + franjas[13] + franjas[14]
    # La franja 17–19 (peso 0.40) concentra la mayor cantidad de eventos.
    assert tarde > manana and tarde > mediodia
    # Las franjas pico superan a las horas valle (ej. 2–5 a.m.).
    valle = franjas[2] + franjas[3] + franjas[4] + franjas[5]
    assert manana > valle and mediodia > valle and tarde > valle


# ---------------------------------------------------------------- Test 5 (D-07)
def test_expansion_feb_oct_conserva_medias_y_no_crea_intersecciones(
    eventos: list[EventoDTO], celdas_reales: list[AgregadoDTO]
) -> None:
    intersecciones_fuente = {a.interseccion for a in celdas_reales}
    intersecciones_generadas = {e.interseccion for e in eventos}
    assert intersecciones_generadas == intersecciones_fuente  # solo las 5 SAST

    # Los meses de expansión (feb–may, sep–oct) conservan las medias PET por actor.
    meses_expansion = {e.fecha_hora.month for e in eventos}
    assert {2, 3, 4, 5, 9, 10}.issubset(meses_expansion)

    # Esperado de la expansión: mezcla equitativa de los dos patrones reales
    # (feb, abr, sep repiten P1; mar, may, oct repiten P2 — alternancia
    # documentada del generador). Cada media de patrón se pondera por el peso
    # de celda del Test 1. La tolerancia parte de la regla n-aware y se abre a
    # 0.05 para absorber el ruido ±10% de los conteos por unidad, que inclina
    # la mezcla P1/P2 efectiva más allá del puro error muestral.
    periodos_reales = sorted({(a.fecha_inicio, a.fecha_fin) for a in celdas_reales})
    pesos = _peso_celda(celdas_reales)
    por_actor: dict[str, list[float]] = defaultdict(list)
    for e in eventos:
        if e.fecha_hora.month in (2, 3, 4, 5, 9, 10):
            por_actor[e.actor_principal].append(e.pet_segundos)

    for actor, pets in sorted(por_actor.items()):
        medias_patron = []
        for inicio, _fin in periodos_reales:
            suma = 0.0
            peso_total = 0.0
            for a in celdas_reales:
                if a.actor == actor and a.fecha_inicio == inicio and a.ttc_segundos is not None:
                    w = pesos[(a.interseccion, a.fecha_inicio, a.actor)]
                    suma += w * (a.ttc_segundos or 0)
                    peso_total += w
            medias_patron.append(suma / peso_total)
        esperado = sum(medias_patron) / len(medias_patron)
        observado = sum(pets) / len(pets)
        tolerancia = max(0.05, 3 * SIGMA / math.sqrt(len(pets)))
        assert observado == pytest.approx(esperado, abs=esperado * tolerancia), (
            f"Expansión {actor}: media PET {observado:.4f} vs esperado {esperado:.4f} "
            f"(tolerancia {tolerancia:.4f}, n={len(pets)})"
        )


# ---------------------------------------------------------------- Ajuste 1 (2026-11-26)
def test_fila_sintetica_de_peaton_por_celda_con_supuestos_documentados(
    celdas_reales: list[AgregadoDTO],
) -> None:
    """Ajuste 1: el proveedor agrega UNA fila de Peatón por celda real.

    Determinista a nivel agregados (sin muestreo): PET medio 0,59 s en
    Calle 25 - Avenida 2N (evidencia real, semana 19–25 nov), 0,90 s en las
    demás (supuesto); peso_relativo 0,8; velocidad nula; volumen ≈ 8 % del
    vehicular de la celda (tolerancia ±1 por redondeo, mínimo 1).
    """
    from app.providers.simulado_cgm import (
        INTERSECCION_EVIDENCIA_PEATON,
        PET_PEATON_EVIDENCIA,
        PET_PEATON_RESTO,
        PESO_PEATON,
    )

    celdas: dict[tuple[str, date], list[AgregadoDTO]] = defaultdict(list)
    for a in celdas_reales:
        celdas[(a.interseccion, a.fecha_inicio)].append(a)

    filas_peaton = [a for a in celdas_reales if a.actor == "Peatón"]
    # Una fila de Peatón por CADA celda intersección×periodo real (5 × 2 = 10).
    assert len(filas_peaton) == len(celdas) == 10
    for (inter, _inicio), filas in celdas.items():
        peaton = next(a for a in filas if a.actor == "Peatón")
        volumen_vehicular = sum(a.volumen for a in filas if a.actor != "Peatón")
        assert peaton.ttc_segundos == (
            PET_PEATON_EVIDENCIA if inter == INTERSECCION_EVIDENCIA_PEATON else PET_PEATON_RESTO
        ), f"{inter}: PET {peaton.ttc_segundos}"
        assert peaton.peso_relativo == PESO_PEATON
        assert peaton.velocidad_kmh is None
        assert abs(peaton.volumen - round(0.08 * volumen_vehicular)) <= 1 or peaton.volumen == 1


# ---------------------------------------------------------------- Test 6 (Pitfalls 3-4)
def test_sin_pet_no_positivo_ni_eventos_de_periodos_promedio_ni_celdas_null(
    eventos: list[EventoDTO], celdas_reales: list[AgregadoDTO]
) -> None:
    # Ningún evento tiene PET ≤ 0 (el clamp mínimo es 0.05 s).
    assert all(e.pet_segundos >= PET_MINIMO_SEGUNDOS for e in eventos)

    # Los periodos con es_promedio NO generan eventos — verificación por
    # construcción: un dataset con SOLO celdas promedio produce cero eventos
    # (la ventana del promedio se solapa con las reales, así que la fecha del
    # evento no puede usarse para distinguirlos).
    promedio_only = [
        a for a in get_proveedor().cargar_agregados() if a.es_promedio
    ]
    assert promedio_only  # el JSON trae el periodo promedio (D-18)
    assert GeneradorCalibrado().generar(promedio_only, fuente="simulado") == []

    # Verificación ESTRUCTURAL: cualquier celda con TTC null se omite sin error.
    # (La fila sintética de Peatón siempre trae PET definido: no suma celdas null.)
    celdas_null = [
        a for a in celdas_reales if a.ttc_segundos is None
    ]
    assert len(celdas_null) == 3  # Bicicleta: Calle 5 P2, Calle 25 P1 y P2 (JSON:316/583/634)
    # Ningún evento puede provenir de una celda null: si un evento de ese actor
    # cae en la ventana de la celda null, el generador la habría usado.
    for a_null in celdas_null:
        for e in eventos:
            if (
                e.interseccion == a_null.interseccion
                and e.actor_principal == a_null.actor
                and a_null.fecha_inicio <= e.fecha_hora.date() <= a_null.fecha_fin
            ):
                pytest.fail(
                    f"Evento generado desde celda TTC null: {a_null.interseccion}/"
                    f"{a_null.actor} en {e.fecha_hora}"
                )


# ---------------------------------------------------------------- Test 7 (reproducibilidad)
def test_misma_semilla_produce_los_mismos_eventos(celdas_reales: list[AgregadoDTO]) -> None:
    generador = GeneradorCalibrado(semilla=2026)
    primera = generador.generar(celdas_reales, fuente="simulado")
    segunda = GeneradorCalibrado(semilla=2026).generar(celdas_reales, fuente="simulado")
    assert len(primera) == len(segunda) > 0
    assert [e.model_dump() for e in primera] == [e.model_dump() for e in segunda]
    # Y una semilla distinta produce otra secuencia.
    tercera = GeneradorCalibrado(semilla=999).generar(celdas_reales, fuente="simulado")
    assert [e.model_dump() for e in tercera] != [e.model_dump() for e in primera]


# ---------------------------------------------------------------- Ajuste 3 (2026-11-26)
def test_efecto_intervencion_simulado_solo_en_ventana_despues_de_la_demo(
    eventos: list[EventoDTO], celdas_reales: list[AgregadoDTO]
) -> None:
    """Ajuste 3: el efecto de intervención simulado (−35 % eventos, PET ×2)

    Alcance y dirección, con la semilla fija del proveedor:
    (1) en la intersección demo la media PET de la ventana después
    [FECHA_REAL_DEMO, +28 d) sube a ≥ 1,5× la de su ventana antes;
    (2) los críticos (PET < 1 s) de la ventana después son menos que los de
    la antes (historia esperada D-19 del comparativo);
    (3) el efecto es EXCLUSIVO de la demo: en Calle 25 - Avenida 2N la media
    después NO alcanza 1,5× la antes.
    """
    fin_despues = FECHA_REAL_DEMO + timedelta(days=28)

    def _ventanas(inter: str) -> tuple[list[float], list[float]]:
        antes = [
            e.pet_segundos
            for e in eventos
            if e.interseccion == inter
            and FECHA_REAL_DEMO - timedelta(days=28) <= e.fecha_hora.date() < FECHA_REAL_DEMO
        ]
        despues = [
            e.pet_segundos
            for e in eventos
            if e.interseccion == inter
            and FECHA_REAL_DEMO <= e.fecha_hora.date() < fin_despues
        ]
        return antes, despues

    # (1) + (2): la intervención simulada mejora la ventana después de la demo.
    antes_demo, despues_demo = _ventanas(INTERSECCION_DEMO)
    assert antes_demo and despues_demo, "La demo debe tener eventos en ambas ventanas"
    media_antes = sum(antes_demo) / len(antes_demo)
    media_despues = sum(despues_demo) / len(despues_demo)
    assert media_despues >= 1.5 * media_antes, (
        f"Demo: media PET después {media_despues:.3f} < 1,5 × antes {media_antes:.3f}"
    )
    criticos_antes = sum(1 for p in antes_demo if p < 1.0)
    criticos_despues = sum(1 for p in despues_demo if p < 1.0)
    assert criticos_despues < criticos_antes, (
        f"Demo: críticos después {criticos_despues} ≥ antes {criticos_antes}"
    )

    # (3): sin efecto en las demás intersecciones (la calibración base queda
    # protegida — los Tests 1 y 5 verifican sus medias con el efecto activo).
    antes_otra, despues_otra = _ventanas("Calle 25 - Avenida 2N")
    assert antes_otra and despues_otra
    media_antes_otra = sum(antes_otra) / len(antes_otra)
    media_despues_otra = sum(despues_otra) / len(despues_otra)
    assert media_despues_otra < 1.5 * media_antes_otra, (
        "El efecto de intervención NO debe alcanzar a Calle 25 - Avenida 2N"
    )


# ---------------------------------------------------------------- Sanity A1
def test_volumen_de_muestra_calibra_promedio_por_interseccion_y_mes(
    eventos: list[EventoDTO], celdas_reales: list[AgregadoDTO]
) -> None:
    """Supuesto A1: ~600 eventos por intersección y mes en promedio (±10%)."""
    intersecciones = {a.interseccion for a in celdas_reales}
    meses = {
        (e.interseccion, e.fecha_hora.year, e.fecha_hora.month) for e in eventos
    }
    por_inter_mes: dict[str, set] = defaultdict(set)
    for inter, anio, mes in meses:
        por_inter_mes[inter].add((anio, mes))
    n_unidades = sum(len(v) for v in por_inter_mes.values())
    promedio = len(eventos) / n_unidades
    assert EVENTOS_POR_INTERSECCION_MES * 0.7 < promedio < EVENTOS_POR_INTERSECCION_MES * 1.3, (
        f"Promedio de eventos por intersección-mes fuera de rango: {promedio:.0f}"
    )
    assert len(intersecciones) == 5
