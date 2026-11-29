"""Generador calibrado de eventos nearness sintéticos (D-04..D-07).

Expande los agregados CGM (intersección × periodo × actor) en eventos
individuales con PET, fecha/hora y video por referencia. Solo librería
estándar (`random`, `math`, `datetime`) — sin numpy (D-02).

Constantes de calibración documentadas (ver docs/datos/generador.md):

- Reparto de eventos ENTRE intersecciones proporcional a `total_near_misses`
  de cada una, con `EVENTOS_POR_INTERSECCION_MES` calibrando el promedio
  (Supuesto A1). Consecuencia de diseño: la intersección con peor índice de
  peligrosidad derivado (Calle 25 - Avenida 2N) es la que más eventos genera
  y la que más críticos produce (D-06, Test 3 de calibración).
- Reparto de eventos POR ACTOR proporcional al `volumen` de cada actor en el
  periodo patrón (D-04) — replica la mezcla vehicular real.
- PET ~ lognormal con media = `ttc_segundos` del actor en el periodo patrón
  (D-04, Supuesto A5): `mu_ln = ln(media) - sigma²/2`, sigma ≈ 0.6, con clamp
  mínimo de 0.05 s — nunca PET ≤ 0 (Pitfall 4).
- Horas pico como mezcla de 3 gaussianas discretas mañana/mediodía/tarde
  con pesos 35/25/40 (D-05).
- Expansión feb–oct 2026 (D-07): los meses completos fuera de las dos ventanas
  reales del JSON repiten el patrón P1/P2 alternado, con ruido ±10% en el
  número de eventos del mes (los volúmenes escalan; la mezcla de actores del
  patrón se conserva para no romper la calibración por proporciones).
- Reproducibilidad: toda la aleatoriedad pasa por una instancia
  `random.Random(semilla)` — misma semilla, mismos eventos.
"""
from __future__ import annotations

import math
import random
import unicodedata
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

from app.config import BACKEND_ROOT, get_settings
from app.schemas.proveedor import AgregadoDTO, EventoDTO
from app.services.priorizacion import franja_de_hora
from app.services.seed_catalogos import (
    CAUSE_ILUMINACION,
    CAUSE_PRIORIDAD,
    CAUSE_VELOCIDAD,
    CAUSAS_SEMILLA,
)

# Supuesto A1: calibra el PROMEDIO de eventos por intersección y mes.
# El reparto entre intersecciones es proporcional a total_near_misses.
EVENTOS_POR_INTERSECCION_MES = 600
# Supuesto A5 / D-04: forma de la lognormal del PET.
SIGMA_LOGNORMAL = 0.6
# Pitfall 4: PET físicamente imposible de 0 no existe — clamp mínimo.
PET_MINIMO_SEGUNDOS = 0.05
# D-05: pesos de las franjas pico mañana (≈8 h) / mediodía (≈13 h) / tarde (≈18 h).
PESO_FRANJA_MANANA = 0.35
PESO_FRANJA_MEDIODIA = 0.25
PESO_FRANJA_TARDE = 0.40
DESVIACION_FRANJA_HORAS = 1.0
# D-07: ruido ±10% en los volúmenes de los meses de expansión.
RUIDO_EXPANSION = 0.10
# D-07: meses completos de la expansión feb–oct 2026 (fuera de las ventanas
# reales 11 jun–10 jul y 11 jul–10 ago). Los días de borde (1–10 jun y
# 11–31 ago) se omiten — simplificación documentada.
MESES_EXPANSION: tuple[tuple[int, int], ...] = (
    (2026, 2),
    (2026, 3),
    (2026, 4),
    (2026, 5),
    (2026, 9),
    (2026, 10),
)
SEMILLA_POR_DEFECTO = 2026

# ---------------------------------------------------------------- escenario demo (D-19/D-20, Fase 4)
# Constantes del escenario de intervenciones demo que `sembrar_escenario_demo`
# (services/ingesta.py) siembra tras cada carga: fuente ÚNICA de los strings y
# fechas (mismo criterio que CAUSAS_SEMILLA — los valores viven en un solo
# lugar). La fecha real queda DENTRO del rango feb–oct 2026 (MESES_EXPANSION)
# para que las dos ventanas de 4 semanas del comparativo nazcan completas
# (D-20) y con mejora visible (menos críticos y PET mínimo que sube — D-19).
FECHA_REAL_DEMO = date(2026, 8, 15)
NOTA_EJECUCION_DEMO = "Evidencia de demostración — intervención simulada"
NOMBRE_ARCHIVO_FOTO_DEMO = "demo-evidencia.png"
INTERSECCION_DEMO = "Carrera 56 - Calle 9"  # intersección con clips reales (01-04)
CASO_VENCIDO_DEMO = "Caso de demostración — vencido sin ejecución"  # marca determinista

# Ajuste 3 (2026-11-26): EFECTO DE INTERVENCIÓN SIMULADO — DATOS SIMULADOS.
# Historia esperada del comparativo del pitch (D-19/D-20): menos críticos y
# PET mínimo que sube tras la intervención del 15-ago-2026 en la intersección
# demo. Constantes con nombre y supuestos documentados en
# docs/datos/generador.md (§8) — jamás confundibles con medición real.
EFECTO_INTERVENCION_REDUCCION_EVENTOS = 0.35  # ≈ −35 % de eventos
EFECTO_INTERVENCION_FACTOR_PET = 2.0  # PET medio ×≈ 2 (más margen de reacción)

# DECISIÓN DE ALCANCE: el efecto se aplica SOLO en INTERSECCION_DEMO y SOLO
# dentro de la ventana después del comparativo demo [FECHA_REAL_DEMO,
# FECHA_REAL_DEMO + 28 días) — NO a todo evento posterior a la fecha real.
# Razón medida: extenderlo a sep+oct desvía la media PET de Automóvil un
# ~4,9 % — por encima de la tolerancia del 3,0 % del Test 1 de calibración —
# mientras el acote a la ventana la deja en ≈1 %; y el comparativo solo lee
# las dos ventanas de 4 semanas, así que un efecto fuera de la ventana sería
# invisible en la UI.
_VENTANA_DESPUES_DEMO_FIN = FECHA_REAL_DEMO + timedelta(days=28)

_FRANJAS = (
    (8, PESO_FRANJA_MANANA),
    (13, PESO_FRANJA_MEDIODIA),
    (18, PESO_FRANJA_TARDE),
)

# Actores que la regla demostrativa de causa distingue (los demás caen en el
# caso "resto"). El nombre EXACTO del actor prioritario vive en
# priorizacion.ACTOR_PRIORITARIO; para la regla basta la cadena del catálogo.
# Ajuste 1 (2026-11-26): el Peatón (actor sintético del proveedor simulado,
# constants ACTOR_PEATON en providers/simulado_cgm.py) entra a la misma
# partición — el peatón invadido tampoco cedió el paso.
_ACTOR_MOTOCICLETA = "Motocicleta"
_ACTOR_PEATON = "Peatón"


def causa_para(actor_principal: str, hora: int) -> str:
    """Regla demostrativa determinista (actor principal, franja) → causa probable.

    REGLA DEMOSTRATIVA — se calibrará con la plataforma CGM cuando lleguen
    datos reales (DATA-03): no es un algoritmo validado, es la semilla de la
    demo con los nombres aprobados por la usuaria (D-12).

    - Actor principal Motocicleta O Peatón → "Prioridad de vía" (el peatón
      invadido no cedió el paso — decisión del 2026-11-26, ajuste 1).
    - Franja noche (18–6, fronteras de FRANJAS vía `franja_de_hora`) →
      "Iluminación".
    - Resto → "Velocidad".

    Los nombres de causa SIEMPRE salen de las constantes con nombre de
    `services/seed_catalogos.py` (fuente única de verdad) — jamás strings
    literales duplicados; la partición de franjas SIEMPRE sale de
    `franja_de_hora` (mismas fronteras de FRANJAS del contrato del tablero).
    """
    if actor_principal in (_ACTOR_MOTOCICLETA, _ACTOR_PEATON):
        return CAUSE_PRIORIDAD
    if franja_de_hora(hora) == "noche":
        return CAUSE_ILUMINACION
    return CAUSE_VELOCIDAD


# Coherencia regla↔seed probada en test_recomendaciones.py: toda causa
# asignable por la regla pertenece al catálogo sembrado.
assert set(CAUSAS_SEMILLA) >= {CAUSE_PRIORIDAD, CAUSE_ILUMINACION, CAUSE_VELOCIDAD}


def slug_interseccion(nombre: str) -> str:
    """Convierte el nombre de la intersección en slug determinista.

    "Carrera 56 - Calle 9" → "carrera56-calle9": minúsculas, sin acentos,
    espacios eliminados y demás caracteres no alfanuméricos → guion.
    Fija el {slug} de `video_url` que `scripts/descargar_clips.py` (01-04)
    reutiliza como nombre de archivo de los clips (D-22/D-23).
    """
    minusculas = unicodedata.normalize("NFD", nombre.lower())
    sin_acentos = "".join(c for c in minusculas if unicodedata.category(c) != "Mn")
    sin_espacios = "".join(c for c in sin_acentos if not c.isspace())
    caracteres: list[str] = []
    for ch in sin_espacios:
        if ch.isalnum():
            caracteres.append(ch)
        elif not caracteres or caracteres[-1] != "-":
            caracteres.append("-")
    return "".join(caracteres).strip("-")


# WR-01: extensiones reales de los clips. Hallazgo UAT fase 03 (tests 1-2):
# los contenedores .ogv (Theora) y .webm (VP8/VP9) de Wikimedia NO abren en el
# demuxer del Chromium de la usuaria (DEMUXER_ERROR_COULD_NOT_OPEN; los .ogv
# abren sin pistas de video 0×0). Los 5 clips se transcodificaron a
# .mp4 H.264/AAC (compatibilidad universal) — el mp4 va PRIMERO en la
# preferencia; los originales .ogv/.webm quedan en disco solo como fuente.
_EXTENSIONES_CLIP = (".mp4", ".ogv", ".webm")


def _carpeta_clips() -> Path:
    """Carpeta de clips (D-23) resuelta contra BACKEND_ROOT, nunca contra el CWD."""
    carpeta = Path(get_settings().clips_dir)
    if not carpeta.is_absolute():
        carpeta = BACKEND_ROOT / carpeta
    return carpeta


def _video_url(slug: str) -> str:
    """URL del clip por referencia (D-22/D-23) con la extensión REAL del archivo.

    WR-01: servir contenido Ogg/WebM con nombre .mp4 declara un MIME falso y
    rompe la reproducción en el navegador (el MIME declarado manda). Se usa la
    primera extensión con archivo presente en la carpeta de clips; si aún no
    hay clips (tests, descarga pendiente) se conserva .mp4 por compatibilidad
    con el contrato de nombres.
    """
    carpeta = _carpeta_clips()
    for extension in _EXTENSIONES_CLIP:
        if (carpeta / f"{slug}{extension}").is_file():
            return f"/media/clips/{slug}{extension}"
    return f"/media/clips/{slug}.mp4"


@dataclass(frozen=True)
class _Unidad:
    """Una unidad de generación: ventana de fechas + patrón (P1/P2)."""

    fecha_inicio: date
    fecha_fin: date
    es_expansion: bool
    patron_inicio: date  # fecha_inicio del periodo real que hace de patrón


def _ultimo_dia_mes(anio: int, mes: int) -> date:
    if mes == 12:
        return date(anio, 12, 31)
    return date(anio, mes + 1, 1) - timedelta(days=1)


def _construir_unidades(periodos_reales: list[tuple[date, date]]) -> list[_Unidad]:
    """Ventanas reales del JSON + meses de expansión alternando patrón P1/P2."""
    ordenados = sorted(periodos_reales)
    unidades: list[_Unidad] = []
    for i, (inicio, fin) in enumerate(ordenados):
        unidades.append(_Unidad(inicio, fin, es_expansion=False, patron_inicio=inicio))
    for j, (anio, mes) in enumerate(MESES_EXPANSION):
        patron = ordenados[j % len(ordenados)]
        unidades.append(
            _Unidad(
                fecha_inicio=date(anio, mes, 1),
                fecha_fin=_ultimo_dia_mes(anio, mes),
                es_expansion=True,
                patron_inicio=patron[0],
            )
        )
    return unidades


class GeneradorCalibrado:
    """Expande agregados CGM en eventos nearness individuales (determinístico)."""

    def __init__(self, semilla: int = SEMILLA_POR_DEFECTO) -> None:
        self.semilla = semilla

    def generar(self, agregados: list[AgregadoDTO], fuente: str) -> list[EventoDTO]:
        rng = random.Random(self.semilla)
        celdas = [a for a in agregados if not a.es_promedio]
        if not celdas:
            return []

        periodos_reales = sorted({(a.fecha_inicio, a.fecha_fin) for a in celdas})
        unidades = _construir_unidades(periodos_reales)

        intersecciones = sorted({a.interseccion for a in celdas})
        # Peso de cada intersección: proporcional a su total_near_misses
        # acumulado en TODAS las ventanas reales (WR-03: no asumir exactamente
        # dos — con una sola ventana suma esa; con tres o más, las suma todas).
        ventanas_reales = set(periodos_reales)
        tnm_por_interseccion = {
            inter: sum(
                a.total_near_misses
                for a in celdas
                if a.interseccion == inter and (a.fecha_inicio, a.fecha_fin) in ventanas_reales
            )
            for inter in intersecciones
        }
        promedio_tnm = (
            sum(tnm_por_interseccion.values()) / len(tnm_por_interseccion)
            if tnm_por_interseccion
            else 1
        ) or 1

        # WR-01: la extensión de video_url se resuelve una vez por intersección
        # según el archivo real presente en la carpeta de clips.
        video_por_interseccion = {
            inter: _video_url(slug_interseccion(inter)) for inter in intersecciones
        }

        # Índice de celdas: (interseccion, fecha_inicio del patrón) → filas por actor.
        celdas_por_patron: dict[tuple[str, date], list[AgregadoDTO]] = {}
        for a in celdas:
            celdas_por_patron.setdefault((a.interseccion, a.fecha_inicio), []).append(a)

        eventos: list[EventoDTO] = []
        n_unidades = len(unidades)
        for inter in intersecciones:
            peso = tnm_por_interseccion.get(inter, 0) / promedio_tnm
            objetivo_interseccion = EVENTOS_POR_INTERSECCION_MES * n_unidades * peso
            for unidad in unidades:
                n_objetivo = objetivo_interseccion / n_unidades
                if unidad.es_expansion:
                    # D-07: ruido ±10% en el volumen del mes de expansión.
                    n_objetivo *= 1 + rng.uniform(-RUIDO_EXPANSION, RUIDO_EXPANSION)
                n_unit = max(0, round(n_objetivo))

                filas = celdas_por_patron.get((inter, unidad.patron_inicio), [])
                # Solo actores con TTC definido generan eventos (Pitfall 4):
                # las celdas con ttc null se omiten sin error (Test 6).
                elegibles = [f for f in filas if f.ttc_segundos is not None and f.ttc_segundos > 0]
                volumen_total = sum(f.volumen for f in elegibles)
                if n_unit == 0 or volumen_total == 0:
                    continue

                # Reparto por actor proporcional al volumen, con método de
                # restos mayores para que la suma cierre exacta en n_unit.
                objetivos = [n_unit * f.volumen / volumen_total for f in elegibles]
                base = [int(o) for o in objetivos]
                faltantes = n_unit - sum(base)
                restos = sorted(
                    range(len(elegibles)), key=lambda i: objetivos[i] - base[i], reverse=True
                )
                for i in restos[:faltantes]:
                    base[i] += 1

                for fila, n_actor in zip(elegibles, base):
                    eventos.extend(
                        self._generar_eventos_actor(
                            rng,
                            inter,
                            fila,
                            n_actor,
                            unidad,
                            fuente,
                            video_por_interseccion[inter],
                        )
                    )
        return eventos

    def _generar_eventos_actor(
        self,
        rng: random.Random,
        interseccion: str,
        fila: AgregadoDTO,
        n: int,
        unidad: _Unidad,
        fuente: str,
        video_url: str,
    ) -> list[EventoDTO]:
        media = fila.ttc_segundos
        assert media is not None and media > 0  # garantizado por el filtro de elegibles
        mu_ln = math.log(media) - SIGMA_LOGNORMAL**2 / 2
        n_dias = (unidad.fecha_fin - unidad.fecha_inicio).days + 1
        eventos: list[EventoDTO] = []
        for _ in range(n):
            fecha = unidad.fecha_inicio + timedelta(days=rng.randrange(n_dias))
            hora = self._muestrear_hora(rng)
            fecha_hora = datetime(
                year=fecha.year,
                month=fecha.month,
                day=fecha.day,
                hour=hora,
                minute=rng.randrange(60),
                second=rng.randrange(60),
            )
            pet = max(PET_MINIMO_SEGUNDOS, rng.lognormvariate(mu_ln, SIGMA_LOGNORMAL))

            # Ajuste 3: efecto de intervención simulado (supuesto documentado,
            # docs/datos/generador.md §8) — SOLO intersección demo, SOLO ventana
            # después [FECHA_REAL_DEMO, +28 días). (a) El sorteo de descarte se
            # consume del MISMO rng ANTES de seguir: misma semilla, mismos
            # eventos (reproducibilidad). (b) El PET ya clampeado se multiplica
            # por el factor — más alejado de la colisión.
            if (
                interseccion == INTERSECCION_DEMO
                and FECHA_REAL_DEMO <= fecha_hora.date() < _VENTANA_DESPUES_DEMO_FIN
            ):
                if rng.random() < EFECTO_INTERVENCION_REDUCCION_EVENTOS:
                    continue  # evento descartado: la intervención lo previene
                pet *= EFECTO_INTERVENCION_FACTOR_PET

            eventos.append(
                EventoDTO(
                    interseccion=interseccion,
                    fecha_hora=fecha_hora,
                    pet_segundos=pet,
                    actor_principal=fila.actor,
                    actor_secundario=None,
                    es_simulado=True,
                    video_url=video_url,
                    causa_probable=causa_para(fila.actor, hora),
                    fuente=fuente,
                )
            )
        return eventos

    def _muestrear_hora(self, rng: random.Random) -> int:
        """Mezcla de 3 gaussianas discretas: 35/25/40 (D-05)."""
        u = rng.random()
        acumulado = 0.0
        centro = _FRANJAS[-1][0]
        for c, peso in _FRANJAS:
            acumulado += peso
            if u <= acumulado:
                centro = c
                break
        hora = round(rng.gauss(centro, DESVIACION_FRANJA_HORAS))
        return max(0, min(23, hora))
