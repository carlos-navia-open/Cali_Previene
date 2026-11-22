# -*- coding: utf-8 -*-
"""CLI de ingesta (D-13): el MISMO ServicioIngesta que usa la interfaz.

Uso:
    uv run --directory backend python -m app.cli_ingesta cargar
    uv run --directory backend python -m app.cli_ingesta purgar
    uv run --directory backend python -m app.cli_ingesta recargar

Códigos de salida: 0 éxito · 2 operación inválida o error de ingesta.

Nota sobre el nombre: este módulo es `app/cli_ingesta.py` (sin colisión con
`app/services/ingesta.py` — hallazgo de revisión del plan 01-02).
"""
from __future__ import annotations

import sys

from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.db import Base, asegurar_directorios_runtime, crear_engine
from app.providers.base import FuenteNoDisponible
from app.services.ingesta import FuenteYaCargada, ServicioIngesta

USO = "uso: python -m app.cli_ingesta cargar|purgar|recargar"


def _resumen_texto(estado: dict) -> str:
    periodo = f"{estado['periodo_inicio']} → {estado['periodo_fin']}"
    return (
        f"Eventos en la base: {estado['total_eventos']} · "
        f"Periodo: {periodo} · Fuente: {estado['fuente']}"
    )


def main(argumentos: list[str] | None = None) -> int:
    # G-01-12: el resumen imprime → (U+2192) y · (U+00B7); en consolas/pipes
    # Windows cp1252 el print lanzaba UnicodeEncodeError y el proceso salía
    # en 1 con traceback crudo. Se reconfigura SIEMPRE (no solo Windows) la
    # salida estándar y de errores a UTF-8 tolerante (errors="replace") antes
    # del primer print. La guarda cubre streams de prueba (captura de pytest)
    # o redirecciones que no admiten reconfigure.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError, AttributeError):
            pass

    orden = (argumentos or sys.argv[1:])
    if len(orden) != 1 or orden[0] not in {"cargar", "purgar", "recargar"}:
        print(USO, file=sys.stderr)
        print("Operaciones: cargar (POST), purgar (DELETE), recargar (purga + carga).")
        return 2

    # La BD se configura por DATABASE_URL/.env (mismo conmutador que la app).
    # El engine se RECONSTRUYE desde la settings vigente tras cache_clear() —
    # así DATABASE_URL del entorno manda sobre el engine precargado al importar.
    get_settings.cache_clear()
    settings = get_settings()
    asegurar_directorios_runtime()
    engine = crear_engine(settings.database_url)  # IN-04: API pública de app.db
    SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)

    operacion = orden[0]
    with SessionLocal() as session:
        try:
            servicio = ServicioIngesta(session)
        except FuenteNoDisponible as error:  # WR-06: mismo mensaje operable que la API
            print(f"⚠ {error}", file=sys.stderr)
            return 2
        try:
            if operacion == "cargar":
                servicio.cargar()
            elif operacion == "purgar":
                servicio.purgar()
            else:
                servicio.recargar()
        except FuenteYaCargada as error:
            print(f"⚠ {error}", file=sys.stderr)
            return 2
        print(_resumen_texto(servicio.estado()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
