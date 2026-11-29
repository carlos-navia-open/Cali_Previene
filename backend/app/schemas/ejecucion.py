"""DTOs de ejecución, cierre y seguimiento (Pydantic v2) — D-01..D-11.

- C-2: toda fila consultable trae los datos resueltos por el backend — el
  cliente NUNCA deriva estados, etiquetas ni fechas.
- D-09: "vencida" JAMÁS se almacena; `es_vencida`/`dias_vencido` llegan
  COMPUTADOS por el backend en SeguimientoFilaDTO.
- La validación de presencia de nota/fecha real/fotos se hace en el servicio
  con los copies operables del UI-SPEC (los campos llegan opcionales del
  formulario multipart para poder responder 422 con el copy correcto).
"""
from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class EjecucionNuevaDTO(BaseModel):
    """Cuerpo del POST multipart de ejecución (D-01..D-04).

    Los archivos (fotos/documento) viajan como UploadFile aparte — no en este
    DTO. `responsable_id` es opcional (D-04): si falta, el servicio usa el
    responsable de la decisión; si llega, se valida contra el catálogo.
    """

    nota: str | None = Field(default=None, max_length=2000)
    fecha_real: date | None = None
    proxima_revision: date | None = None  # D-11: opcional, se sugiere +28 días
    responsable_id: int | None = None


class EvidenciaDTO(BaseModel):
    """Archivo de evidencia con su URL servida (patrón video_url, D-23)."""

    id: int
    ruta: str
    url_servida: str  # "/media/evidencias/{archivo}" — computada server-side
    tipo: str  # "foto" | "documento"
    nombre_original: str | None = None


class EjecucionDTO(BaseModel):
    """Respuesta del POST de ejecución (con nombre del responsable resuelto)."""

    id: int
    decision_id: int
    nota: str
    fecha_real: date
    proxima_revision: date | None = None
    responsable_id: int
    responsable_nombre: str
    evidencias: list[EvidenciaDTO] = []


class EjecucionDetalleDTO(EjecucionDTO):
    """Ejecución expuesta en el detalle del evento (bloque de evidencia del
    cierre del UI-SPEC) — mismos campos del POST, solo lectura."""

    model_config = ConfigDict(from_attributes=True)


class CierreDTO(BaseModel):
    """Cuerpo del POST de cierre (D-06/D-08).

    - `cerrada_por_id` es OBLIGATORIO: la identidad de quien valida es la
      auditoría mínima del cierre (D-06).
    - `observaciones` es OPCIONAL (D-08): quien cierra valida sin escribir.
    """

    cerrada_por_id: int
    observaciones: str | None = Field(default=None, max_length=1000)


class SeguimientoFilaDTO(BaseModel):
    """Fila de la lista de seguimiento — contrato C-2 + computados D-09/D-11.

    La fila es la decisión VIGENTE de cada evento (mayor versión). El backend
    sirve `estado_etiqueta`, `es_vencida` y `dias_vencido` ya calculados: el
    cliente NUNCA deriva estados ni etiquetas (D-09 — "vencida" jamás se
    almacena, es una vista computada).
    """

    decision_id: int
    evento_id: int
    version: int
    estado: str
    estado_etiqueta: str
    interseccion_id: int
    interseccion_nombre: str
    recomendacion_titulo: str | None = None
    pet_segundos: float
    # WR-04: opcionales — el join del responsable es isouter (igual que
    # recomendacion) para que una integridad futura imperfecta no elimine
    # filas del seguimiento silenciosamente; el cliente muestra "—".
    responsable_id: int | None = None
    responsable_nombre: str | None = None
    fecha_objetivo: date | None = None
    # D-11: próxima revisión de la ejecución registrada (si existe).
    proxima_revision: date | None = None
    fecha_real_ejecucion: date | None = None
    # D-09: computados server-side — true SOLO para decidida/en_curso con
    # fecha objetivo pasada y sin ejecución registrada; false para
    # seguimiento/cerrada/anulada (una ANULADA con fecha pasada NO es vencida).
    es_vencida: bool
    dias_vencido: int | None = None


class SeguimientoListaDTO(BaseModel):
    """Página de seguimiento con paginación y conteos de KPI (D-10).

    Los conteos son del conjunto completo de casos vigentes (no de la página):
    en_curso / seguimiento / vencidos / cerrados — el cliente nunca los deriva.
    """

    total: int
    offset: int
    limit: int
    conteos: dict[str, int]
    filas: list[SeguimientoFilaDTO]


class ComparativoResumenDTO(BaseModel):
    """Fila de la lista de intersecciones intervenidas (chips del front)."""

    interseccion_id: int
    interseccion_nombre: str
    fecha_real: date  # ancla: última fecha real de ejecución


class ComparativoDTO(BaseModel):
    """Comparativo antes/después de una intervención (D-12/D-13/D-14, D-18).

    - Las 4 fechas de las ventanas viajan SIEMPRE (sketch 009: declaradas al
      pie — jamás ventanas de distinto tamaño ni sin fechas).
    - Los conteos por banda y el PET mínimo se RECALCULAN con los umbrales
      VIGENTES para AMBAS ventanas (D-18 — misma vara); el PET guardado y la
      banda congelada de cada evento nunca se reescriben.
    - D-13: si la ventana después aún no cumple las 4 semanas,
      `ventana_completa=false` con `dias_restantes>0` y los datos PARCIALES
      viajan igual — nunca se ocultan.
    - Ajuste 3 (2026-11-26): los datos parciales SIGUEN viajando siempre (D-13
      se mantiene a nivel de API); lo que cambia es la PRESENTACIÓN — la
      interfaz muestra "Pendiente" mientras `ventana_completa` sea falsa. La
      cifra titular de críticos (antes/después y su % de disminución) se
      calcula AQUÍ: el cliente nunca deriva conteos. Sin críticos antes, el
      % de disminución no es computable y viaja `null` — no se inventa.
    """

    interseccion_id: int
    interseccion_nombre: str
    fecha_real: date
    ventana_antes_inicio: date
    ventana_antes_fin: date
    ventana_despues_inicio: date
    ventana_despues_fin: date
    conteos_antes: dict[str, int]  # {"critico": n, "alto": n, "moderado": n}
    conteos_despues: dict[str, int]
    pet_minimo_antes: float | None = None  # D-14: cifra titular
    pet_minimo_despues: float | None = None
    # Ajuste 3: críticos por lado y % de disminución (None sin críticos antes).
    criticos_antes: int = 0
    criticos_despues: int = 0
    disminucion_criticos_pct: float | None = None
    ventana_completa: bool
    dias_restantes: int | None = None
