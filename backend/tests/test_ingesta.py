"""Pruebas del ciclo de ingesta: purgar/recargar todo-o-nada, registro y CLI (D-11, D-13, D-14)."""
from __future__ import annotations

import io
import sys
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


def test_purgar_preserva_registro_y_agregados_de_fuente_real(
    cliente_con_datos: TestClient, sesion_prueba
) -> None:
    """WR-02: la purga NO toca el registro de ingesta (D-20) ni los agregados
    (línea base de Fase 4) de una fuente real — solo borra lo simulado."""
    from datetime import date

    from app.models import ActorVial, AgregadoActor, Interseccion, PeriodoAgregado

    inter = Interseccion(nombre="Intersección real WR-02")
    sesion_prueba.add(inter)
    sesion_prueba.flush()
    periodo_real = PeriodoAgregado(
        interseccion_id=inter.id,
        etiqueta="Ventana real",
        fecha_inicio=date(2026, 6, 11),
        fecha_fin=date(2026, 7, 10),
        total_near_misses=42,
        es_promedio=False,
        fuente="api_cgm",
    )
    sesion_prueba.add(periodo_real)
    sesion_prueba.flush()
    actor = sesion_prueba.scalar(select(ActorVial).order_by(ActorVial.id))
    sesion_prueba.add(
        AgregadoActor(
            periodo_id=periodo_real.id,
            actor_id=actor.id,
            volumen=100,
            velocidad_kmh=30.0,
            ttc_segundos=2.5,
            peso_relativo=1.0,
        )
    )
    sesion_prueba.add(
        RegistroIngesta(
            fuente="api_cgm", proveedor="ProveedorReal", total_eventos=7, exito=True
        )
    )
    sesion_prueba.commit()

    purga = cliente_con_datos.delete("/api/admin/ingesta")
    assert purga.status_code == 200

    # El registro, el periodo y el agregado de la fuente real sobreviven.
    assert (
        sesion_prueba.scalar(
            select(PeriodoAgregado).where(PeriodoAgregado.fuente == "api_cgm")
        )
        is not None
    )
    assert sesion_prueba.scalar(select(AgregadoActor)) is not None
    registros_reales = sesion_prueba.scalars(
        select(RegistroIngesta).where(RegistroIngesta.fuente == "api_cgm")
    ).all()
    assert len(registros_reales) == 1
    # El registro de la fuente simulada sí se borra.
    registros_simulados = sesion_prueba.scalars(
        select(RegistroIngesta).where(RegistroIngesta.fuente == "simulado")
    ).all()
    assert registros_simulados == []


def test_cargar_dos_veces_responde_409_con_sugerencia(cliente_con_datos: TestClient) -> None:
    repetida = cliente_con_datos.post("/api/admin/ingesta")
    assert repetida.status_code == 409
    assert "recargar" in repetida.json()["detail"].lower()


# ------------------------------------------------------------------ purga segura (03-03 Task 2)
def _decidir_evento_simulado(cliente: TestClient, sesion) -> int:
    """Registra una decisión sobre el primer evento simulado cargado."""
    from app.models import Persona

    evento = sesion.query(EventoNearness).filter(EventoNearness.es_simulado.is_(True)).first()
    assert evento is not None
    responsable = Persona(nombre="Agente purga (ejecutor)", rol="ejecucion")
    registrador = Persona(nombre="Funcionaria purga (decisora)", rol="decision")
    sesion.add_all([responsable, registrador])
    sesion.commit()
    respuesta = cliente.post(
        f"/api/eventos/{evento.id}/decisiones",
        json={
            "estado": "decidida",
            "texto_final": "Decisión que debe sobrevivir a la purga",
            "responsable_id": responsable.id,
            "registrado_por_id": registrador.id,
        },
    )
    assert respuesta.status_code == 201, respuesta.text
    return evento.id


def test_recargar_con_decisiones_responde_409_y_no_borra_nada(
    cliente_con_datos: TestClient, sesion_prueba
) -> None:
    """Test 1: recargar con decisiones sobre eventos simulados → 409 operable;
    eventos Y decisiones quedan intactos."""
    _decidir_evento_simulado(cliente_con_datos, sesion_prueba)
    eventos_antes = sesion_prueba.query(EventoNearness).count()

    recarga = cliente_con_datos.post("/api/admin/ingesta/recargar")
    assert recarga.status_code == 409
    assert "decisiones" in recarga.json()["detail"].lower()

    assert sesion_prueba.query(EventoNearness).count() == eventos_antes


def test_purgar_con_decisiones_responde_409_y_no_borra_nada(
    cliente_con_datos: TestClient, sesion_prueba
) -> None:
    """Test 2: purgar con decisiones → 409 y datos intactos."""
    _decidir_evento_simulado(cliente_con_datos, sesion_prueba)
    eventos_antes = sesion_prueba.query(EventoNearness).count()

    purga = cliente_con_datos.delete("/api/admin/ingesta")
    assert purga.status_code == 409
    assert "decisiones" in purga.json()["detail"].lower()

    assert sesion_prueba.query(EventoNearness).count() == eventos_antes


def test_tras_el_409_el_conteo_de_decisiones_no_cambia(
    cliente_con_datos: TestClient, sesion_prueba
) -> None:
    """Test 5 (prueba negativa de la revisión): tras el 409 de purga, la
    MEMORIA de decisión queda intacta — no solo los eventos."""
    from app.models import Decision

    _decidir_evento_simulado(cliente_con_datos, sesion_prueba)
    decisiones_antes = sesion_prueba.query(Decision).count()
    assert decisiones_antes > 0

    cliente_con_datos.delete("/api/admin/ingesta")  # → 409

    assert sesion_prueba.query(Decision).count() == decisiones_antes


def test_recargar_sin_decisiones_preserva_el_catalogo_semilla(
    cliente_con_datos: TestClient, sesion_prueba
) -> None:
    """Test 4: el catálogo semilla sobrevive al ciclo de recarga (datos de
    referencia del producto, no de la fuente — D-13/Pitfall 7)."""
    from app.models import CausaProbable, RecomendacionCatalogo

    causas_antes = sesion_prueba.query(CausaProbable).count()
    recs_antes = sesion_prueba.query(RecomendacionCatalogo).count()
    assert causas_antes > 0 and recs_antes > 0

    recarga = cliente_con_datos.post("/api/admin/ingesta/recargar")
    assert recarga.status_code == 200

    assert sesion_prueba.query(CausaProbable).count() == causas_antes
    assert sesion_prueba.query(RecomendacionCatalogo).count() == recs_antes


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


def test_cli_resumen_unicode_en_stream_cp1252(tmp_path, monkeypatch) -> None:
    """G-01-12: el resumen (→ U+2192, · U+00B7) se emite completo en cp1252.

    Antes del arreglo, imprimir la flecha sobre un stream cp1252 estricto
    lanzaba UnicodeEncodeError dentro de main() y el CLI salía en 1.
    """
    from app import db as db_module
    from app.cli_ingesta import main as cli_main

    ruta_bd = tmp_path / "cli_cp1252.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{ruta_bd.as_posix()}")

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

    # Streams estrictos cp1252 (consola Windows sin PYTHONIOENCODING=utf-8).
    # El CLI debe reconfigurarlos a UTF-8 — tras el print, la lectura del
    # búfer decodifica como UTF-8 y contiene el resumen completo.
    salida = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")
    errores = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")
    monkeypatch.setattr(sys, "stdout", salida)
    monkeypatch.setattr(sys, "stderr", errores)

    # BD vacía: purgar es rápido y basta para ejercitar el resumen.
    assert cli_main(["purgar"]) == 0

    salida.flush()
    salida.seek(0)
    texto = salida.read()  # decodifica como UTF-8 (reconfigure del CLI)
    assert "eventos en la base" in texto.lower()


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
