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

from app import db as db_module
from app.config import get_settings
from app.db import Base, asegurar_directorios_runtime
from app.services.ingesta import FuenteYaCargada, ServicioIngesta

USO = "uso: python -m app.cli_ingesta cargar|purgar|recargar"


def _resumen_texto(estado: dict) -> str:
    periodo = f"{estado['periodo_inicio']} → {estado['periodo_fin']}"
    return (
        f"Eventos en la base: {estado['total_eventos']} · "
        f"Periodo: {periodo} · Fuente: {estado['fuente']}"
    )


def main(argumentos: list[str] | None = None) -> int:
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
    engine = db_module._crear_engine(settings.database_url)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)

    operacion = orden[0]
    with SessionLocal() as session:
        servicio = ServicioIngesta(session)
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
