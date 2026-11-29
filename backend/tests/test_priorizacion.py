"""Pruebas del motor de priorización: cascada PRIOR-01 y paginación (Fase 2).

Los casos deterministas insertan filas artesanales por sesión (patrón `_ids`
de test_api.py) — NUNCA dependen del dataset del generador (hallazgo de
revisión): noviembre 2026 no tiene eventos generados (la expansión cubre
feb–may, sep–oct y las dos ventanas reales jun–jul / jul–ago), así que la
cascada se prueba en un mes controlado y aislado.
"""
from __future__ import annotations

from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import ActorVial, EventoNearness, Interseccion
from app.services.priorizacion import (
    ActorPrioritarioAusente,
    ServicioPriorizacion,
    banda_de,
)


@pytest.fixture
def cliente_con_datos(cliente: TestClient) -> TestClient:
    """Cliente con la fuente simulada ya cargada (catálogos reales, D-15)."""
    respuesta = cliente.post("/api/admin/ingesta")
    assert respuesta.status_code == 201
    return cliente


@pytest.fixture
def ids_catalogo(sesion_prueba: Session) -> dict[str, int]:
    """IDs reales del catálogo cargado (patrón `_ids` de test_api.py)."""
    inter = sesion_prueba.query(Interseccion).order_by(Interseccion.id).first()
    assert inter is not None
    actores = {a.nombre: a.id for a in sesion_prueba.query(ActorVial).all()}
    # El catálogo trae "Motocicleta" (sigue siendo actor del catálogo) y, desde
    # el ajuste 1 (2026-11-26), también "Peatón" (con tilde): el nombre EXACTO
    # es el que resuelve la cascada (hallazgo HIGH de revisión).
    assert "Motocicleta" in actores, "el catálogo debe traer el actor 'Motocicleta'"
    assert "Peatón" in actores, "el catálogo debe traer el actor 'Peatón' (prioritario vigente)"
    return {"interseccion": inter.id, **actores}


def _insertar_evento(
    sesion: Session,
    interseccion_id: int,
    actor_principal_id: int,
    pet_segundos: float,
    fecha_hora: datetime,
    banda: str | None = None,
) -> EventoNearness:
    """Inserta una fila artesanal de evento y la persiste en la BD de prueba.

    `banda=None` usa banda_de(pet_segundos) como siempre (compatibilidad); un
    valor explícito siembra una banda congelada INCONSISTENTE con el PET en
    vivo — simula filas ingestadas con otros umbrales vigentes (D-18, Ajuste 2
    del 2026-11-26).
    """
    evento = EventoNearness(
        interseccion_id=interseccion_id,
        fecha_hora=fecha_hora,
        pet_segundos=pet_segundos,
        actor_principal_id=actor_principal_id,
        es_simulado=True,
        # D-18 (Fase 4): la banda congelada se calcula en la inserción.
        banda=banda if banda is not None else banda_de(pet_segundos),
        fuente="simulado",
    )
    sesion.add(evento)
    sesion.commit()
    return evento


# ---------------------------------------------------------------- cascada (PRIOR-01)
def test_actor_prioritario_va_primero_aun_con_pet_mayor(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """Test 1: 'Peatón' (prioritario vigente, ajuste 1 del 2026-11-26) PET 3,80 s
    aparece ANTES que 'Automóvil' PET 1,40 s."""
    _insertar_evento(
        sesion_prueba,
        ids_catalogo["interseccion"],
        ids_catalogo["Automóvil"],
        1.40,
        datetime(2026, 11, 3, 8, 30),
    )
    moto = _insertar_evento(
        sesion_prueba,
        ids_catalogo["interseccion"],
        ids_catalogo["Peatón"],
        3.80,
        datetime(2026, 11, 3, 17, 45),
    )

    respuesta = cliente_con_datos.get("/api/prioridades", params={"anio": 2026, "mes": 11})
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["total"] == 2
    primera = cuerpo["prioridades"][0]
    assert primera["id"] == moto.id
    assert primera["pet_segundos"] == pytest.approx(3.80)
    assert primera["es_actor_prioritario"] is True
    # El caso prioritario quedó ACTIVO: la cascada no degradó a solo-PET.
    assert cuerpo["prioridades"][1]["es_actor_prioritario"] is False


def test_orden_total_pet_ascendente_y_desempates(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """Test 2: PET ascendente; empate → recurrencia crítica desc → id ascendente."""
    inter_a = ids_catalogo["interseccion"]
    inter_b = inter_a + 1  # segunda intersección del catálogo (D-15: hay 5)

    # Prioritarios: PET ascendente dentro del mismo grupo.
    moto_mayor = _insertar_evento(sesion_prueba, inter_a, ids_catalogo["Peatón"], 2.5, datetime(2026, 11, 5, 9, 0))
    moto_menor = _insertar_evento(sesion_prueba, inter_a, ids_catalogo["Peatón"], 1.2, datetime(2026, 11, 6, 9, 0))

    # Recurrencia: 3 críticos (PET < 1 s) en A y 1 en B (mismo mes).
    for pet, minuto in ((0.5, 10), (0.6, 20), (0.7, 30)):
        _insertar_evento(sesion_prueba, inter_a, ids_catalogo["Automóvil"], pet, datetime(2026, 11, 7, 8, minuto))
    _insertar_evento(sesion_prueba, inter_b, ids_catalogo["Automóvil"], 0.8, datetime(2026, 11, 7, 8, 40))

    # Empate de PET entre intersecciones distintas → gana la de más críticos.
    empate_a = _insertar_evento(sesion_prueba, inter_a, ids_catalogo["Automóvil"], 2.0, datetime(2026, 11, 8, 9, 0))
    empate_b = _insertar_evento(sesion_prueba, inter_b, ids_catalogo["Automóvil"], 2.0, datetime(2026, 11, 8, 9, 5))

    # Empate total (misma intersección, mismo PET) → id ascendente.
    id_menor = _insertar_evento(sesion_prueba, inter_a, ids_catalogo["Automóvil"], 1.5, datetime(2026, 11, 9, 9, 0))
    id_mayor = _insertar_evento(sesion_prueba, inter_a, ids_catalogo["Automóvil"], 1.5, datetime(2026, 11, 9, 9, 5))

    respuesta = cliente_con_datos.get("/api/prioridades", params={"anio": 2026, "mes": 11})
    assert respuesta.status_code == 200
    orden = [p["id"] for p in respuesta.json()["prioridades"]]
    assert orden == [
        moto_menor.id,   # prioritario, PET 1,2 (ascendente)
        moto_mayor.id,   # prioritario, PET 2,5
        orden[2],        # 0,5 A (PET ascendente)
        orden[3],        # 0,6 A
        orden[4],        # 0,7 A
        orden[5],        # 0,8 B
        id_menor.id,     # 1,5 A — empate total → id ascendente
        id_mayor.id,     # 1,5 A
        empate_a.id,     # 2,0 A — recurrencia 3 críticos → antes que B
        empate_b.id,     # 2,0 B — recurrencia 1 crítico
    ]
    # Recurrencia expuesta por fila (dato explicativo, PRIOR-02).
    por_id = {p["id"]: p for p in respuesta.json()["prioridades"]}
    assert por_id[empate_a.id]["recurrencia_critica"] == 3
    assert por_id[empate_b.id]["recurrencia_critica"] == 1


def test_rank_1_based_y_paginacion_estable_sin_solapamiento(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """Test 3: GET /api/prioridades?anio=2026&mes=11 devuelve página estable."""
    for indice in range(7):
        actor = ids_catalogo["Peatón"] if indice % 2 == 0 else ids_catalogo["Automóvil"]
        _insertar_evento(
            sesion_prueba,
            ids_catalogo["interseccion"],
            actor,
            1.0 + indice,
            datetime(2026, 11, 10 + indice, 10, 0),
        )

    primera = cliente_con_datos.get("/api/prioridades", params={"anio": 2026, "mes": 11, "limit": 5})
    assert primera.status_code == 200
    cuerpo = primera.json()
    assert cuerpo["total"] == 7
    assert cuerpo["offset"] == 0 and cuerpo["limit"] == 5
    assert len(cuerpo["prioridades"]) == 5
    assert [p["rank"] for p in cuerpo["prioridades"]] == [1, 2, 3, 4, 5]

    segunda = cliente_con_datos.get(
        "/api/prioridades", params={"anio": 2026, "mes": 11, "offset": 5, "limit": 5}
    )
    pagina2 = segunda.json()["prioridades"]
    assert [p["rank"] for p in pagina2] == [6, 7]
    ids1 = {p["id"] for p in cuerpo["prioridades"]}
    ids2 = {p["id"] for p in pagina2}
    assert not ids1 & ids2  # sin solapamiento entre páginas


# ---------------------------------------------------------------- periodo y validación
def test_mes_octubre_filtra_eventos_generados_y_conserva_cascada(
    cliente_con_datos: TestClient, sesion_prueba: Session
) -> None:
    """Con el dataset del generador cargado, octubre devuelve solo ese mes."""
    respuesta = cliente_con_datos.get(
        "/api/prioridades", params={"anio": 2026, "mes": 10, "limit": 50}
    )
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["total"] > 0
    for p in cuerpo["prioridades"]:
        assert p["fecha_hora"].startswith("2026-10-")

    # La cascada se conserva dentro del resultado filtrado: clave de orden
    # (prioritario primero, PET ascendente, recurrencia descendente) monotónica.
    claves = [
        (0 if p["es_actor_prioritario"] else 1, p["pet_segundos"], -p["recurrencia_critica"])
        for p in cuerpo["prioridades"]
    ]
    assert claves == sorted(claves)

    segunda = cliente_con_datos.get(
        "/api/prioridades", params={"anio": 2026, "mes": 10, "offset": 50, "limit": 50}
    )
    ids1 = {p["id"] for p in cuerpo["prioridades"]}
    ids2 = {p["id"] for p in segunda.json()["prioridades"]}
    assert not ids1 & ids2


def test_sin_anio_ni_mes_cubre_todos_los_eventos(
    cliente_con_datos: TestClient, sesion_prueba: Session
) -> None:
    """Semántica del periodo None (Round 2): ventana de recurrencia = todos los eventos."""
    total_bd = sesion_prueba.query(EventoNearness.id).count()
    respuesta = cliente_con_datos.get("/api/prioridades")
    assert respuesta.status_code == 200
    assert respuesta.json()["total"] == total_bd


def test_mes_sin_eventos_devuelve_pagina_vacia_200(
    cliente_con_datos: TestClient,
) -> None:
    """Un mes solicitado explícitamente sin eventos → página vacía con 200, no error."""
    respuesta = cliente_con_datos.get("/api/prioridades", params={"anio": 2026, "mes": 12})
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["total"] == 0
    assert cuerpo["prioridades"] == []


@pytest.mark.parametrize(
    "params",
    [
        {"anio": 2026},                # anio sin mes
        {"mes": 10},                   # mes sin anio
        {"anio": 2026, "mes": 13},     # mes fuera de rango
        {"anio": 2026, "mes": 0},      # mes fuera de rango
    ],
)
def test_validacion_periodo_rechaza_parametros_invalidos(
    cliente_con_datos: TestClient, params: dict[str, int]
) -> None:
    respuesta = cliente_con_datos.get("/api/prioridades", params=params)
    assert respuesta.status_code == 422


# ---------------------------------------------------------------- fallo ruidoso del catálogo
def test_actor_prioritario_ausente_lanza_excepcion_de_dominio(
    cliente: TestClient, sesion_prueba: Session
) -> None:
    """Un catálogo sin el actor prioritario vigente ('Peatón') NO degrada a
    solo-PET: falla ruidoso (HIGH revisión).

    Sin ingesta el catálogo está vacío: el servicio debe lanzar la excepción
    de dominio en lugar de degradar la cascada en silencio.
    """
    servicio = ServicioPriorizacion(sesion_prueba)
    with pytest.raises(ActorPrioritarioAusente):
        servicio.prioridades(anio=2026, mes=11)


# ---------------------------------------------------------------- explicación auditable (PRIOR-02, Task 2)
def test_prioridad_simulada_expone_fuente_periodo_y_criterio(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """Test 1: simulada expone fuente institucional, mes, criterio corto y es_simulado.

    ENMIENDA D-13 2026-11-20 (G-02-16, UAT): el criterio es EXACTAMENTE
    "Prioritario: {actor} · PET {pet} s" — sin sufijos de recurrencia ni
    periodo. La fuente y las limitaciones siguen en el DTO (aviso de página).
    """
    _insertar_evento(
        sesion_prueba,
        ids_catalogo["interseccion"],
        ids_catalogo["Peatón"],
        0.74,
        datetime(2026, 11, 12, 17, 42),
    )

    respuesta = cliente_con_datos.get("/api/prioridades", params={"anio": 2026, "mes": 11})
    assert respuesta.status_code == 200
    fila = respuesta.json()["prioridades"][0]
    assert fila["es_simulado"] is True
    assert fila["fuente"] == "Plataforma central CGM Cali y analítica de tráfico (simulada)"
    assert fila["periodo"] == "noviembre 2026"
    # G-02-16: igualdad EXACTA — el criterio corto es la mini-frase contractual,
    # derivada del nombre real del actor prioritario del catálogo (ajuste 1).
    assert fila["criterio"] == "Prioritario: peatón · PET 0,74 s"
    assert fila["banda"] == "critico"
    # D-12/D-13: la honestidad es el mensaje de datos simulados — sin confianza calculada.
    assert "confianza" not in respuesta.text.lower()


def test_criterio_corto_con_actor_no_prioritario(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """Test 2 (G-02-16): actor no prioritario usa la forma corta con su actor."""
    _insertar_evento(
        sesion_prueba,
        ids_catalogo["interseccion"],
        ids_catalogo["Automóvil"],
        1.40,
        datetime(2026, 11, 12, 18, 10),
    )

    respuesta = cliente_con_datos.get("/api/prioridades", params={"anio": 2026, "mes": 11})
    assert respuesta.status_code == 200
    fila = respuesta.json()["prioridades"][0]
    assert fila["criterio"] == "Prioritario: otro actor vial · PET 1,40 s"


def test_evento_no_simulado_expone_fuente_de_bd_sin_marca(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """Test 2: es_simulado=false no recibe la denominación de fuente simulada."""
    evento = EventoNearness(
        interseccion_id=ids_catalogo["interseccion"],
        fecha_hora=datetime(2026, 11, 13, 9, 0),
        pet_segundos=2.1,
        actor_principal_id=ids_catalogo["Automóvil"],
        es_simulado=False,
        banda=banda_de(2.1),  # D-18: congelada en la inserción
        fuente="operacion_real",
    )
    sesion_prueba.add(evento)
    sesion_prueba.commit()

    respuesta = cliente_con_datos.get("/api/prioridades", params={"anio": 2026, "mes": 11})
    assert respuesta.status_code == 200
    fila = respuesta.json()["prioridades"][0]
    assert fila["es_simulado"] is False
    assert fila["fuente"] == "operacion_real"  # valor de BD tal cual (sin marca simulada)


def test_bandas_cubren_todos_los_pet_sin_huecos(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """Test 3: bordes 1/3 y PET > 5 s también reciben banda (moderado abierto)."""
    casos = {0.74: "critico", 1.0: "alto", 2.99: "alto", 3.0: "moderado", 6.2: "moderado"}
    insertados: dict[float, int] = {}
    for indice, (pet, _banda) in enumerate(casos.items()):
        evento = _insertar_evento(
            sesion_prueba,
            ids_catalogo["interseccion"],
            ids_catalogo["Automóvil"],
            pet,
            datetime(2026, 11, 14, 8, indice),
        )
        insertados[pet] = evento.id

    respuesta = cliente_con_datos.get("/api/prioridades", params={"anio": 2026, "mes": 11})
    assert respuesta.status_code == 200
    por_id = {p["id"]: p for p in respuesta.json()["prioridades"]}
    for pet, banda in casos.items():
        assert por_id[insertados[pet]]["banda"] == banda, f"PET {pet} debe ser {banda}"


# ---------------------------------------------------------------- filtros (02-02 Task 1)
# Fechas naive locales Colombia (Supuesto A8): la franja nocturna se evalúa
# sobre la hora local del evento, nunca con UTC.
def test_periodos_devuelve_meses_con_datos_orden_descendente(
    cliente_con_datos: TestClient,
) -> None:
    """Test 1: GET /api/periodos devuelve meses con eventos, DESC (D-09)."""
    respuesta = cliente_con_datos.get("/api/periodos")
    assert respuesta.status_code == 200
    periodos = respuesta.json()
    assert len(periodos) > 0
    # Dataset del generador: feb–oct 2026. El primero es el más reciente.
    assert periodos[0] == {"anio": 2026, "mes": 10, "etiqueta": "octubre 2026"}
    # Orden descendente estricto.
    claves = [(p["anio"], p["mes"]) for p in periodos]
    assert claves == sorted(claves, reverse=True)
    # Solo meses que efectivamente tienen eventos.
    assert (2026, 12) not in claves


def test_filtros_interseccion_y_actor_preservan_cascada(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """Test 2: intersección y actor filtran filas; la cascada sigue ordenando."""
    inter_a = ids_catalogo["interseccion"]
    inter_b = inter_a + 1
    _insertar_evento(sesion_prueba, inter_a, ids_catalogo["Peatón"], 3.0, datetime(2026, 11, 4, 8, 0))
    _insertar_evento(sesion_prueba, inter_a, ids_catalogo["Automóvil"], 1.0, datetime(2026, 11, 4, 9, 0))
    _insertar_evento(sesion_prueba, inter_b, ids_catalogo["Peatón"], 2.0, datetime(2026, 11, 4, 10, 0))

    # Filtro por intersección A: solo sus 2 filas, cascada intacta (prioritario primero).
    respuesta = cliente_con_datos.get(
        "/api/prioridades", params={"anio": 2026, "mes": 11, "interseccion_id": inter_a}
    )
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["total"] == 2
    assert cuerpo["prioridades"][0]["actor_principal_id"] == ids_catalogo["Peatón"]

    # Filtro por actor prioritario: solo sus filas (en A y B).
    respuesta_actor = cliente_con_datos.get(
        "/api/prioridades", params={"anio": 2026, "mes": 11, "actor_id": ids_catalogo["Peatón"]}
    )
    assert respuesta_actor.status_code == 200
    assert respuesta_actor.json()["total"] == 2
    assert all(
        p["es_actor_prioritario"] for p in respuesta_actor.json()["prioridades"]
    )


def test_rango_mensual_incluye_inicio_y_excluye_mes_siguiente(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """Test 3: mes semiabierto [primer día 00:00, primer día siguiente 00:00)."""
    limite_inferior = _insertar_evento(
        sesion_prueba, ids_catalogo["interseccion"], ids_catalogo["Automóvil"], 1.0, datetime(2026, 11, 1, 0, 0)
    )
    _insertar_evento(
        sesion_prueba, ids_catalogo["interseccion"], ids_catalogo["Automóvil"], 1.5, datetime(2026, 12, 1, 0, 0)
    )

    respuesta = cliente_con_datos.get("/api/prioridades", params={"anio": 2026, "mes": 11})
    ids = [p["id"] for p in respuesta.json()["prioridades"]]
    assert limite_inferior.id in ids  # inicio de mes incluido
    assert len(ids) == 1  # diciembre excluido


def test_franja_noche_cruza_medianoche_con_limites_excluidos(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """Test 4: noche incluye 18:00–23:59 y 00:00–05:59; excluye 06:00 y 17:59."""
    horas = {
        18: True,   # límite incluido
        23: True,
        0: True,    # madrugada incluida
        5: True,    # 05:59 → hora 5 incluida
        6: False,   # límite excluido
        12: False,
        17: False,  # 17:59 → hora 17 excluida
    }
    insertados: dict[int, int] = {}
    for indice, (hora, _en_noche) in enumerate(horas.items()):
        evento = _insertar_evento(
            sesion_prueba,
            ids_catalogo["interseccion"],
            ids_catalogo["Automóvil"],
            2.0 + hora,  # PET distintos: orden total determinista
            datetime(2026, 11, 15, hora, 59),
        )
        insertados[hora] = evento.id

    respuesta = cliente_con_datos.get(
        "/api/prioridades", params={"anio": 2026, "mes": 11, "franja": "noche"}
    )
    assert respuesta.status_code == 200
    ids_noche = {p["id"] for p in respuesta.json()["prioridades"]}
    for hora, en_noche in horas.items():
        evento_id = insertados[hora]
        if en_noche:
            assert evento_id in ids_noche, f"hora {hora} debe estar en noche"
        else:
            assert evento_id not in ids_noche, f"hora {hora} no debe estar en noche"


def test_franja_manana_y_tarde_limites_semiabiertos(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """mañana 6–12 h y tarde 12–18 h: inicio incluido, fin excluida."""
    manana = _insertar_evento(sesion_prueba, ids_catalogo["interseccion"], ids_catalogo["Automóvil"], 1.0, datetime(2026, 11, 16, 6, 0))
    tarde = _insertar_evento(sesion_prueba, ids_catalogo["interseccion"], ids_catalogo["Automóvil"], 1.1, datetime(2026, 11, 16, 12, 0))

    respuesta_manana = cliente_con_datos.get(
        "/api/prioridades", params={"anio": 2026, "mes": 11, "franja": "manana"}
    )
    assert [p["id"] for p in respuesta_manana.json()["prioridades"]] == [manana.id]

    respuesta_tarde = cliente_con_datos.get(
        "/api/prioridades", params={"anio": 2026, "mes": 11, "franja": "tarde"}
    )
    assert [p["id"] for p in respuesta_tarde.json()["prioridades"]] == [tarde.id]


def test_franja_invalida_rechazada_con_422(cliente_con_datos: TestClient) -> None:
    respuesta = cliente_con_datos.get(
        "/api/prioridades", params={"anio": 2026, "mes": 11, "franja": "madrugada"}
    )
    assert respuesta.status_code == 422


# ---------------------------------------------------------------- indicadores (02-02 Task 2)
@pytest.fixture
def escenario_indicadores(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> dict[str, int]:
    """Mes controlado con críticos, PET mínimo, actor prioritario y franjas conocidas.

    Intersección A (la primera del catálogo): 3 críticos (0,5 / 0,6 / 0,74),
    el 0,74 del actor prioritario vigente (Peatón) en la tarde.
    Intersección B: 1 crítico.
    """
    inter_a = ids_catalogo["interseccion"]
    inter_b = inter_a + 1
    nombres = {i.id: i.nombre for i in sesion_prueba.query(Interseccion).all()}

    _insertar_evento(sesion_prueba, inter_a, ids_catalogo["Automóvil"], 0.5, datetime(2026, 11, 3, 7, 0))
    _insertar_evento(sesion_prueba, inter_a, ids_catalogo["Automóvil"], 0.6, datetime(2026, 11, 3, 13, 0))
    _insertar_evento(sesion_prueba, inter_a, ids_catalogo["Peatón"], 0.74, datetime(2026, 11, 3, 14, 0))
    _insertar_evento(sesion_prueba, inter_a, ids_catalogo["Bus"], 4.0, datetime(2026, 11, 4, 2, 0))
    _insertar_evento(sesion_prueba, inter_b, ids_catalogo["Automóvil"], 0.9, datetime(2026, 11, 4, 8, 0))
    return {
        "inter_a": inter_a,
        "inter_b": inter_b,
        "moto": ids_catalogo["Peatón"],
        "nombre_a": nombres[inter_a],
    }


def test_indicadores_cuentran_criticos_minimo_interseccion_y_prioritario(
    cliente_con_datos: TestClient, escenario_indicadores: dict[str, int]
) -> None:
    """Test 1: los cuatro indicadores para el mes con sus filtros."""
    respuesta = cliente_con_datos.get("/api/indicadores", params={"anio": 2026, "mes": 11})
    assert respuesta.status_code == 200
    indicadores = respuesta.json()
    assert indicadores["eventos_criticos"] == 4  # 0,5 + 0,6 + 0,74 + 0,9
    assert indicadores["pet_minimo"] == pytest.approx(0.5)
    assert indicadores["interseccion_mas_critica"]["id"] == escenario_indicadores["inter_a"]
    assert indicadores["interseccion_mas_critica"]["nombre"] == escenario_indicadores["nombre_a"]
    assert indicadores["interseccion_mas_critica"]["criticos"] == 3
    # El actor prioritario VIGENTE (Peatón, ajuste 1 del 2026-11-26) como
    # principal o secundario cuenta (el escenario lo trae como principal);
    # el campo conserva su nombre de API (eventos_con_motociclista).
    assert indicadores["eventos_con_motociclista"] == 1


def test_indicadores_sin_datos_devuelven_null_no_cero(
    cliente_con_datos: TestClient,
) -> None:
    """Test 2: periodo sin datos → null en las medidas, nunca un cero engañoso (D-12)."""
    respuesta = cliente_con_datos.get("/api/indicadores", params={"anio": 2026, "mes": 12})
    assert respuesta.status_code == 200
    indicadores = respuesta.json()
    assert indicadores["eventos_criticos"] is None
    assert indicadores["pet_minimo"] is None
    assert indicadores["interseccion_mas_critica"] is None
    assert indicadores["eventos_con_motociclista"] is None
    assert indicadores["franja_critica"] is None


def test_franja_critica_desempata_por_criticos_volumen_y_orden(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """Test 3: desempate críticos desc → volumen total desc → mañana/tarde/noche."""
    inter = ids_catalogo["interseccion"]
    # Mañana: 1 crítico, 1 evento. Tarde: 1 crítico, 2 eventos → gana tarde.
    _insertar_evento(sesion_prueba, inter, ids_catalogo["Automóvil"], 0.5, datetime(2026, 11, 5, 7, 0))
    _insertar_evento(sesion_prueba, inter, ids_catalogo["Automóvil"], 0.6, datetime(2026, 11, 5, 13, 0))
    _insertar_evento(sesion_prueba, inter, ids_catalogo["Bus"], 2.0, datetime(2026, 11, 5, 14, 0))

    respuesta = cliente_con_datos.get("/api/indicadores", params={"anio": 2026, "mes": 11})
    franja = respuesta.json()["franja_critica"]
    assert franja == {"franja": "tarde", "rango": "12–18 h"}


def test_franja_critica_empate_absoluto_resuelve_manana_primero(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """Empate total de críticos y volumen → orden fijo mañana/tarde/noche."""
    inter = ids_catalogo["interseccion"]
    _insertar_evento(sesion_prueba, inter, ids_catalogo["Automóvil"], 0.5, datetime(2026, 11, 6, 7, 0))
    _insertar_evento(sesion_prueba, inter, ids_catalogo["Automóvil"], 0.6, datetime(2026, 11, 6, 13, 0))

    respuesta = cliente_con_datos.get("/api/indicadores", params={"anio": 2026, "mes": 11})
    franja = respuesta.json()["franja_critica"]
    assert franja == {"franja": "manana", "rango": "6–12 h"}


def test_indicadores_respetan_los_mismos_filtros_de_la_lista(
    cliente_con_datos: TestClient, escenario_indicadores: dict[str, int]
) -> None:
    """Test 4: con los mismos query params, lista e indicadores provienen del MISMO conjunto filtrado (Pitfall 8)."""
    filtros = {"anio": 2026, "mes": 11, "interseccion_id": escenario_indicadores["inter_a"]}
    respuesta_indicadores = cliente_con_datos.get("/api/indicadores", params=filtros)
    respuesta_lista = cliente_con_datos.get("/api/prioridades", params=filtros)

    indicadores = respuesta_indicadores.json()
    cuerpo = respuesta_lista.json()
    assert indicadores["eventos_criticos"] == 3
    # Coherencia: el total de la lista filtrada es la suma de críticos + no críticos
    # del MISMO conjunto (3 críticos + 1 no crítico en A).
    assert cuerpo["total"] == 4
    criticos_en_lista = sum(1 for p in cuerpo["prioridades"] if p["pet_segundos"] < 1.0)
    assert criticos_en_lista == indicadores["eventos_criticos"]


def test_indicadores_cuentan_por_la_banda_congelada_no_por_pet_en_vivo(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """Ajuste 2 (2026-11-26) Test 1: la cifra de críticos cuenta la banda
    CONGELADA (columna banda, D-18), no el PET en vivo contra el umbral
    vigente — un evento ingestado con otro umbral conserva su banda y su
    conteo (criterio único tablero ↔ ranking ↔ detalle)."""
    inter = ids_catalogo["interseccion"]
    # PET 1,2 s con banda "critico" congelada (ingestado con umbral mayor): SÍ suma.
    _insertar_evento(
        sesion_prueba, inter, ids_catalogo["Automóvil"], 1.2, datetime(2026, 11, 7, 8, 0), banda="critico"
    )
    # PET 0,8 s con banda "alto" congelada (ingestado con umbral menor): NO suma.
    _insertar_evento(
        sesion_prueba, inter, ids_catalogo["Automóvil"], 0.8, datetime(2026, 11, 7, 9, 0), banda="alto"
    )

    respuesta = cliente_con_datos.get("/api/indicadores", params={"anio": 2026, "mes": 11})
    assert respuesta.status_code == 200
    indicadores = respuesta.json()
    # Noviembre 2026 no tiene eventos del dataset: solo los dos sembrados.
    assert indicadores["eventos_criticos"] == 1
    assert indicadores["interseccion_mas_critica"]["criticos"] == 1


def test_recurrencia_del_detalle_acotada_al_mes_del_evento(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """Ajuste 2 (2026-11-26) Test 2: la recurrencia del detalle solo cuenta
    críticos de la intersección del evento DENTRO del mes del evento — el
    rótulo "Periodo" del detalle queda honesto."""
    # Evento cualquiera del dataset cargado (la ingesta cubre sep–oct).
    evento = sesion_prueba.query(EventoNearness).order_by(EventoNearness.id).first()
    assert evento is not None

    def recurrencia() -> int:
        respuesta = cliente_con_datos.get(f"/api/eventos/{evento.id}")
        assert respuesta.status_code == 200
        return int(respuesta.json()["recurrencia_critica"])

    antes = recurrencia()

    # Un crítico de la MISMA intersección en un mes DISTINTO no cambia la cifra.
    if evento.fecha_hora.month == 5:
        mes_otro = datetime(2026, 9, 10, 8, 0)
    else:
        mes_otro = datetime(2026, 5, 10, 8, 0)
    _insertar_evento(
        sesion_prueba, evento.interseccion_id, ids_catalogo["Automóvil"], 0.5, mes_otro, banda="critico"
    )
    assert recurrencia() == antes

    # Un crítico de la misma intersección en el MISMO mes sube exactamente en 1.
    mismo_mes = evento.fecha_hora.replace(day=1, hour=23)
    _insertar_evento(
        sesion_prueba, evento.interseccion_id, ids_catalogo["Automóvil"], 0.5, mismo_mes, banda="critico"
    )
    assert recurrencia() == antes + 1


# ---------------------------------------------------------------- chip de decisión embebido (03-03 Task 1)
def _registrar_decision(
    cliente: TestClient,
    evento_id: int,
    responsable_id: int,
    registrado_por_id: int,
    recomendacion_id: int | None = None,
    texto_final: str | None = None,
) -> dict:
    respuesta = cliente.post(
        f"/api/eventos/{evento_id}/decisiones",
        json={
            # Enmienda D-05 (Fase 4): las decisiones nacen "en_curso".
            "estado": "en_curso",
            "recomendacion_id": recomendacion_id,
            "texto_final": texto_final,
            "responsable_id": responsable_id,
            "registrado_por_id": registrado_por_id,
        },
    )
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()


@pytest.fixture
def catalogo_decision(sesion_prueba: Session) -> dict[str, int]:
    """Persona ejecutora, persona decisora y una recomendación del catálogo."""
    from app.models import Persona, RecomendacionCatalogo

    responsable = Persona(nombre="Agente chip (ejecutor)", rol="ejecucion")
    registrador = Persona(nombre="Funcionaria chip (decisora)", rol="decision")
    sesion_prueba.add_all([responsable, registrador])
    rec = sesion_prueba.query(RecomendacionCatalogo).first()
    assert rec is not None  # el seed del lifespan ya sembró el catálogo
    sesion_prueba.commit()
    return {
        "responsable": responsable.id,
        "registrador": registrador.id,
        "recomendacion": rec.id,
        "titulo_recomendacion": rec.titulo,
    }


def test_chip_sin_decision_es_null_en_todos_los_campos(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
) -> None:
    """Test 1: evento sin decisión → los 3 campos del chip van null."""
    evento = _insertar_evento(
        sesion_prueba,
        ids_catalogo["interseccion"],
        ids_catalogo["Automóvil"],
        1.2,
        datetime(2026, 11, 18, 8, 0),
    )
    respuesta = cliente_con_datos.get("/api/prioridades", params={"anio": 2026, "mes": 11})
    por_id = {p["id"]: p for p in respuesta.json()["prioridades"]}
    fila = por_id[evento.id]
    assert fila["estado_decision"] is None
    assert fila["decision_version"] is None
    assert fila["decision_resumen"] is None


def test_chip_con_decision_de_texto(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
    catalogo_decision: dict[str, int],
) -> None:
    """Test 2: decisión con texto_final → chip "decidida" v1 con el texto."""
    evento = _insertar_evento(
        sesion_prueba,
        ids_catalogo["interseccion"],
        ids_catalogo["Automóvil"],
        1.3,
        datetime(2026, 11, 18, 9, 0),
    )
    _registrar_decision(
        cliente_con_datos,
        evento.id,
        catalogo_decision["responsable"],
        catalogo_decision["registrador"],
        texto_final="Operativo de control en la intersección",
    )

    respuesta = cliente_con_datos.get("/api/prioridades", params={"anio": 2026, "mes": 11})
    por_id = {p["id"]: p for p in respuesta.json()["prioridades"]}
    fila = por_id[evento.id]
    assert fila["estado_decision"] == "en_curso"  # nacimiento en_curso (D-05)
    assert fila["decision_version"] == 1
    assert fila["decision_resumen"] == "Operativo de control en la intersección"


def test_chip_con_recomendacion_del_catalogo(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
    catalogo_decision: dict[str, int],
) -> None:
    """Test 3: decisión con recomendacion_id → resumen = título del ítem (sketch 005)."""
    evento = _insertar_evento(
        sesion_prueba,
        ids_catalogo["interseccion"],
        ids_catalogo["Automóvil"],
        1.4,
        datetime(2026, 11, 18, 10, 0),
    )
    _registrar_decision(
        cliente_con_datos,
        evento.id,
        catalogo_decision["responsable"],
        catalogo_decision["registrador"],
        recomendacion_id=catalogo_decision["recomendacion"],
    )

    respuesta = cliente_con_datos.get("/api/prioridades", params={"anio": 2026, "mes": 11})
    por_id = {p["id"]: p for p in respuesta.json()["prioridades"]}
    fila = por_id[evento.id]
    assert fila["estado_decision"] == "en_curso"  # nacimiento en_curso (D-05)
    assert fila["decision_resumen"] == catalogo_decision["titulo_recomendacion"]


def test_chip_refleja_la_vigente_tras_anular(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
    catalogo_decision: dict[str, int],
) -> None:
    """Test 4: tras anular (v2), el chip muestra "anulada" con versión 2."""
    evento = _insertar_evento(
        sesion_prueba,
        ids_catalogo["interseccion"],
        ids_catalogo["Automóvil"],
        1.5,
        datetime(2026, 11, 18, 11, 0),
    )
    _registrar_decision(
        cliente_con_datos,
        evento.id,
        catalogo_decision["responsable"],
        catalogo_decision["registrador"],
        texto_final="Primera versión",
    )
    anulacion = cliente_con_datos.post(
        f"/api/eventos/{evento.id}/decisiones", json={"estado": "anulada"}
    )
    assert anulacion.status_code == 201

    respuesta = cliente_con_datos.get("/api/prioridades", params={"anio": 2026, "mes": 11})
    por_id = {p["id"]: p for p in respuesta.json()["prioridades"]}
    fila = por_id[evento.id]
    assert fila["estado_decision"] == "anulada"
    assert fila["decision_version"] == 2


def test_filtro_solo_sin_decision_combinado_y_honesto(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
    catalogo_decision: dict[str, int],
) -> None:
    """Tests 5 y 7: solo_sin_decision excluye lo decidido (D-17), se combina
    con interseccion_id y el TOTAL coincide con las filas filtradas."""
    # 3 eventos en la MISMA intersección: 1 con decisión vigente.
    con_decision = _insertar_evento(
        sesion_prueba, ids_catalogo["interseccion"], ids_catalogo["Automóvil"], 1.0, datetime(2026, 11, 19, 8, 0)
    )
    pendiente_1 = _insertar_evento(
        sesion_prueba, ids_catalogo["interseccion"], ids_catalogo["Automóvil"], 1.1, datetime(2026, 11, 19, 9, 0)
    )
    pendiente_2 = _insertar_evento(
        sesion_prueba, ids_catalogo["interseccion"], ids_catalogo["Automóvil"], 1.2, datetime(2026, 11, 19, 10, 0)
    )
    _registrar_decision(
        cliente_con_datos,
        con_decision.id,
        catalogo_decision["responsable"],
        catalogo_decision["registrador"],
        texto_final="Ya decidido",
    )

    respuesta = cliente_con_datos.get(
        "/api/prioridades",
        params={"anio": 2026, "mes": 11, "solo_sin_decision": True},
    )
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    ids_filtrados = {p["id"] for p in cuerpo["prioridades"]}
    # Test 7 (conteo honesto): total == filas filtradas — el filtro también
    # se aplicó a la consulta de conteo.
    assert cuerpo["total"] == 2
    assert len(cuerpo["prioridades"]) == 2
    assert ids_filtrados == {pendiente_1.id, pendiente_2.id}
    assert con_decision.id not in ids_filtrados

    # Test 5: se combina con interseccion_id (filtro más).
    combinado = cliente_con_datos.get(
        "/api/prioridades",
        params={
            "anio": 2026, "mes": 11,
            "solo_sin_decision": True,
            "interseccion_id": ids_catalogo["interseccion"],
        },
    )
    assert combinado.json()["total"] == 2

    # Y con una intersección sin eventos pendientes → vacío honesto.
    otra = cliente_con_datos.get(
        "/api/prioridades",
        params={
            "anio": 2026, "mes": 11,
            "solo_sin_decision": True,
            "interseccion_id": ids_catalogo["interseccion"] + 4,
        },
    )
    assert otra.json()["total"] == 0
    assert otra.json()["prioridades"] == []


def test_la_decision_no_reordena_la_cascada(
    cliente_con_datos: TestClient,
    sesion_prueba: Session,
    ids_catalogo: dict[str, int],
    catalogo_decision: dict[str, int],
) -> None:
    """Test 6: el orden de la cascada es IDÉNTICO antes y después de decidir."""
    eventos = [
        _insertar_evento(sesion_prueba, ids_catalogo["interseccion"], ids_catalogo["Peatón"], 2.5, datetime(2026, 11, 20, 8, 0)),
        _insertar_evento(sesion_prueba, ids_catalogo["interseccion"], ids_catalogo["Automóvil"], 0.7, datetime(2026, 11, 20, 9, 0)),
        _insertar_evento(sesion_prueba, ids_catalogo["interseccion"], ids_catalogo["Automóvil"], 3.0, datetime(2026, 11, 20, 10, 0)),
    ]
    _registrar_decision(
        cliente_con_datos,
        eventos[2].id,  # se decide el ÚLTIMO de la cascada
        catalogo_decision["responsable"],
        catalogo_decision["registrador"],
        texto_final="Decisión sobre el último",
    )

    respuesta = cliente_con_datos.get("/api/prioridades", params={"anio": 2026, "mes": 11})
    orden = [p["id"] for p in respuesta.json()["prioridades"]]
    assert orden == [eventos[0].id, eventos[1].id, eventos[2].id]
