"""API de parámetros de bandas: umbrales editables sin tocar código (D-16/D-17).

Patrón de routers/admin_ingesta.py (tag "administración"). La validación
0 < crítico < alto vive en ParametrosBandasDTO — el PUT inválido responde 422
automática con el mensaje operable.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import require_rol, usuario_actual
from app.db import get_session
from app.schemas.parametros import ParametrosBandasDTO
from app.services.parametros import guardar_parametros, leer_parametros

router = APIRouter(prefix="/parametros", tags=["administración"])


@router.get("/bandas", response_model=ParametrosBandasDTO)
def obtener_bandas(
    session: Session = Depends(get_session),
    usuario: object = Depends(usuario_actual),
) -> ParametrosBandasDTO:
    """Umbrales vigentes de bandas de severidad (la fila única de la BD)."""
    critico_max, alto_max = leer_parametros(session)
    return ParametrosBandasDTO(critico_max=critico_max, alto_max=alto_max)


@router.put("/bandas", response_model=ParametrosBandasDTO)
def actualizar_bandas(
    cuerpo: ParametrosBandasDTO,
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("administracion")),
) -> ParametrosBandasDTO:
    """Actualiza los umbrales (0 < crítico < alto — validación server-side).

    D-18: cambiar los umbrales NO reescribe la banda congelada ni el PET de
    ningún evento — solo aplica a eventos que lleguen después y al recálculo
    del comparativo."""
    fila = guardar_parametros(session, cuerpo)
    return ParametrosBandasDTO(critico_max=fila.critico_max, alto_max=fila.alto_max)
