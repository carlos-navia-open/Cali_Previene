"""Registro de ingestas (D-20): alimenta el resumen de estado de /admin."""
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class RegistroIngesta(Base):
    __tablename__ = "registro_ingesta"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fecha_ingesta: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    fuente: Mapped[str] = mapped_column(String(100))
    proveedor: Mapped[str] = mapped_column(String(150))
    total_eventos: Mapped[int] = mapped_column(Integer)
    periodo_inicio: Mapped[date | None] = mapped_column(Date, nullable=True)
    periodo_fin: Mapped[date | None] = mapped_column(Date, nullable=True)
    exito: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
