"""Fixtures de pruebas: SQLite temporal en tmp_path + override de get_session.

IMPORTANTE (hallazgo de revisión): el lifespan de la app ejecuta create_all
contra el engine module-level de app/db.py. Este conftest REEMPLAZA
`db_module.engine` y `db_module.SessionLocal` por los del engine de prueba
ANTES de crear el TestClient, y además ejecuta Base.metadata.create_all
explícitamente — la BD de prueba siempre queda con tablas.
"""
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app import db as db_module
from app.config import get_settings
from app.db import Base


@pytest.fixture
def evidencias_tmp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """Redirige la carpeta de evidencias a tmp_path — NINGÚN binario entra al
    repo (D-03).

    MECANISMO (hallazgo de revisión de 04-01): get_settings está cacheada con
    @lru_cache, así que el monkeypatch del env var EVIDENCIAS_DIR (que
    pydantic-settings lee por nombre de campo) DEBE ir acompañado de
    get_settings.cache_clear() ANTES de la prueba y de nuevo al final — con
    monkeypatch.undo() primero para que la caché no conserve la ruta temporal.
    """
    destino = tmp_path / "evidencias"
    monkeypatch.setenv("EVIDENCIAS_DIR", str(destino))
    get_settings.cache_clear()
    try:
        yield destino
    finally:
        monkeypatch.undo()
        get_settings.cache_clear()


@pytest.fixture
def engine_prueba(tmp_path: Path):
    """Engine SQLite temporal único por prueba."""
    from sqlalchemy.engine import Engine

    ruta = (tmp_path / "prueba.db").as_posix()
    return create_engine(
        f"sqlite:///{ruta}", connect_args={"check_same_thread": False}
    )


@pytest.fixture
def sesion_factory(engine_prueba) -> sessionmaker:
    """Sessionmaker ligado al SQLite temporal."""
    return sessionmaker(bind=engine_prueba, autoflush=False, expire_on_commit=False)


@pytest.fixture
def cliente(engine_prueba, sesion_factory: sessionmaker) -> Iterator[TestClient]:
    """TestClient con la BD de prueba ya creada y la dependencia de sesión anulada."""
    # 1. Tablas garantizadas ANTES del TestClient (el lifespan vuelve a
    #    ejecutar create_all contra este mismo engine reemplazado — inofensivo).
    Base.metadata.create_all(engine_prueba)

    # 2. El módulo app.db apunta al engine de prueba (el lifespan lo lee en caliente).
    engine_original = db_module.engine
    session_original = db_module.SessionLocal
    db_module.engine = engine_prueba
    db_module.SessionLocal = sesion_factory

    def override_get_session() -> Iterator[Session]:
        with sesion_factory() as session:
            yield session

    from app.main import app

    app.dependency_overrides[db_module.get_session] = override_get_session
    try:
        with TestClient(app) as prueba:
            yield prueba
    finally:
        app.dependency_overrides.clear()
        db_module.engine = engine_original
        db_module.SessionLocal = session_original


@pytest.fixture
def sesion(sesion_factory: sessionmaker) -> Iterator[Session]:
    """Sesión directa a la BD de prueba (para verificar catálogos sin API)."""
    with sesion_factory() as s:
        yield s


@pytest.fixture
def sesion_prueba(engine_prueba) -> Iterator[Session]:
    """Sesión sobre el engine de prueba (mismo archivo que usa el cliente)."""
    from sqlalchemy.orm import Session as _Session

    with _Session(bind=engine_prueba) as s:
        yield s
