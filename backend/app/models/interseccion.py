"""Catálogo de intersecciones (D-15): las 5 SAST monitoreadas."""
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Interseccion(Base):
    __tablename__ = "interseccion"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(150), unique=True)
