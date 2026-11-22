"""Infraestructura de base de datos: engine SQLite, sesión por request y Base ORM.

Pitfall 1 (RESEARCH): con SQLite + FastAPI se requiere `check_same_thread=False`
y una sesión por request vía dependencia con `yield`.
"""
from collections.abc import Iterator
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import BACKEND_ROOT, get_settings


def _resolver_ruta_sqlite(database_url: str) -> Path | None:
    """Devuelve la ruta del archivo SQLite si la URL es de ese tipo, si no None."""
    prefijo = "sqlite:///"
    if not database_url.startswith(prefijo):
        return None
    ruta = database_url[len(prefijo) :]
    if ruta == ":memory:":
        return None
    # Rutas relativas se resuelven contra backend/, nunca contra el CWD.
    return Path(ruta) if Path(ruta).is_absolute() else BACKEND_ROOT / ruta


def crear_engine(database_url: str) -> "Engine":
    """Crea el engine garantizando los directorios padre (SQLite no los crea).

    En un clon fresco, sin mkdir previo, la primera conexión falla con
    "unable to open database file" (hallazgo de revisión).
    Pública (IN-04): la usa también el CLI (D-13) sin cruzar encapsulamiento.
    IN-01: `check_same_thread=False` es específico del driver sqlite3 —
    inyectarlo con otra URL (p. ej. PostgreSQL, ADR 0001) rompe `create_engine`.
    """
    ruta = _resolver_ruta_sqlite(database_url)
    if ruta is not None:
        ruta.parent.mkdir(parents=True, exist_ok=True)
    connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
    return create_engine(database_url, connect_args=connect_args)


_settings = get_settings()
engine = crear_engine(_settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Base declarativa de todos los modelos ORM (estilo SQLAlchemy 2.0 tipado)."""


def get_session() -> Iterator[Session]:
    """Una sesión por request (patrón del tutorial oficial de FastAPI)."""
    with SessionLocal() as session:
        yield session


def asegurar_directorios_runtime() -> None:
    """Garantiza `data/` (BD) y `static/clips/` (D-23) antes de abrir la BD."""
    ruta = _resolver_ruta_sqlite(_settings.database_url)
    if ruta is not None:
        ruta.parent.mkdir(parents=True, exist_ok=True)
    clips = Path(_settings.clips_dir)
    if not clips.is_absolute():
        clips = BACKEND_ROOT / clips
    clips.mkdir(parents=True, exist_ok=True)
