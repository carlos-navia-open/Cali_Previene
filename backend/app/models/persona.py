"""Catálogo simple de personas para decisiones (D-09, ADR-0002).

Sin login en Fase 3: las listas de decisores y ejecutores son catálogos
simples; la identidad real de usuario llega con los roles en Fase 5.
"""
from sqlalchemy import Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Persona(Base):
    __tablename__ = "persona"
    __table_args__ = (Index("ix_persona_rol", "rol"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120), unique=True)
    # Valores válidos: "decision" (quien registra) | "ejecucion" (quien ejecuta).
    # La validación del valor vive en el schema (Literal), no en la BD — patrón D-08.
    rol: Mapped[str] = mapped_column(String(20))
