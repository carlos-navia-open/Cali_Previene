"""DTOs de la API (Pydantic v2 valida toda la frontera — ASVS V5)."""
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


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


class PrioridadDTO(BaseModel):
    """Una fila del tablero: el evento + los datos que calcula el motor (D-01).

    Una prioridad = UN evento nearness concreto; la cascada se calcula en el
    backend (decisión de stack) y `es_actor_prioritario` expone la regla
    aplicada (PRIOR-02). Los nombres de intersección/actores los resuelve el
    frontend con /api/intersecciones y /api/actores (patrón de /api/eventos).
    """

    id: int
    rank: int  # posición 1-based según la cascada
    pet_segundos: float
    banda: str  # "critico" | "alto" | "moderado" — calculada en backend (D-05/D-06)
    interseccion_id: int
    actor_principal_id: int
    actor_secundario_id: int | None = None
    es_actor_prioritario: bool  # bandera de la cascada (PRIOR-01/PRIOR-02)
    recurrencia_critica: int  # críticos PET < 1 s de la intersección en el periodo
    fecha_hora: datetime
    es_simulado: bool  # alimenta el mensaje "Datos simulados" (D-12)
    video_url: str | None = None
    # --- Explicación auditable (PRIOR-02, D-13): fuente + periodo + criterio
    # + limitaciones del piloto. Sin nivel de confianza calculado (D-12).
    fuente: str
    periodo: str  # "octubre 2026" (es-CO); cadena vacía si no hay periodo
    criterio: str  # mini-frase llana del porqué de la posición (D-14)
    limitaciones: str  # aviso del piloto simulado (cadena vacía si no aplica)
    # --- Chip de decisión embebido (D-16, sketch 005 — 03-03): estado de la
    # decisión VIGENTE (max version) del evento, resuelto en el backend con
    # una sola consulta por página (sin N+1, Pitfall 4). La celda Intersección
    # del tablero lo pinta; sin columnas nuevas. Null = sin decisión (○).
    estado_decision: str | None = None  # "decidida" | "anulada" | None (D-08)
    decision_version: int | None = None  # versión de la vigente (v1, v2…)
    decision_resumen: str | None = None  # texto_final o título de la recomendación

    # IN-03: estilo Pydantic v2 (class Config es deprecado desde la 2.0).
    model_config = ConfigDict(from_attributes=True)


class PaginaPrioridadesDTO(BaseModel):
    """Mismo contrato total/offset/limit de PaginaEventosDTO."""

    total: int
    offset: int
    limit: int
    prioridades: list[PrioridadDTO]


class PeriodoDTO(BaseModel):
    """Mes con eventos para el selector (D-09); etiqueta es-CO para la UI."""

    anio: int
    mes: int
    etiqueta: str


class InterseccionCriticaDTO(BaseModel):
    """Intersección con más críticos del conjunto filtrado (nombre resuelto)."""

    id: int
    nombre: str
    criticos: int


class FranjaCriticaDTO(BaseModel):
    """Franja con más críticos: el backend sirve franja Y rango horario para
    que el frontend arme el chip sin formateo libre (D-11)."""

    franja: str
    rango: str


class IndicadoresDTO(BaseModel):
    """Resumen de indicadores del mes (D-16) bajo los MISMOS filtros de la
    lista (Pitfall 8). Medidas nullable: sin datos ≠ cero (D-12)."""

    eventos_criticos: int | None = None
    pet_minimo: float | None = None
    interseccion_mas_critica: InterseccionCriticaDTO | None = None
    eventos_con_motociclista: int | None = None
    franja_critica: FranjaCriticaDTO | None = None
