"""Endpoint de ingesta para /admin (D-14, D-20)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_session
from app.schemas.api import EstadoIngestaDTO
from app.services.ingesta import FuenteYaCargada, ServicioIngesta

router = APIRouter(prefix="/admin/ingesta", tags=["administración"])


@router.post("", status_code=201, response_model=EstadoIngestaDTO)
def cargar_datos(session: Session = Depends(get_session)) -> EstadoIngestaDTO:
    """Carga los datos de la fuente configurada (D-14). 409 si ya están cargados."""
    servicio = ServicioIngesta(session)
    try:
        servicio.cargar()
    except FuenteYaCargada as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return EstadoIngestaDTO(**servicio.estado())


@router.delete("", response_model=EstadoIngestaDTO)
def purgar_datos(session: Session = Depends(get_session)) -> EstadoIngestaDTO:
    """Purga los datos simulados (D-11/D-14): borra solo filas es_simulado=TRUE."""
    servicio = ServicioIngesta(session)
    servicio.purgar()
    return EstadoIngestaDTO(**servicio.estado())


@router.post("/recargar", response_model=EstadoIngestaDTO)
def recargar_datos(session: Session = Depends(get_session)) -> EstadoIngestaDTO:
    """Purga + carga en una sola operación (D-11/D-14)."""
    servicio = ServicioIngesta(session)
    servicio.recargar()
    return EstadoIngestaDTO(**servicio.estado())


@router.get("/estado", response_model=EstadoIngestaDTO)
def estado_ingesta(session: Session = Depends(get_session)) -> EstadoIngestaDTO:
    """Resumen de estado D-20: total, periodo, fuente y última ingesta."""
    servicio = ServicioIngesta(session)
    return EstadoIngestaDTO(**servicio.estado())
