"""Parámetros de bandas de severidad (D-16/D-17) — COMP-03.

Una sola fila con los umbrales GLOBALES: tablero, tarjeta y comparativo
comparten la misma vara (D-17 — alcance global, simple y explicable para el
piloto). Se siembra en el lifespan (get-or-create idempotente) y se edita
desde /admin (04-04) o por la API — sin tocar código (D-16).
"""
from datetime import datetime

from sqlalchemy import DateTime, Float
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class ParametrosBandas(Base):
    """Umbrales de severidad en BD (D-16/D-17).

    - `critico_max`: PET < critico_max → banda "critico".
    - `alto_max`: critico_max <= PET < alto_max → "alto"; PET >= alto_max →
      "moderado" con límite superior ABIERTO (un PET de 6,2 s también es
      moderado).
    - Cambiar estos valores NO reescribe la banda congelada ni el PET de
      ningún evento (D-18): solo afecta a eventos que lleguen después y al
      recálculo del comparativo.
    """

    __tablename__ = "parametros_bandas"

    id: Mapped[int] = mapped_column(primary_key=True)
    critico_max: Mapped[float] = mapped_column(Float)
    alto_max: Mapped[float] = mapped_column(Float)
    actualizado_en: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
