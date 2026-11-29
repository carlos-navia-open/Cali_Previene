"""Catálogo de recomendaciones organizado por causa probable (REC-01/REC-02, D-11/D-14).

La recomendación debe ser lógica según qué provocó el casi-accidente: cada
ítem declara su causa probable y el sistema filtra las sugerencias por la
causa marcada en el evento (D-11). El seed sigue siendo el punto de partida,
pero desde la Fase 5 (D-04/D-13) el CRUD vive en /admin
(routers/admin_catalogos.py): el catálogo se gestiona desde la interfaz. Sigue
FUERA del ciclo de purga de la ingesta: son datos de referencia del producto.
"""
from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class CausaProbable(Base):
    __tablename__ = "causa_probable"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(80), unique=True)


class RecomendacionCatalogo(Base):
    __tablename__ = "recomendacion_catalogo"

    id: Mapped[int] = mapped_column(primary_key=True)
    # Organización por causa probable (D-11/D-14).
    causa_probable_id: Mapped[int] = mapped_column(
        ForeignKey("causa_probable.id"), index=True
    )
    # Los 6 campos de REC-02.
    titulo: Mapped[str] = mapped_column(String(150))
    tipo_intervencion: Mapped[str] = mapped_column(String(80))
    riesgo_que_ataca: Mapped[str] = mapped_column(String(300))
    # Lenguaje no técnico (D-14 de Fase 2).
    descripcion: Mapped[str] = mapped_column(String(1000))
    # Referencia informativa — NUNCA precargados en el formulario (D-10).
    responsable_tipico: Mapped[str] = mapped_column(String(150))
    plazo_tipico: Mapped[str] = mapped_column(String(80))
    prerrequisitos: Mapped[str] = mapped_column(String(300))
    # D-09: la solución puede requerir apoyo de otra institución.
    requiere_apoyo_externo: Mapped[bool] = mapped_column(Boolean, default=False)
