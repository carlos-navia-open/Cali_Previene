"""Fixtures de pruebas: SQLite temporal en tmp_path + override de get_session.

IMPORTANTE (hallazgo de revisión): el lifespan de la app ejecuta create_all
contra el engine module-level de app/db.py. Este conftest REEMPLAZA
`db_module.engine` y `db_module.SessionLocal` por los del engine de prueba
ANTES de crear el TestClient, y además ejecuta Base.metadata.create_all
explícitamente — la BD de prueba siempre queda con tablas.

Fase 5 (05-01): con la capa de sesión, el fixture `cliente` anula
`usuario_actual` con el usuario "admin" sembrado por el lifespan — las
pruebas previas a la Fase 5 actúan como Administración sin login. Las
pruebas de autenticación y de la matriz de roles usan `cliente_auth_real`,
que NO anula la dependencia y ejercita el login real por cookie.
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


def _preparar_app(sesion_factory: sessionmaker, con_override_auth: bool) -> TestClient:
    """TestClient con la BD de prueba, el override de sesión y — salvo que se
    pida lo contrario — el override de usuario_actual (usuario "admin")."""
    from fastapi import Depends
    from sqlalchemy import select

    from app.auth import usuario_actual
    from app.main import app
    from app.models import Usuario

    def override_get_session() -> Iterator[Session]:
        with sesion_factory() as session:
            yield session

    app.dependency_overrides[db_module.get_session] = override_get_session
    if con_override_auth:

        def usuario_actual_de_pruebas(
            sesion: Session = Depends(override_get_session),
        ) -> Usuario:
            admin = sesion.scalars(select(Usuario).where(Usuario.usuario == "admin")).one()
            return admin

        app.dependency_overrides[usuario_actual] = usuario_actual_de_pruebas

    return TestClient(app)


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
    """TestClient con la BD de prueba ya creada y la dependencia de sesión anulada.

    Fase 5: además anula `usuario_actual` con el admin sembrado — las 121
    pruebas previas a la Fase 5 no hacen login (actúan como Administración).
    """
    # 1. Tablas garantizadas ANTES del TestClient (el lifespan vuelve a
    #    ejecutar create_all contra este mismo engine reemplazado — inofensivo).
    Base.metadata.create_all(engine_prueba)

    # 2. El módulo app.db apunta al engine de prueba (el lifespan lo lee en caliente).
    engine_original = db_module.engine
    session_original = db_module.SessionLocal
    db_module.engine = engine_prueba
    db_module.SessionLocal = sesion_factory

    prueba = _preparar_app(sesion_factory, con_override_auth=True)
    try:
        with prueba:
            yield prueba
    finally:
        app = prueba.app
        app.dependency_overrides.clear()
        db_module.engine = engine_original
        db_module.SessionLocal = session_original


@pytest.fixture
def cliente_auth_real(engine_prueba, sesion_factory: sessionmaker) -> Iterator[TestClient]:
    """TestClient SIN el override de `usuario_actual`: login real por cookie.

    Lo usan test_auth.py y test_roles_matriz.py (Pitfall 9: la matriz hace
    login de verdad y encadena la petición — el TestClient conserva cookies).
    """
    Base.metadata.create_all(engine_prueba)

    engine_original = db_module.engine
    session_original = db_module.SessionLocal
    db_module.engine = engine_prueba
    db_module.SessionLocal = sesion_factory

    prueba = _preparar_app(sesion_factory, con_override_auth=False)
    try:
        with prueba:
            yield prueba
    finally:
        app = prueba.app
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
