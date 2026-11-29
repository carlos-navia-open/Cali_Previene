"""API de consulta de eventos nearness paginada (DATA-02).

Filtros: interseccion_id, actor_id (principal o secundario),
solo_actor_principal, rango fecha_desde/fecha_hasta; paginación
offset/limit con total (patrón del tutorial oficial de FastAPI).
Pydantic valida los query params; SQLAlchemy parametriza (T-1-05).
"""
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth import usuario_actual
from app.db import get_session
from app.models import EventoNearness

router = APIRouter(tags=["eventos"])


class EventoAPIDTO(BaseModel):
    id: int
    interseccion_id: int
    fecha_hora: datetime
    pet_segundos: float
    actor_principal_id: int
    actor_secundario_id: int | None = None
    es_simulado: bool
    video_url: str | None = None

    # IN-03: estilo Pydantic v2 (class Config es deprecado desde la 2.0).
    model_config = ConfigDict(from_attributes=True)


class PaginaEventosDTO(BaseModel):
    total: int
    offset: int
    limit: int
    eventos: list[EventoAPIDTO]


@router.get("/eventos", response_model=PaginaEventosDTO)
def listar_eventos(
    interseccion_id: int | None = None,
    actor_id: int | None = None,
    solo_actor_principal: bool = False,
    fecha_desde: datetime | None = None,
    fecha_hasta: datetime | None = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: Session = Depends(get_session),
    usuario: object = Depends(usuario_actual),
) -> PaginaEventosDTO:
    consulta = select(EventoNearness)
    if interseccion_id is not None:
        consulta = consulta.where(EventoNearness.interseccion_id == interseccion_id)
    if actor_id is not None:
        if solo_actor_principal:
            # D-17: la priorización solo mira el actor principal.
            consulta = consulta.where(EventoNearness.actor_principal_id == actor_id)
        else:
            consulta = consulta.where(
                (EventoNearness.actor_principal_id == actor_id)
                | (EventoNearness.actor_secundario_id == actor_id)
            )
    if fecha_desde is not None:
        consulta = consulta.where(EventoNearness.fecha_hora >= fecha_desde)
    if fecha_hasta is not None:
        # IN-08: un límite sin hora ("2026-10-31", que Pydantic interpreta como
        # medianoche) es INCLUSIVO hasta el fin de ese día — el tablero de
        # Fase 2 que filtre "hasta el 31 de octubre" espera los eventos de ese
        # día completo. Con hora explícita distinta de medianoche se respeta
        # tal cual (<=).
        if fecha_hasta.time() == datetime.min.time():
            medianoche_siguiente = fecha_hasta + timedelta(days=1)
            consulta = consulta.where(EventoNearness.fecha_hora < medianoche_siguiente)
        else:
            consulta = consulta.where(EventoNearness.fecha_hora <= fecha_hasta)

    total = int(session.scalar(select(func.count()).select_from(consulta.subquery())) or 0)
    eventos = session.scalars(
        consulta.order_by(EventoNearness.fecha_hora, EventoNearness.id).offset(offset).limit(limit)
    ).all()
    return PaginaEventosDTO(
        total=total,
        offset=offset,
        limit=limit,
        eventos=list(eventos),
    )
