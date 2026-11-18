"""Pruebas del ciclo de ingesta: purgar/recargar todo-o-nada, registro y CLI (D-11, D-13, D-14)."""
from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.models import EventoNearness, RegistroIngesta
from app.services.ingesta import ServicioIngesta


@pytest.fixture
def cliente_con_datos(cliente: TestClient) -> TestClient:
    """Cliente con la fuente simulada ya cargada."""
    respuesta = cliente.post("/api/admin/ingesta")
    assert respuesta.status_code == 201
    return cliente


@pytest.fixture
def sesion_datos(sesion_prueba) -> Iterator:
    """Sesión con eventos reales sembrados a propósito (es_simulado=FALSE)."""
    from datetime import datetime

    from app.models import ActorVial, Interseccion

    inter = Interseccion(nombre="Intersección de prueba")
    actor = ActorVial(nombre="Actor de prueba", peso_relativo=1.0)
    sesion_prueba.add_all([inter, actor])
    sesion_prueba.flush()
    sesion_prueba.add(
        EventoNearness(
            interseccion_id=inter.id,
            fecha_hora=datetime(2026, 3, 1, 8, 0, 0),
            pet_segundos=2.5,
            actor_principal_id=actor.id,
            es_simulado=False,  # dato "real": debe sobrevivir a la purga (D-11)
            video_url=None,
            fuente="api_cgm",
        )
    )
    sesion_prueba.commit()
    return sesion_prueba


# ------------------------------------------------------------------ API (D-14)
def test_purgar_borra_solo_simulados_y_recarga(cliente_con_datos: TestClient, sesion_prueba) -> None:
    # Sembrar un evento "real" que debe sobrevivir (D-11).
    from datetime import datetime

    from app.models import ActorVial, Interseccion

    inter = Interseccion(nombre="Intersección real")
    actor = ActorVial(nombre="Actor real", peso_relativo=1.0)
    sesion_prueba.add_all([inter, actor])
    sesion_prueba.flush()
    sesion_prueba.add(
        EventoNearness(
            interseccion_id=inter.id,
            fecha_hora=datetime(2026, 3, 1, 8, 0, 0),
            pet_segundos=2.5,
            actor_principal_id=actor.id,
            es_simulado=False,
            video_url=None,
            fuente="api_cgm",
        )
    )
    sesion_prueba.commit()

    estado_antes = cliente_con_datos.get("/api/admin/ingesta/estado").json()
    assert estado_antes["total_eventos"] > 0

    # Purgar → 200 y borra SOLO los simulados.
    purga = cliente_con_datos.delete("/api/admin/ingesta")
    assert purga.status_code == 200
    estado_purga = purga.json()
    assert estado_purga["total_eventos"] == 1  # sobrevivió solo el "real"

    restantes = sesion_prueba.scalars(select(EventoNearness)).all()
    assert len(restantes) == 1
    assert restantes[0].es_simulado is False
    assert restantes[0].fuente == "api_cgm"

    # Recargar → 200 y deja el MISMO total que una carga desde cero.
    recarga = cliente_con_datos.post("/api/admin/ingesta/recargar")
    assert recarga.status_code == 200
    estado_recarga = recarga.json()
    assert estado_recarga["total_eventos"] == estado_antes["total_eventos"]
    assert estado_recarga["es_simulado"] is True


def test_cargar_dos_veces_responde_409_con_sugerencia(cliente_con_datos: TestClient) -> None:
    repetida = cliente_con_datos.post("/api/admin/ingesta")
    assert repetida.status_code == 409
    assert "recargar" in repetida.json()["detail"].lower()


def test_toda_operacion_queda_en_registro_ingesta(
    cliente_con_datos: TestClient, sesion_prueba
) -> None:
    cliente_con_datos.delete("/api/admin/ingesta")
    cliente_con_datos.post("/api/admin/ingesta/recargar")

    registros = sesion_prueba.scalars(select(RegistroIngesta)).all()
    assert len(registros) == 1  # la recarga registra UNA fila nueva
    assert registros[0].exito is True
    assert registros[0].total_eventos > 0
    assert registros[0].fuente == "simulado"


# ------------------------------------------------------------------ CLI (D-13)
def test_cli_ejecuta_cargar_purgar_recargar(tmp_path, monkeypatch, capsys) -> None:
    """El CLI ejecuta las tres operaciones contra una BD temporal (D-13)."""
    from app import db as db_module
    from app.cli_ingesta import main as cli_main

    ruta_bd = tmp_path / "cli.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{ruta_bd.as_posix()}")

    # Reconstruir el engine del módulo con la BD temporal.
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    engine_cli = create_engine(
        f"sqlite:///{ruta_bd.as_posix()}", connect_args={"check_same_thread": False}
    )
    SessionCli = sessionmaker(bind=engine_cli, autoflush=False, expire_on_commit=False)
    monkeypatch.setattr(db_module, "engine", engine_cli)
    monkeypatch.setattr(db_module, "SessionLocal", SessionCli)

    from app.db import Base

    Base.metadata.create_all(engine_cli)

    assert cli_main(["cargar"]) == 0
    salida = capsys.readouterr().out.lower()
    # El CLI imprime el resumen de estado con la operación exitosa.
    assert "eventos en la base" in salida
    total_cargado = SessionCli().scalar(select(func.count(EventoNearness.id)))
    assert total_cargado and total_cargado > 0

    assert cli_main(["purgar"]) == 0
    assert SessionCli().scalar(select(func.count(EventoNearness.id))) == 0

    assert cli_main(["recargar"]) == 0
    assert SessionCli().scalar(select(func.count(EventoNearness.id))) == total_cargado
    salida_final = capsys.readouterr().out.lower()
    assert "eventos en la base" in salida_final


def test_cli_operacion_invalida_devuelve_codigo_2(tmp_path, monkeypatch, capsys) -> None:
    from app import db as db_module
    from app.cli_ingesta import main as cli_main

    ruta_bd = tmp_path / "cli2.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{ruta_bd.as_posix()}")
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    engine_cli = create_engine(
        f"sqlite:///{ruta_bd.as_posix()}", connect_args={"check_same_thread": False}
    )
    monkeypatch.setattr(db_module, "engine", engine_cli)
    monkeypatch.setattr(db_module, "SessionLocal", sessionmaker(bind=engine_cli))
    from app.db import Base

    Base.metadata.create_all(engine_cli)

    assert cli_main(["operacion-fantasma"]) == 2
