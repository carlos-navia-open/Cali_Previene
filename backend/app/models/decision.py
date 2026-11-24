"""Decisión append-only por evento (REC-04, D-06/D-07/D-08).

Cambiar o anular una decisión INSERTA una versión nueva (v1, v2, …); jamás se
actualiza ni se elimina una fila registrada (D-07: "la decisión queda como
historial"). La vigente es la de mayor versión.

Fase 4 (Pitfall 2 de 04-RESEARCH — enmienda D-05): el append-only protege el
CONTENIDO de la decisión (recomendación/texto/responsables de cada versión);
el ESTADO del caso es flujo de trabajo y se actualiza IN-PLACE en la fila
vigente (en_curso → seguimiento → cerrada). Las transiciones quedan auditadas
en la tabla `ejecucion` (quién, cuándo, evidencia) y en las columnas de
cierre de abajo — NUNCA se crea una versión nueva cuyo único cambio sea el
estado.
"""
from datetime import date, datetime

from sqlalchemy import (
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

# D-08: enum completo desde Fase 3 — en Fase 3 solo se crean filas
# "decidida" y "anulada"; las demás las mueve la ejecución en Fase 4.
# El valor "vencida" NUNCA se almacena: se derivará en Fase 4 comparando
# fecha_objetivo.
ESTADOS_DECISION = ("decidida", "en_curso", "seguimiento", "cerrada", "anulada")

# Etiquetas es-CO servidas por el backend — el cliente NUNCA deriva etiquetas.
ETIQUETAS_ESTADO = {
    "decidida": "Decidida",
    "en_curso": "En curso",
    "seguimiento": "Seguimiento",
    "cerrada": "Cerrada",
    "anulada": "Anulada",
}


class Decision(Base):
    """Versión de decisión append-only (D-06/D-07).

    NUNCA usar el versionado optimista del ORM: ese mecanismo actualiza la
    MISMA fila y destruye el historial — aquí cada cambio es una fila nueva
    (Pitfall 1 de 03-RESEARCH).
    """

    __tablename__ = "decision"
    __table_args__ = (
        # La integridad del historial la garantiza la BD: una versión por evento.
        UniqueConstraint("evento_id", "version", name="uq_decision_evento_version"),
        Index("ix_decision_evento_version", "evento_id", "version"),
        Index("ix_decision_estado", "estado"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    evento_id: Mapped[int] = mapped_column(
        ForeignKey("evento_nearness.id"), index=True
    )
    version: Mapped[int] = mapped_column(Integer)
    estado: Mapped[str] = mapped_column(String(20))
    recomendacion_id: Mapped[int | None] = mapped_column(
        ForeignKey("recomendacion_catalogo.id"), nullable=True
    )
    texto_final: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    # Quién ejecutará y quién registró — catálogo de personas (D-09).
    responsable_id: Mapped[int] = mapped_column(ForeignKey("persona.id"))
    registrado_por_id: Mapped[int] = mapped_column(ForeignKey("persona.id"))
    # D-09: apoyo externo (nombre/cargo/institución que también participa).
    apoyo_externo: Mapped[str | None] = mapped_column(String(300), nullable=True)
    fecha_objetivo: Mapped[date | None] = mapped_column(Date, nullable=True)
    # D-08 (Fase 4): auditoría del CIERRE del caso — quien cierra (identidad
    # distinta del ejecutor de la última ejecución, D-06), cuándo y sus
    # observaciones OPCIONALES. Viven en la fila vigente, in-place (Pitfall 2).
    cerrada_por_id: Mapped[int | None] = mapped_column(
        ForeignKey("persona.id"), nullable=True
    )
    fecha_cierre: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    observaciones_cierre: Mapped[str | None] = mapped_column(
        String(1000), nullable=True
    )
    # Fecha de registro naive local (Supuesto A8) — sin conversión de zonas.
    fecha_registro: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
