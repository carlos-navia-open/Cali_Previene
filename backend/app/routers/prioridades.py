"""API de consulta de prioridades (Fase 2): /api/prioridades, /api/periodos.

Router NUEVO — `/api/eventos` conserva intacto su contrato cronológico
(orden por fecha, DTO y paginación; guardia de contrato en test_api.py).
Pydantic valida los query params; SQLAlchemy parametriza (T-1-01/T-1-05).
"""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.auth import usuario_actual
from app.db import get_session
from app.schemas.api import IndicadoresDTO, PaginaPrioridadesDTO, PeriodoDTO
from app.services.priorizacion import ServicioPriorizacion

router = APIRouter(tags=["prioridades"])

Franja = Literal["manana", "tarde", "noche"]


@router.get("/prioridades", response_model=PaginaPrioridadesDTO)
def listar_prioridades(
    anio: int | None = Query(None, ge=2000, le=2100),
    mes: int | None = Query(None, ge=1, le=12),
    interseccion_id: int | None = None,
    actor_id: int | None = None,
    franja: Franja | None = None,
    solo_sin_decision: bool = False,
    offset: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: Session = Depends(get_session),
    usuario: object = Depends(usuario_actual),
) -> PaginaPrioridadesDTO:
    """Prioridades del periodo (D-09): el tablero siempre envía mes.

    `anio` y `mes` van juntos: uno sin el otro es un parámetro inválido (422).
    Los filtros definen qué se ve; el orden interno SIEMPRE es la cascada (D-02).
    `solo_sin_decision` (D-17): solo casos sin decisión vigente — filtro rápido
    de pendientes, aplicado a filas Y conteo (paginación honesta).
    """
    if (anio is None) != (mes is None):
        raise HTTPException(
            status_code=422,
            detail="Debe indicar año y mes juntos, o ninguno de los dos.",
        )
    return ServicioPriorizacion(session).prioridades(
        anio=anio,
        mes=mes,
        interseccion_id=interseccion_id,
        actor_id=actor_id,
        franja=franja,
        solo_sin_decision=solo_sin_decision,
        offset=offset,
        limit=limit,
    )


@router.get("/periodos", response_model=list[PeriodoDTO])
def listar_periodos(
    session: Session = Depends(get_session),
    usuario: object = Depends(usuario_actual),
) -> list[PeriodoDTO]:
    """Meses con eventos en orden descendente (D-09): el más reciente primero."""
    return ServicioPriorizacion(session).periodos()


@router.get("/indicadores", response_model=IndicadoresDTO)
def obtener_indicadores(
    anio: int | None = Query(None, ge=2000, le=2100),
    mes: int | None = Query(None, ge=1, le=12),
    interseccion_id: int | None = None,
    actor_id: int | None = None,
    franja: Franja | None = None,
    session: Session = Depends(get_session),
    usuario: object = Depends(usuario_actual),
) -> IndicadoresDTO:
    """Indicadores del mes (D-16) con los MISMOS filtros de la lista (D-11).

    `anio`/`mes` siguen la misma regla que /api/prioridades: juntos o ninguno.
    """
    if (anio is None) != (mes is None):
        raise HTTPException(
            status_code=422,
            detail="Debe indicar año y mes juntos, o ninguno de los dos.",
        )
    return ServicioPriorizacion(session).indicadores(
        anio=anio, mes=mes, interseccion_id=interseccion_id, actor_id=actor_id, franja=franja
    )
