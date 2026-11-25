"""DTOs de decisión y catálogos (Pydantic v2) — REC-01..04, D-06..D-09.

C-1: validador condicionado — para 'anulada' el payload NO lleva contenido
(lo hereda el servicio de la vigente); para los demás estados aplica la
regla exclusiva: recomendacion_id O texto_final es obligatorio.
C-2: la lista de decisiones trae los datos resueltos por el backend — el
cliente NUNCA resuelve nombres de intersección/persona ni fechas del evento.
"""
from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

# D-08: enum completo desde Fase 3 (valores INLINE — un Literal no acepta una
# tupla variable). El valor "vencida" NUNCA se almacena: se deriva en Fase 4.
EstadoDecision = Literal["decidida", "en_curso", "seguimiento", "cerrada", "anulada"]


def etiqueta_estado(estado: str) -> str:
    """Etiqueta es-CO servida por el backend (fuente única: models.decision)."""
    from app.models.decision import ETIQUETAS_ESTADO  # import perezoso: sin ciclo

    return ETIQUETAS_ESTADO.get(estado, estado)


class DecisionNuevaDTO(BaseModel):
    """Cuerpo del POST de decisiones (D-06).

    Enmienda D-05/A1 del UI-SPEC ("● En curso al registrar"): las decisiones
    NUEVAS nacen "en_curso" (el trabajo quedó encargado); crear con estados
    que solo mueve el flujo de ejecución (decidida/seguimiento/cerrada)
    responde 422 operable — "decidida" queda para filas históricas.
    """

    estado: EstadoDecision = "en_curso"
    recomendacion_id: int | None = None
    # WR-02: causa marcada en la pantalla del evento (opcional). Si no viaja,
    # el servicio valida la coherencia contra la causa sugerida del evento.
    causa_id: int | None = None
    texto_final: str | None = Field(default=None, min_length=1, max_length=1000)
    # Opcionales en el DTO: para "anulada" los hereda el servicio (C-1);
    # para los demás estados el servicio exige presencia y existencia (422).
    responsable_id: int | None = None
    registrado_por_id: int | None = None
    apoyo_externo: str | None = Field(default=None, max_length=300)
    fecha_objetivo: date | None = None

    @model_validator(mode="after")
    def _validar_contenido_segun_estado(self) -> "DecisionNuevaDTO":
        if self.estado == "anulada":
            # C-1: el payload de anulación no lleva contenido — lo hereda el
            # servicio de la decisión vigente.
            if self.recomendacion_id is not None or self.texto_final is not None:
                raise ValueError(
                    "La anulación no lleva recomendación ni texto: hereda el "
                    "contenido de la decisión vigente."
                )
        else:
            # Enmienda D-05: los estados que mueve el flujo de ejecución NO
            # se registran por API — el registro nace "En curso".
            if self.estado in ("decidida", "seguimiento", "cerrada"):
                raise ValueError(
                    "Las decisiones se registran 'En curso' (o 'anulada' para "
                    "anular la vigente): los demás estados los mueve el flujo "
                    "de ejecución, no el registro."
                )
            # Regla exclusiva: recomendacion_id O texto_final es obligatorio
            # (D-06: "ítem del catálogo y/o texto final").
            if self.recomendacion_id is None and self.texto_final is None:
                raise ValueError(
                    "Indica una recomendación del catálogo o un texto final para la decisión."
                )
        return self


class DecisionDTO(BaseModel):
    """Respuesta del POST de decisiones (con etiqueta es-CO servida)."""

    id: int
    evento_id: int
    version: int
    estado: str
    estado_etiqueta: str
    recomendacion_id: int | None = None
    # IN-04: título de la recomendación resuelto por el backend (C-2) — el
    # historial del evento muestra el título real, no un placeholder genérico.
    recomendacion_titulo: str | None = None
    texto_final: str | None = None
    responsable_id: int
    registrado_por_id: int
    # Hallazgo UAT fase 03 (test 11, minor): a cargo de quién está el caso —
    # nombre del responsable resuelto por el backend (C-2). Opcional: el
    # servicio del POST lo resuelve cuando existe la persona.
    responsable_nombre: str | None = None
    apoyo_externo: str | None = None
    fecha_objetivo: date | None = None
    fecha_registro: datetime
    # D-06/D-08 (Fase 4): auditoría del cierre — presentes cuando el estado
    # es "cerrada" (el POST de cierre las devuelve; el resto de respuestas
    # las deja en None).
    cerrada_por_id: int | None = None
    cerrada_por_nombre: str | None = None
    fecha_cierre: datetime | None = None
    observaciones_cierre: str | None = None

    model_config = ConfigDict(from_attributes=True)


class DecisionFilaDTO(BaseModel):
    """Fila de la memoria de decisión — espejo exacto de la interfaz Decision
    de 03-05 (C-2): datos del evento y de personas resueltos con JOIN."""

    id: int
    evento_id: int
    version: int
    estado: str
    estado_etiqueta: str
    interseccion_id: int
    interseccion_nombre: str
    evento_fecha_hora: datetime
    recomendacion_id: int | None = None
    recomendacion_titulo: str | None = None
    texto_final: str | None = None
    apoyo_externo: str | None = None
    fecha_objetivo: date | None = None
    fecha_registro: datetime
    responsable_id: int
    responsable_nombre: str
    registrado_por_id: int
    registrado_por_nombre: str


class DecisionListaDTO(BaseModel):
    """Página de la memoria de decisión (filtros + paginación, C-2)."""

    total: int
    offset: int
    limit: int
    decisiones: list[DecisionFilaDTO]


class DetalleEventoDTO(BaseModel):
    """Detalle completo de la pantalla del evento (D-02/D-04, VIDEO-03).

    - interseccion_nombre y nombres de actores RESUELTOS en el backend con
      JOIN a catálogos — patrón C-2 de DecisionListaDTO; franja calculada en
      el servicio llamando a `franja_de_hora` (mismas fronteras de FRANJAS,
      jamás re-derivadas en el cliente): satisfacen el encabezado bloqueado
      del UI-SPEC de /evento/:id (líneas 269/272 — metadatos 'fecha · hora ·
      franja · actores' y pill 'según patrón: {actor principal} · {franja} ·
      {intersección}').
    - video_url viaja por referencia, sin acoplar la fuente (VIDEO-03, D-23).
    """

    # Evento con catálogos resueltos (C-2).
    id: int
    interseccion_id: int
    interseccion_nombre: str
    fecha_hora: datetime
    franja: str  # "manana" | "tarde" | "noche" — vía franja_de_hora (backend)
    pet_segundos: float
    actor_principal_id: int
    actor_principal_nombre: str
    actor_secundario_id: int | None = None
    actor_secundario_nombre: str | None = None
    es_simulado: bool
    video_url: str | None = None
    fuente: str

    # Explicación repetible (D-04) — reutiliza banda_de/criterio/limitaciones.
    banda: str
    criterio: str
    recurrencia_critica: int
    periodo: str
    limitaciones: str

    # Causa sugerida + recomendaciones de la causa pedida (D-11, REC-01/02).
    causa_sugerida: CausaDTO | None = None
    recomendaciones: list[RecomendacionDTO] = []

    # Historial de decisiones del evento ordenado por versión (D-07, REC-04).
    decisiones: list[DecisionDTO] = []

    # D-05 (Fase 4): ejecución vigente del caso (la de la decisión vigente)
    # con sus evidencias y URLs servidas /media/evidencias/... — bloque de
    # evidencia del cierre del UI-SPEC. None si el caso no tiene ejecución.
    ejecucion: "EjecucionDetalleDTO | None" = None


class PersonaDTO(BaseModel):
    id: int
    nombre: str
    rol: str

    model_config = ConfigDict(from_attributes=True)


class CausaDTO(BaseModel):
    id: int
    nombre: str

    model_config = ConfigDict(from_attributes=True)


class RecomendacionDTO(BaseModel):
    """Ítem del catálogo: los 6 campos de REC-02 + causa probable (D-14)."""

    id: int
    causa_probable_id: int
    titulo: str
    tipo_intervencion: str
    riesgo_que_ataca: str
    descripcion: str
    responsable_tipico: str
    plazo_tipico: str
    prerrequisitos: str
    requiere_apoyo_externo: bool

    model_config = ConfigDict(from_attributes=True)
