"""DTOs de la frontera `ProveedorEventos` (DATA-03).

Espejan el contrato del JSON CGM. Un proveedor real (API CGM) implementa
la misma interfaz sin tocar la API ni la interfaz (D-12).
"""
from datetime import date, datetime

from pydantic import BaseModel, Field


class InterseccionDTO(BaseModel):
    nombre: str


class ActorVialDTO(BaseModel):
    nombre: str
    peso_relativo: float


class AgregadoDTO(BaseModel):
    """Una celda intersección × periodo × actor del JSON CGM."""

    interseccion: str
    periodo_etiqueta: str
    fecha_inicio: date
    fecha_fin: date
    es_promedio: bool
    total_near_misses: int
    actor: str
    volumen: int
    velocidad_kmh: float | None = None
    ttc_segundos: float | None = None
    peso_relativo: float


class EventoDTO(BaseModel):
    """Un evento nearness individual generado/entregado por el proveedor."""

    interseccion: str
    fecha_hora: datetime
    pet_segundos: float = Field(gt=0)
    actor_principal: str
    actor_secundario: str | None = None
    es_simulado: bool = True
    video_url: str | None = None
    # D-11: causa probable sugerida, viaja por NOMBRE — el proveedor no conoce
    # IDs de BD; la ingesta la resuelve con get-or-create.
    causa_probable: str | None = None
    fuente: str
