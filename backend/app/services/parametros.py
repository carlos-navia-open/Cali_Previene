"""Servicio de parámetros: umbrales globales de bandas en BD (D-16/D-17).

- Seed get-or-create idempotente invocado en el lifespan (junto a
  `sembrar_catalogos`): una sola fila con 1.0/3.0 (COMP-03).
- `leer_parametros` es la fuente ÚNICA de umbrales para la congelación de la
  ingesta y el recálculo del comparativo (D-17/D-18).
- Toda escritura toma la cerradura compartida con la ingesta (C-3).
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ParametrosBandas
from app.schemas.parametros import ParametrosBandasDTO
from app.services.cerradura import cerradura_ingesta
from app.services.priorizacion import ALTO_MAX_DEFECTO, CRITICO_MAX_DEFECTO


class ParametrosNoSembrados(RuntimeError):
    """La fila de parámetros no existe — fallo de seed (500 ruidoso)."""


def sembrar_parametros(session: Session) -> ParametrosBandas:
    """Get-or-create idempotente de la ÚNICA fila de umbrales (1.0/3.0).

    Los valores iniciales vienen de las constantes compartidas de
    priorizacion.py (defaults de banda_de y seed: UNA sola fuente del número).
    """
    fila = session.scalar(select(ParametrosBandas).limit(1))
    if fila is None:
        fila = ParametrosBandas(
            critico_max=CRITICO_MAX_DEFECTO, alto_max=ALTO_MAX_DEFECTO
        )
        session.add(fila)
        session.commit()
    return fila


def leer_parametros(session: Session) -> tuple[float, float]:
    """Devuelve (critico_max, alto_max) vigentes (D-17 — misma vara global)."""
    fila = session.scalar(select(ParametrosBandas).limit(1))
    if fila is None:
        raise ParametrosNoSembrados(
            "Los parámetros de bandas no están sembrados. Reinicie la aplicación."
        )
    return fila.critico_max, fila.alto_max


def guardar_parametros(session: Session, datos: ParametrosBandasDTO) -> ParametrosBandas:
    """Actualiza la fila única bajo la cerradura compartida (C-3).

    La validación 0 < crítico < alto vive en ParametrosBandasDTO (422 de
    Pydantic antes de llegar aquí).
    """
    with cerradura_ingesta:
        fila = session.scalar(select(ParametrosBandas).limit(1))
        if fila is None:
            fila = ParametrosBandas()
            session.add(fila)
        fila.critico_max = datos.critico_max
        fila.alto_max = datos.alto_max
        fila.actualizado_en = datetime.now()
        session.commit()
        return fila
