"""Consulta de la bitácora de descargas — solo administración (D-10, ROLE-01).

Paginada total/offset/limit (patrón de la API de eventos) y en orden
DESCENDENTE por fecha-hora: la auditoría más reciente primero. El DTO resuelve
el nombre del usuario server-side (C-2) — el cliente nunca hace joins.
"""
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth import require_rol
from app.db import get_session
from app.models import BitacoraDescarga, Usuario

router = APIRouter(
    prefix="/admin/bitacora",
    tags=["administración"],
    dependencies=[Depends(require_rol("administracion"))],
)


class BitacoraFilaDTO(BaseModel):
    """Fila de la bitácora — usuario resuelto server-side (C-2)."""

    id: int
    fecha_hora: datetime
    usuario: str
    accion: str
    detalle: str | None = None


class PaginaBitacoraDTO(BaseModel):
    """Página de bitácora con el contrato total/offset/limit de la API."""

    total: int
    offset: int
    limit: int
    filas: list[BitacoraFilaDTO]


@router.get("", response_model=PaginaBitacoraDTO)
def listar_bitacora(
    offset: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: Session = Depends(get_session),
) -> PaginaBitacoraDTO:
    """Bitácora de descargas de evidencia y exportaciones (D-10).

    Orden descendente por fecha_hora (la auditoría más reciente primero);
    paginación honesta con total del conjunto completo.
    """
    total = session.scalar(select(func.count(BitacoraDescarga.id))) or 0
    filas = session.execute(
        select(BitacoraDescarga, Usuario.usuario)
        .join(Usuario, BitacoraDescarga.usuario_id == Usuario.id)
        .order_by(BitacoraDescarga.fecha_hora.desc(), BitacoraDescarga.id.desc())
        .offset(offset)
        .limit(limit)
    ).all()
    return PaginaBitacoraDTO(
        total=total,
        offset=offset,
        limit=limit,
        filas=[
            BitacoraFilaDTO(
                id=bitacora.id,
                fecha_hora=bitacora.fecha_hora,
                usuario=usuario,
                accion=bitacora.accion,
                detalle=bitacora.detalle,
            )
            for bitacora, usuario in filas
        ],
    )
