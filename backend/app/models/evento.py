"""Tabla de hechos del modelo por evento (DATA-02).

Un evento nearness = un casi-accidente: intersección, fecha/hora, PET,
actor principal (D-16/D-17), actor secundario opcional, marcación simulado
(D-09/D-11) y video por referencia (D-23).
"""
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class EventoNearness(Base):
    __tablename__ = "evento_nearness"
    __table_args__ = (
        # D-17: la priorización de Fase 2 solo mira el actor principal y ordena por PET.
        Index("ix_evento_actor_principal_pet", "actor_principal_id", "pet_segundos"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    interseccion_id: Mapped[int] = mapped_column(
        ForeignKey("interseccion.id"), index=True
    )
    # Hora local de Colombia, naive (sin DST — Supuesto A8).
    fecha_hora: Mapped[datetime] = mapped_column(DateTime, index=True)
    # PET > 0 siempre (Pitfall 4); PET < 1 s = evento crítico.
    pet_segundos: Mapped[float] = mapped_column(Float, index=True)
    actor_principal_id: Mapped[int] = mapped_column(
        ForeignKey("actor_vial.id"), index=True
    )
    actor_secundario_id: Mapped[int | None] = mapped_column(
        ForeignKey("actor_vial.id"), nullable=True
    )
    # D-09/D-11: marcación simulado NOT NULL — la purga todo-o-nada solo borra estas filas.
    es_simulado: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    # D-18 (Fase 4): banda CONGELADA con que fue clasificado el evento —
    # trazabilidad del porqué en algún momento eso había sido considerado
    # crítico. NOT NULL SIN default ORM: el valor se calcula en la inserción
    # (ingesta: banda_de(pet, umbrales vigentes); fixtures: banda_de(pet)) —
    # un default enmascararía inserciones que olvidan la banda. Cambiar los
    # umbrales NO reescribe esta columna (solo el comparativo recalcula).
    banda: Mapped[str] = mapped_column(String(20), nullable=False)
    # D-23: video por referencia — ruta relativa bajo /media/, nunca URL arbitraria (T-1-03).
    video_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    # D-11/D-14: causa probable marcada en el evento (RESEARCH Pattern 3).
    # El llenado de datos llega en el plan 03-02.
    causa_probable_id: Mapped[int | None] = mapped_column(
        ForeignKey("causa_probable.id"), nullable=True
    )
    fuente: Mapped[str] = mapped_column(String(100))
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
