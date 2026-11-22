"""API de consulta de catálogos (D-15): intersecciones y actores viales.

La Fase 2 (priorización) y el comparativo de Fase 4 reutilizan estos
endpoints — nunca SQL con f-strings (T-1-01).
"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import ActorVial, Interseccion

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
def listar_intersecciones(session: Session = Depends(get_session)) -> list[Interseccion]:
    return list(session.scalars(select(Interseccion).order_by(Interseccion.nombre)))


@router.get("/actores", response_model=list[ActorVialDTO])
def listar_actores(session: Session = Depends(get_session)) -> list[ActorVial]:
    return list(session.scalars(select(ActorVial).order_by(ActorVial.nombre)))
