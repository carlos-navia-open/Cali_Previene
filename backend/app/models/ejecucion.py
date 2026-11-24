"""Ejecución del caso y su evidencia (D-01..D-03, D-11; EXEC-01/02).

- La ejecución es el registro de quien EJECUTÓ la decisión vigente: nota
  obligatoria (qué se hizo), fecha real obligatoria y ≥1 fotografía (D-01/D-02).
- La transición de estado vive en `Decision` (in-place en la fila vigente —
  Pitfall 2 de 04-RESEARCH): el historial append-only protege el CONTENIDO de
  la decisión; la auditoría de la transición vive AQUÍ (quién, cuándo, evidencia).
- La evidencia se guarda por referencia (D-03, patrón video_url): los binarios
  viven en la carpeta de estáticos (`evidencias_dir`) y la BD solo guarda la
  ruta relativa servida por /media — JAMÁS una ruta derivada del cliente.
"""
from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Ejecucion(Base):
    """Registro de ejecución de una decisión (D-01..D-04, D-11).

    - `decision_id` apunta a la fila VIGENTE del evento: solo la decisión
      vigente acepta ejecución (409 si llega una versión histórica).
    - `responsable_id` es quien EJECUTÓ (D-04: sugerido de la decisión y
      editable); el cierre exige una identidad distinta (D-06 — no juez y
      parte, guard server-side en services/ejecucion.py).
    - `proxima_revision` se sugiere a +28 días de la fecha real (D-11) y es
      editable por quien registra.
    """

    __tablename__ = "ejecucion"
    __table_args__ = (
        # Consulta principal: la ejecución (vigente) de un caso.
        Index("ix_ejecucion_decision", "decision_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    decision_id: Mapped[int] = mapped_column(ForeignKey("decision.id"), index=True)
    responsable_id: Mapped[int] = mapped_column(ForeignKey("persona.id"))
    nota: Mapped[str] = mapped_column(String(2000))  # D-01: obligatoria, qué se hizo
    fecha_real: Mapped[date] = mapped_column(Date)  # D-02: fecha real obligatoria
    # D-11: sugerida a +28 días de la fecha real, editable.
    proxima_revision: Mapped[date | None] = mapped_column(Date, nullable=True)
    # Fecha de registro naive local (mismo Supuesto A8 de Fase 3).
    fecha_registro: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class Evidencia(Base):
    """Archivo de evidencia de una ejecución (D-03).

    - `ruta` es RELATIVA bajo la raíz estática del backend (p. ej.
      "evidencias/{uuid}.png") — patrón D-23: la URL servida es
      `/media/{ruta}` y el nombre del archivo lo genera el SERVIDOR
      (uuid4().hex + extensión whitelist); el nombre del cliente JAMÁS
      participa en rutas (T-04-01: path traversal).
    - `nombre_original` es SOLO trazabilidad (nunca se usa para rutas).
    """

    __tablename__ = "evidencia"
    __table_args__ = (
        Index("ix_evidencia_ejecucion", "ejecucion_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    ejecucion_id: Mapped[int] = mapped_column(ForeignKey("ejecucion.id"), index=True)
    ruta: Mapped[str] = mapped_column(String(500))
    tipo: Mapped[str] = mapped_column(String(20))  # "foto" | "documento"
    nombre_original: Mapped[str | None] = mapped_column(String(255), nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
