"""API de detalle del evento (VIDEO-03, D-02/D-04/D-11) — patrón delgado de
eventos.py: delega en el servicio y traduce errores a HTTPException.

El filtrado de recomendaciones por causa ocurre EN EL BACKEND (decisión de
stack): el front solo presenta y re-consulta con ?causa_id al cambiar de
causa. NO toca el contrato cronológico de GET /api/eventos (guardia en
test_api.py).
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import usuario_actual
from app.db import get_session
from app.schemas.decisiones import DetalleEventoDTO
from app.services.priorizacion import EventoNoEncontrado, ServicioPriorizacion

router = APIRouter(tags=["eventos"])


@router.get("/eventos/{evento_id}", response_model=DetalleEventoDTO)
def obtener_detalle(
    evento_id: int,
    causa_id: int | None = None,
    session: Session = Depends(get_session),
    usuario: object = Depends(usuario_actual),
) -> DetalleEventoDTO:
    """Detalle completo del evento: catálogos resueltos, explicación repetible,
    causa sugerida, recomendaciones de la causa pedida y historial de decisiones."""
    servicio = ServicioPriorizacion(session)
    try:
        return servicio.detalle_evento(evento_id, causa_id)
    except EventoNoEncontrado as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
