"""API de comparativos: antes/después por intersección intervenida (COMP-01/02).

Patrón delgado de routers/decisiones.py: delega en el servicio y traduce
errores de dominio a HTTP con detail en español operable.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import usuario_actual
from app.db import get_session
from app.schemas.ejecucion import ComparativoDTO, ComparativoResumenDTO
from app.services.comparativos import ComparativoNoDisponible, ServicioComparativos

router = APIRouter(tags=["comparativos"])


@router.get("/comparativos", response_model=list[ComparativoResumenDTO])
def listar_comparativos(
    session: Session = Depends(get_session),
    usuario: object = Depends(usuario_actual),
) -> list[ComparativoResumenDTO]:
    """Intersecciones con intervenciones ejecutadas y su ancla (D-12)."""
    return ServicioComparativos(session).intervenciones()


@router.get("/comparativos/{interseccion_id}", response_model=ComparativoDTO)
def obtener_comparativo(
    interseccion_id: int,
    session: Session = Depends(get_session),
    usuario: object = Depends(usuario_actual),
) -> ComparativoDTO:
    """Comparativo antes/después de la intersección (ventanas 4+4 semanas,
    recálculo con umbrales vigentes y PET mínimo como cifra titular)."""
    try:
        return ServicioComparativos(session).comparativo(interseccion_id)
    except ComparativoNoDisponible as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
