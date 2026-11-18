"""Pruebas tracer de la Fase 1: la ruta viva de extremo a extremo.

Verifica cada capa por separado (criterio `done` del plan 01-01):
(1) el proveedor lee SOLO el JSON CGM y produce 5 intersecciones y 6 actores;
(2) el generador produce eventos con es_simulado=true y video_url bajo /media/;
(3) la ingesta persiste todo-o-nada y deja fila en registro_ingesta;
(4) GET /api/admin/ingesta/estado devuelve total>0, periodo y fuente;
(5) GET /api/health responde 200;
(6) slug_interseccion es determinista y está probada.
"""
from __future__ import annotations

from collections import Counter

from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.models import ActorVial, EventoNearness, Interseccion, RegistroIngesta
from app.providers.factory import get_proveedor
from app.services.generador import slug_interseccion


# ---------------------------------------------------------------- (1) proveedor
def test_proveedor_produce_5_intersecciones_y_6_actores() -> None:
    proveedor = get_proveedor()
    intersecciones = proveedor.cargar_intersecciones()
    actores = proveedor.cargar_actores()
    assert len(intersecciones) == 5
    assert len(actores) == 6
    assert {a.nombre for a in actores} == {
        "Automóvil",
        "Motocicleta",
        "Camión",
        "Bicicleta",
        "Bus",
        "Van",
    }
    assert proveedor.nombre() == "simulado"


def test_proveedor_carga_agregados_incluido_promedio() -> None:
    proveedor = get_proveedor()
    agregados = proveedor.cargar_agregados()
    # 5 intersecciones × 3 periodos × 6 actores = 90 celdas.
    assert len(agregados) == 90
    promedios = {a.periodo_etiqueta for a in agregados if a.es_promedio}
    assert len(promedios) == 1  # el periodo "Promedio del periodo" está presente (D-18)


# ---------------------------------------------------------------- (2) generador
def test_eventos_generados_simulados_con_video_bajo_media() -> None:
    proveedor = get_proveedor()
    eventos = proveedor.cargar_eventos()
    assert eventos, "el generador debe producir eventos"
    assert all(e.es_simulado for e in eventos)
    assert all(e.pet_segundos > 0 for e in eventos)
    assert all(
        e.video_url is not None and e.video_url.startswith("/media/clips/")
        for e in eventos
    )
    # video_url fijo por intersección (D-22): un único slug por intersección.
    por_interseccion: Counter[str | None] = Counter(
        e.video_url for e in eventos if e.interseccion == "Carrera 56 - Calle 9"
    )
    assert list(por_interseccion) == ["/media/clips/carrera56-calle9.mp4"]


def test_slug_interseccion_es_determinista() -> None:
    assert slug_interseccion("Carrera 56 - Calle 9") == "carrera56-calle9"
    assert slug_interseccion("Calle 25 - Avenida 2N") == "calle25-avenida2n"
    assert slug_interseccion("Calle 5 - Carrera 80") == "calle5-carrera80"
    assert slug_interseccion("Calle 9 - Carrera 50") == "calle9-carrera50"
    assert slug_interseccion("Calle 6 - Carrera 29") == "calle6-carrera29"
    # Determinista: misma entrada, misma salida.
    assert slug_interseccion("Carrera 56 - Calle 9") == slug_interseccion(
        "Carrera 56 - Calle 9"
    )


# ---------------------------------------------------------------- (3-4) ingesta
def test_ingesta_y_estado_de_extremo_a_extremo(cliente: TestClient) -> None:
    # POST → 201 (ruta viva del walking skeleton).
    respuesta = cliente.post("/api/admin/ingesta")
    assert respuesta.status_code == 201, respuesta.text
    carga = respuesta.json()
    assert carga["total_eventos"] > 0
    assert carga["fuente"] == "simulado"
    assert carga["es_simulado"] is True  # D-09: marcación visible en API
    assert carga["periodo_inicio"] is not None
    assert carga["periodo_fin"] is not None

    # GET estado refleja lo cargado (D-20).
    estado = cliente.get("/api/admin/ingesta/estado")
    assert estado.status_code == 200
    cuerpo = estado.json()
    assert cuerpo["total_eventos"] == carga["total_eventos"]
    assert cuerpo["fuente"] == "simulado"
    assert cuerpo["es_simulado"] is True
    assert cuerpo["ultima_ingesta"] is not None

    # Segunda carga seguida → 409 con sugerencia de recargar.
    repetida = cliente.post("/api/admin/ingesta")
    assert repetida.status_code == 409
    assert "recargar" in repetida.json()["detail"].lower()


def test_ingesta_persiste_catalogos_eventos_y_registro(
    cliente: TestClient, sesion_prueba
) -> None:
    assert cliente.post("/api/admin/ingesta").status_code == 201

    assert sesion_prueba.scalar(select(func.count(Interseccion.id))) == 5
    assert sesion_prueba.scalar(select(func.count(ActorVial.id))) == 6

    eventos = sesion_prueba.scalars(select(EventoNearness)).all()
    assert eventos
    assert all(e.es_simulado for e in eventos)  # D-09 en BD
    assert all(e.fuente == "simulado" for e in eventos)
    assert all(e.video_url and e.video_url.startswith("/media/") for e in eventos)
    # El registro de ingesta quedó con una fila exitosa (D-20).
    registros = sesion_prueba.scalars(select(RegistroIngesta)).all()
    assert len(registros) == 1
    assert registros[0].exito is True
    assert registros[0].total_eventos == len(eventos)


# ------------------------------------------------------------------- (5) health
def test_health_responde_ok(cliente: TestClient) -> None:
    respuesta = cliente.get("/api/health")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"status": "ok"}
