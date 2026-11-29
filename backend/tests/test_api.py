"""Pruebas de la API de consulta: catálogos y eventos paginados (D-15, DATA-02, DATA-03)."""
from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session


@pytest.fixture
def cliente_con_datos(cliente: TestClient) -> TestClient:
    """Cliente con la fuente simulada ya cargada."""
    respuesta = cliente.post("/api/admin/ingesta")
    assert respuesta.status_code == 201
    return cliente


@pytest.fixture
def sesion_datos(sesion_prueba) -> Iterator[Session]:
    """Sesión sobre la BD con datos cargados (para obtener IDs reales)."""
    with sesion_prueba:
        yield sesion_prueba


def _ids(sesion: Session) -> tuple[int, int]:
    from app.models import ActorVial, Interseccion

    inter = sesion.query(Interseccion).order_by(Interseccion.id).first()
    actor = sesion.query(ActorVial).order_by(ActorVial.id).first()
    assert inter is not None and actor is not None
    return inter.id, actor.id


# ---------------------------------------------------------------- catálogos (D-15)
def test_catalogos_devuelven_5_intersecciones_y_7_actores_con_peso(
    cliente_con_datos: TestClient,
) -> None:
    intersecciones = cliente_con_datos.get("/api/intersecciones")
    assert intersecciones.status_code == 200
    cuerpo_inter = intersecciones.json()
    assert len(cuerpo_inter) == 5
    assert {i["nombre"] for i in cuerpo_inter} == {
        "Carrera 56 - Calle 9",
        "Calle 5 - Carrera 80",
        "Calle 9 - Carrera 50",
        "Calle 25 - Avenida 2N",
        "Calle 6 - Carrera 29",
    }

    actores = cliente_con_datos.get("/api/actores")
    assert actores.status_code == 200
    cuerpo_act = actores.json()
    assert len(cuerpo_act) == 7  # 6 del JSON + Peatón sintético (ajuste 1, 2026-11-26)
    por_nombre = {a["nombre"]: a["peso_relativo"] for a in cuerpo_act}
    assert por_nombre["Camión"] == 2.2
    assert por_nombre["Bicicleta"] == 0.25
    assert por_nombre["Peatón"] == 0.8


# ---------------------------------------------------------------- eventos (DATA-02)
def test_eventos_lista_con_paginacion_estable_y_total(
    cliente_con_datos: TestClient,
) -> None:
    primera = cliente_con_datos.get("/api/eventos", params={"offset": 0, "limit": 50})
    assert primera.status_code == 200
    cuerpo = primera.json()
    assert cuerpo["total"] > 100  # hay miles de eventos
    assert len(cuerpo["eventos"]) == 50
    assert cuerpo["offset"] == 0 and cuerpo["limit"] == 50

    # Cada fila expone la marcación y referencias (D-09/D-16/D-23).
    # Contrato: IDs de intersección/actores (los nombres se resuelven con
    # /api/intersecciones y /api/actores).
    for evento in cuerpo["eventos"]:
        assert evento["es_simulado"] is True
        assert evento["video_url"].startswith("/media/")
        assert evento["actor_principal_id"] > 0
        assert evento["pet_segundos"] > 0
        assert evento["fecha_hora"]

    # Paginación estable: la página 2 continúa exactamente después de la 1.
    segunda = cliente_con_datos.get("/api/eventos", params={"offset": 50, "limit": 50})
    pagina2 = segunda.json()["eventos"]
    assert len(pagina2) == 50
    ids1 = {e["id"] for e in cuerpo["eventos"]}
    ids2 = {e["id"] for e in pagina2}
    assert not ids1 & ids2  # sin solapamiento

    # El total coincide con la suma de páginas recorridas.
    assert cuerpo["total"] == segunda.json()["total"]


def test_eventos_filtro_por_interseccion_devuelve_solo_lo_pedido(
    cliente_con_datos: TestClient, sesion_datos: Session
) -> None:
    inter_id, _actor_id = _ids(sesion_datos)

    respuesta = cliente_con_datos.get("/api/eventos", params={"interseccion_id": inter_id, "limit": 100})
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["total"] > 0
    assert all(e["interseccion_id"] == inter_id for e in cuerpo["eventos"])

    # Filtro que no corresponde a ninguna intersección → vacío, no error.
    vacio = cliente_con_datos.get("/api/eventos", params={"interseccion_id": 99999})
    assert vacio.status_code == 200
    assert vacio.json()["total"] == 0
    assert vacio.json()["eventos"] == []


def test_eventos_filtro_por_actor_principal_y_rango_fechas(
    cliente_con_datos: TestClient, sesion_datos: Session
) -> None:
    _inter_id, actor_id = _ids(sesion_datos)

    # solo_actor_principal: el actor secundario (si existe) no cuenta (D-17).
    principal = cliente_con_datos.get(
        "/api/eventos", params={"actor_id": actor_id, "solo_actor_principal": True, "limit": 100}
    )
    assert principal.status_code == 200
    cuerpo = principal.json()
    assert cuerpo["total"] > 0
    assert all(e["actor_principal_id"] == actor_id for e in cuerpo["eventos"])

    # Rango de fechas: desde después del fin del dataset → vacío.
    vacio = cliente_con_datos.get(
        "/api/eventos", params={"fecha_desde": "2026-11-01T00:00:00"}
    )
    assert vacio.status_code == 200
    assert vacio.json()["total"] == 0

    # Rango que cubre todo el dataset → mismo total que sin filtro de fecha.
    completo = cliente_con_datos.get(
        "/api/eventos", params={"fecha_desde": "2026-01-01T00:00:00", "fecha_hasta": "2026-12-31T23:59:59"}
    )
    sin_filtro = cliente_con_datos.get("/api/eventos", params={"limit": 1})
    assert completo.json()["total"] == sin_filtro.json()["total"]


# ---------------------------------------------------------------- guardia de contrato cronológico (Fase 2)
def test_eventos_contrato_cronologico_intacto_tras_motor_prioridades(
    cliente_con_datos: TestClient,
) -> None:
    """Guardia: /api/eventos conserva su contrato EXACTO tras crear el motor.

    El modo prioritario vive completo en /api/prioridades (routers/prioridades.py);
    este endpoint NO cambia: mismo shape de fila, orden por fecha ascendente y
    paginación estable (hallazgo HIGH de revisión — contradicción de endpoints).
    """
    primera = cliente_con_datos.get("/api/eventos", params={"offset": 0, "limit": 50})
    assert primera.status_code == 200
    cuerpo = primera.json()

    # Shape EXACTO de EventoAPIDTO: sin campos del modo prioritario (rank,
    # banda, es_actor_prioritario, recurrencia, criterio, fuente, periodo...).
    campos_esperados = {
        "id", "interseccion_id", "fecha_hora", "pet_segundos",
        "actor_principal_id", "actor_secundario_id", "es_simulado", "video_url",
    }
    for evento in cuerpo["eventos"]:
        assert set(evento.keys()) == campos_esperados

    # Orden cronológico: fecha ascendente (con id como clave de desempate).
    claves = [(e["fecha_hora"], e["id"]) for e in cuerpo["eventos"]]
    assert claves == sorted(claves)

    # Contrato de paginación intacto.
    assert cuerpo["offset"] == 0 and cuerpo["limit"] == 50
    segunda = cliente_con_datos.get("/api/eventos", params={"offset": 50, "limit": 50})
    ids1 = {e["id"] for e in cuerpo["eventos"]}
    ids2 = {e["id"] for e in segunda.json()["eventos"]}
    assert not ids1 & ids2
    assert cuerpo["total"] == segunda.json()["total"]

    # Sin parámetro de orden: el endpoint no acepta modo prioridad.
    con_orden = cliente_con_datos.get(
        "/api/eventos", params={"orden": "prioridad", "limit": 5}
    )
    assert con_orden.status_code == 200  # FastAPI ignora params desconocidos
    assert set(con_orden.json()["eventos"][0].keys()) == campos_esperados
