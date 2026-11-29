"""Pruebas tracer de la Fase 1: la ruta viva de extremo a extremo.

Verifica cada capa por separado (criterio `done` del plan 01-01):
(1) el proveedor lee SOLO el JSON CGM y produce 5 intersecciones y 7 actores
    (6 vehiculares del JSON + Peatón sintético, ajuste 1 del 2026-11-26);
(2) el generador produce eventos con es_simulado=true y video_url bajo /media/;
(3) la ingesta persiste todo-o-nada y deja fila en registro_ingesta;
(4) GET /api/admin/ingesta/estado devuelve total>0, periodo y fuente;
(5) GET /api/health responde 200;
(6) slug_interseccion es determinista y está probada.
"""
from __future__ import annotations

import re
from collections import Counter

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.models import ActorVial, EventoNearness, Interseccion, RegistroIngesta
from app.providers.factory import get_proveedor
from app.providers.simulado_cgm import (
    INTERSECCION_EVIDENCIA_PEATON,
    PET_PEATON_EVIDENCIA,
    PET_PEATON_RESTO,
    PESO_PEATON,
)
from app.services.generador import slug_interseccion


# ---------------------------------------------------------------- (1) proveedor
def test_proveedor_produce_5_intersecciones_y_7_actores() -> None:
    proveedor = get_proveedor()
    intersecciones = proveedor.cargar_intersecciones()
    actores = proveedor.cargar_actores()
    assert len(intersecciones) == 5
    assert len(actores) == 7  # 6 del JSON + Peatón sintético (ajuste 1, 2026-11-26)
    assert {a.nombre for a in actores} == {
        "Automóvil",
        "Motocicleta",
        "Camión",
        "Bicicleta",
        "Bus",
        "Van",
        "Peatón",
    }
    assert proveedor.nombre() == "simulado"


def test_proveedor_carga_agregados_incluido_promedio() -> None:
    proveedor = get_proveedor()
    agregados = proveedor.cargar_agregados()
    # 5 intersecciones × 3 periodos × 7 actores = 105 celdas.
    assert len(agregados) == 105
    promedios = {a.periodo_etiqueta for a in agregados if a.es_promedio}
    assert len(promedios) == 1  # el periodo "Promedio del periodo" está presente (D-18)


def test_proveedor_agrega_fila_sintetica_de_peaton_por_celda() -> None:
    """Ajuste 1 (2026-11-26): cada celda intersección×periodo trae su Peatón.

    PET 0,59 s en la intersección de la evidencia real (semana 19–25 nov),
    0,90 s en las demás (supuesto); peso 0,8; volumen ≈ 8 % del vehicular de
    la celda (tolerancia ±1 por redondeo, mínimo 1).
    """
    agregados = get_proveedor().cargar_agregados()
    peaton_por_celda: dict[tuple[str, str], list] = {}
    for a in agregados:
        peaton_por_celda.setdefault((a.interseccion, a.periodo_etiqueta), []).append(a)

    celdas = {(a.interseccion, a.periodo_etiqueta) for a in agregados}
    assert len(celdas) == 15  # 5 intersecciones × 3 periodos
    for inter, periodo in celdas:
        filas = peaton_por_celda[(inter, periodo)]
        peaton = next((a for a in filas if a.actor == "Peatón"), None)
        assert peaton is not None, f"{inter}/{periodo} sin fila de Peatón"
        vehicular = sum(a.volumen for a in filas if a.actor != "Peatón")
        # Tolerancia ±1 por redondeo del 8 % (y mínimo de 1 por celdas vacías).
        assert abs(peaton.volumen - round(0.08 * vehicular)) <= 1 or peaton.volumen == 1
        assert peaton.peso_relativo == PESO_PEATON
        assert peaton.velocidad_kmh is None
        esperado_ttc = (
            PET_PEATON_EVIDENCIA if inter == INTERSECCION_EVIDENCIA_PEATON else PET_PEATON_RESTO
        )
        assert peaton.ttc_segundos == esperado_ttc, f"{inter}: {peaton.ttc_segundos}"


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
    # video_url fijo por intersección (D-22): un único slug por intersección,
    # con la extensión REAL del clip en disco (WR-01: .ogv/.webm de Wikimedia;
    # .mp4 solo con el plan B --desde-carpeta o sin clips descargados aún).
    por_interseccion: Counter[str | None] = Counter(
        e.video_url for e in eventos if e.interseccion == "Carrera 56 - Calle 9"
    )
    (url,) = list(por_interseccion)
    assert re.fullmatch(r"/media/clips/carrera56-calle9\.(ogv|webm|mp4)", url)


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


def test_video_url_usa_la_extension_real_del_clip_en_disco(tmp_path, monkeypatch) -> None:
    """WR-01: video_url apunta a la extensión del archivo presente en clips_dir."""
    from app.services import generador

    falso_clips = tmp_path / "clips"
    falso_clips.mkdir()
    monkeypatch.setattr(generador, "_carpeta_clips", lambda: falso_clips)

    # Sin clips en disco se conserva .mp4 (compatibilidad con el contrato D-23).
    assert generador._video_url("carrera56-calle9") == "/media/clips/carrera56-calle9.mp4"

    # Con un .mp4 presente, video_url usa la extensión real (no un .ogv
    # mentiroso): los clips se transcodificaron a .mp4 H.264/AAC tras el
    # hallazgo UAT fase 03 (DEMUXER_ERROR_COULD_NOT_OPEN con .ogv/.webm en el
    # Chromium de la usuaria) — el mp4 va PRIMERO en la preferencia.
    (falso_clips / "carrera56-calle9.mp4").write_bytes(b"\x00\x00\x00 ftyp")
    assert generador._video_url("carrera56-calle9") == "/media/clips/carrera56-calle9.mp4"

    # .mp4 tiene prioridad sobre .ogv y .webm (formato transcoddificado que
    # sí abre en el navegador); sin .mp4 se conservan los originales.
    (falso_clips / "carrera56-calle9.ogv").write_bytes(b"OggS")
    (falso_clips / "carrera56-calle9.webm").write_bytes(b"\x1aE\xdf\xa3")
    assert generador._video_url("carrera56-calle9") == "/media/clips/carrera56-calle9.mp4"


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


def test_toda_video_url_de_la_api_sirve_el_clip_real(cliente: TestClient) -> None:
    """G-01-13: cada video_url distinta responde 200 con Content-Type video/*.

    Regresión del hallazgo UAT: el montaje /media apuntaba a
    backend/static/clips y el segmento "clips" quedaba duplicado en la URL —
    toda video_url devolvía 404. Contrato único (D-22/D-23):
    /media/clips/{slug}{ext} ↔ backend/static/clips/{slug}{ext}.
    """
    from app.services.generador import _carpeta_clips

    # Clon fresco: los clips NO se versionan (D-24). Sin archivos en disco no
    # hay nada que servir — se omite con motivo explícito en español.
    if not any(_carpeta_clips().iterdir()):
        pytest.skip(
            "Sin clips en backend/static/clips (D-24): ejecute "
            "uv run python scripts/descargar_clips.py y repita la verificación."
        )

    assert cliente.post("/api/admin/ingesta").status_code == 201
    # Límite suficiente para cubrir los eventos de las 5 intersecciones.
    pagina = cliente.get("/api/eventos", params={"limit": 1000}).json()
    urls = {e["video_url"] for e in pagina["eventos"] if e["video_url"]}
    assert urls, "la carga simulada debe producir video_url bajo /media/clips/"
    for url in urls:
        assert url.startswith("/media/clips/"), url
        respuesta = cliente.get(url)
        assert respuesta.status_code == 200, f"{url} → {respuesta.status_code}"
        tipo = respuesta.headers["content-type"]
        assert tipo.startswith("video/"), f"{url} → Content-Type {tipo}"


def test_ingesta_persiste_catalogos_eventos_y_registro(
    cliente: TestClient, sesion_prueba
) -> None:
    assert cliente.post("/api/admin/ingesta").status_code == 201

    assert sesion_prueba.scalar(select(func.count(Interseccion.id))) == 5
    # Ajuste 1 (2026-11-26): catálogo de 7 actores (6 del JSON + Peatón).
    assert sesion_prueba.scalar(select(func.count(ActorVial.id))) == 7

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
