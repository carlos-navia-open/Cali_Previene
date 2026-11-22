"""Tablas de agregados del JSON CGM (D-18).

Conservan los indicadores agregados por intersección × periodo × actor:
sirven para verificar la calibración del generador y como línea base del
comparativo antes/después de la Fase 4.
"""
from datetime import date

from sqlalchemy import Boolean, Date, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class PeriodoAgregado(Base):
    __tablename__ = "periodo_agregado"
    __table_args__ = (
        UniqueConstraint("interseccion_id", "etiqueta", name="uq_periodo_interseccion"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    interseccion_id: Mapped[int] = mapped_column(ForeignKey("interseccion.id"), index=True)
    etiqueta: Mapped[str] = mapped_column(String(120))
    fecha_inicio: Mapped[date] = mapped_column(Date)
    fecha_fin: Mapped[date] = mapped_column(Date)
    total_near_misses: Mapped[int] = mapped_column(Integer)
    # Pitfall 3: el periodo "Promedio" se conserva como agregado derivado
    # pero NUNCA genera eventos.
    es_promedio: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    # WR-02: fuente que cargó el periodo (misma convención que RegistroIngesta
    # y EventoNearness.fuente). La purga de datos simulados borra SOLO los
    # periodos/agregados de la fuente simulada — los de una fuente real
    # (ADR 0003) sobreviven, igual que sus eventos (D-11).
    fuente: Mapped[str] = mapped_column(String(100))


class AgregadoActor(Base):
    __tablename__ = "agregado_actor"
    __table_args__ = (
        UniqueConstraint("periodo_id", "actor_id", name="uq_agregado_periodo_actor"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    periodo_id: Mapped[int] = mapped_column(ForeignKey("periodo_agregado.id"), index=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("actor_vial.id"), index=True)
    volumen: Mapped[int] = mapped_column(Integer)
    velocidad_kmh: Mapped[float | None] = mapped_column(Float, nullable=True)
    # Pitfall 4: TTC faltante en la fuente (3 celdas null) → nullable.
    ttc_segundos: Mapped[float | None] = mapped_column(Float, nullable=True)
    peso_relativo: Mapped[float] = mapped_column(Float)
