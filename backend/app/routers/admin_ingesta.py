"""Endpoint de ingesta para /admin (D-14, D-20) — solo administración (D-04)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import require_rol
from app.db import get_session
from app.providers.base import FuenteNoDisponible
from app.schemas.api import EstadoIngestaDTO
from app.services.ingesta import DecisionesBloqueanPurga, FuenteYaCargada, ServicioIngesta

router = APIRouter(
    prefix="/admin/ingesta",
    tags=["administración"],
    dependencies=[Depends(require_rol("administracion"))],
)


def _servicio(session: Session) -> ServicioIngesta:
    """Construye el servicio; fuente no disponible → 503 con detalle en español (WR-06)."""
    try:
        return ServicioIngesta(session)
    except FuenteNoDisponible as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


@router.post("", status_code=201, response_model=EstadoIngestaDTO)
def cargar_datos(session: Session = Depends(get_session)) -> EstadoIngestaDTO:
    """Carga los datos de la fuente configurada (D-14). 409 si ya están cargados."""
    servicio = _servicio(session)
    try:
        servicio.cargar()
    except FuenteYaCargada as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return EstadoIngestaDTO(**servicio.estado())


@router.delete("", response_model=EstadoIngestaDTO)
def purgar_datos(session: Session = Depends(get_session)) -> EstadoIngestaDTO:
    """Purga los datos simulados (D-11/D-14): eventos es_simulado=TRUE y filas
    de la fuente simulada en registro y agregados — lo real no se toca (WR-02).
    Con decisiones registradas sobre eventos simulados → 409 (Pitfall 2)."""
    servicio = _servicio(session)
    try:
        servicio.purgar()
    except DecisionesBloqueanPurga as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return EstadoIngestaDTO(**servicio.estado())


@router.post("/recargar", response_model=EstadoIngestaDTO)
def recargar_datos(session: Session = Depends(get_session)) -> EstadoIngestaDTO:
    """Purga + carga en una sola operación (D-11/D-14).
    Con decisiones registradas sobre eventos simulados → 409 (Pitfall 2)."""
    servicio = _servicio(session)
    try:
        servicio.recargar()
    except DecisionesBloqueanPurga as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return EstadoIngestaDTO(**servicio.estado())


@router.get("/estado", response_model=EstadoIngestaDTO)
def estado_ingesta(session: Session = Depends(get_session)) -> EstadoIngestaDTO:
    """Resumen de estado D-20: total, periodo, fuente y última ingesta."""
    servicio = _servicio(session)
    return EstadoIngestaDTO(**servicio.estado())
