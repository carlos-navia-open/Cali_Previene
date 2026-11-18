"""Catálogo de actores viales (D-15): 6 actores con peso relativo de severidad."""
from sqlalchemy import Float, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class ActorVial(Base):
    __tablename__ = "actor_vial"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(80), unique=True)
    peso_relativo: Mapped[float] = mapped_column(Float)
