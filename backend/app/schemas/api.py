"""DTOs de la API (Pydantic v2 valida toda la frontera — ASVS V5)."""
from datetime import date, datetime

from pydantic import BaseModel


class UltimaIngestaDTO(BaseModel):
    fecha_ingesta: datetime
    fuente: str
    total_eventos: int
    exito: bool


class EstadoIngestaDTO(BaseModel):
    """Resumen de estado D-20 para /admin."""

    total_eventos: int
    periodo_inicio: date | None = None
    periodo_fin: date | None = None
    fuente: str | None = None
    es_simulado: bool = False
    ultima_ingesta: UltimaIngestaDTO | None = None
