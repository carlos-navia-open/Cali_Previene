"""DTOs del CRUD del catálogo de recomendaciones/causas (Fase 5, D-04/D-13).

Patrón de schemas/usuarios.py: Field con max_length espejando las columnas
String(n) del modelo (422 operable — T-5-23), mensajes de validación en
español. La edición de una recomendación NO reasigna su causa (se crea una
nueva): evita romper el patrón de sugerencias REC-01.
"""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class CausaNuevaDTO(BaseModel):
    """Cuerpo del POST /api/admin/catalogo/causas."""

    nombre: str = Field(min_length=1, max_length=80)


class CausaEditaDTO(BaseModel):
    """Cuerpo del PUT /api/admin/catalogo/causas/{id}."""

    nombre: str = Field(min_length=1, max_length=80)


class CausaListaDTO(BaseModel):
    """Causa con su id (respuesta de mutaciones de causas)."""

    id: int
    nombre: str

    model_config = ConfigDict(from_attributes=True)


class RecomendacionNuevaDTO(BaseModel):
    """Cuerpo del POST /api/admin/catalogo/recomendaciones — los 6 campos de
    REC-02 + causa probable + marca de apoyo externo (D-09)."""

    causa_probable_id: int
    titulo: str = Field(min_length=1, max_length=150)
    tipo_intervencion: str = Field(max_length=80)
    riesgo_que_ataca: str = Field(max_length=300)
    # Lenguaje no técnico (D-14 de Fase 2).
    descripcion: str = Field(min_length=1, max_length=1000)
    # Referencia informativa — NUNCA precargados en el formulario (D-10).
    responsable_tipico: str = Field(max_length=150)
    plazo_tipico: str = Field(max_length=80)
    prerrequisitos: str = Field(max_length=300)
    requiere_apoyo_externo: bool = False


class RecomendacionEditaDTO(BaseModel):
    """Cuerpo del PUT /api/admin/catalogo/recomendaciones/{id} — los mismos
    campos SIN la causa: la causa de una recomendación existente no se
    reasigna (se crea una nueva)."""

    titulo: str = Field(min_length=1, max_length=150)
    tipo_intervencion: str = Field(max_length=80)
    riesgo_que_ataca: str = Field(max_length=300)
    descripcion: str = Field(min_length=1, max_length=1000)
    responsable_tipico: str = Field(max_length=150)
    plazo_tipico: str = Field(max_length=80)
    prerrequisitos: str = Field(max_length=300)
    requiere_apoyo_externo: bool = False


class RecomendacionListaDTO(BaseModel):
    """Recomendación con el nombre de su causa resuelto server-side (C-2)."""

    id: int
    causa_probable_id: int
    causa_nombre: str
    titulo: str
    tipo_intervencion: str
    riesgo_que_ataca: str
    descripcion: str
    responsable_tipico: str
    plazo_tipico: str
    prerrequisitos: str
    requiere_apoyo_externo: bool

    model_config = ConfigDict(from_attributes=True)
