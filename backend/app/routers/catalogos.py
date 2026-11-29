"""API de consulta de catálogos (D-15): intersecciones, actores viales,
personas y causas probables.

La Fase 2 (priorización), el detalle del evento (03-04) y la memoria de
decisión (03-05) reutilizan estos endpoints — nunca SQL con f-strings
(T-1-01).
"""
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import usuario_actual
from app.db import get_session
from app.models import ActorVial, CausaProbable, Interseccion, Persona
from app.schemas.decisiones import CausaDTO, PersonaDTO

router = APIRouter(tags=["catálogos"])


class InterseccionDTO(BaseModel):
    id: int
    nombre: str

    # IN-03: estilo Pydantic v2 (class Config es deprecado desde la 2.0).
    model_config = ConfigDict(from_attributes=True)


class ActorVialDTO(BaseModel):
    id: int
    nombre: str
    peso_relativo: float

    # IN-03: estilo Pydantic v2 (class Config es deprecado desde la 2.0).
    model_config = ConfigDict(from_attributes=True)


@router.get("/intersecciones", response_model=list[InterseccionDTO])
def listar_intersecciones(
    session: Session = Depends(get_session),
    usuario: object = Depends(usuario_actual),
) -> list[Interseccion]:
    return list(session.scalars(select(Interseccion).order_by(Interseccion.nombre)))


@router.get("/actores", response_model=list[ActorVialDTO])
def listar_actores(
    session: Session = Depends(get_session),
    usuario: object = Depends(usuario_actual),
) -> list[ActorVial]:
    return list(session.scalars(select(ActorVial).order_by(ActorVial.nombre)))


@router.get("/personas", response_model=list[PersonaDTO])
def listar_personas(
    rol: Literal["decision", "ejecucion"] | None = None,
    session: Session = Depends(get_session),
    usuario: object = Depends(usuario_actual),
) -> list[PersonaDTO]:
    """Decisores y ejecutores del catálogo (D-09) — sin login en Fase 3
    (ADR-0002); filtro opcional por rol, orden alfabético."""
    consulta = select(Persona)
    if rol is not None:
        consulta = consulta.where(Persona.rol == rol)
    return list(
        session.scalars(consulta.order_by(Persona.nombre))
    )


@router.get("/causas", response_model=list[CausaDTO])
def listar_causas(
    session: Session = Depends(get_session),
    usuario: object = Depends(usuario_actual),
) -> list[CausaDTO]:
    """Catálogo completo de causas probables (D-11) — alimenta los chips de
    causa de la pantalla del evento (03-04)."""
    return list(session.scalars(select(CausaProbable).order_by(CausaProbable.nombre)))
