"""CRUD del catálogo de recomendaciones/causas por el rol administración
(Fase 5, D-04/D-13 de Fase 3, ROLE-01).

- dependencies=[require_rol("administracion")] a NIVEL DE ROUTER: los otros 3
  roles reciben 403 en toda la familia (T-5-21) — patrón de admin_usuarios.py.
- Guard de referencias (T-5-22, prohibición D-04): NUNCA se borra una
  recomendación referenciada por una decisión ni una causa con
  recomendaciones — CatalogoEnUso → 409 con mensaje operable en español; la
  trazabilidad de las decisiones queda intacta.
- Los GET públicos de catalogos.py NO cambian: la lectura del catálogo sigue
  abierta a los 4 roles y las sugerencias (REC-01) leen el catálogo vivo.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.auth import require_rol
from app.db import get_session
from app.models import CausaProbable, Decision, RecomendacionCatalogo
from app.schemas.catalogos import (
    CausaEditaDTO,
    CausaListaDTO,
    CausaNuevaDTO,
    RecomendacionEditaDTO,
    RecomendacionListaDTO,
    RecomendacionNuevaDTO,
)

router = APIRouter(
    prefix="/admin/catalogo",
    tags=["administración"],
    dependencies=[Depends(require_rol("administracion"))],
)


def _dto_recomendacion(
    session: Session, fila: RecomendacionCatalogo
) -> RecomendacionListaDTO:
    causa = session.get(CausaProbable, fila.causa_probable_id)
    return RecomendacionListaDTO(
        id=fila.id,
        causa_probable_id=fila.causa_probable_id,
        causa_nombre=causa.nombre if causa else "",
        titulo=fila.titulo,
        tipo_intervencion=fila.tipo_intervencion,
        riesgo_que_ataca=fila.riesgo_que_ataca,
        descripcion=fila.descripcion,
        responsable_tipico=fila.responsable_tipico,
        plazo_tipico=fila.plazo_tipico,
        prerrequisitos=fila.prerrequisitos,
        requiere_apoyo_externo=fila.requiere_apoyo_externo,
    )


# ---------------------------------------------------------------- causas
@router.post("/causas", response_model=CausaListaDTO, status_code=201)
def crear_causa(
    cuerpo: CausaNuevaDTO,
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("administracion")),
) -> CausaProbable:
    duplicada = session.scalar(
        select(CausaProbable).where(CausaProbable.nombre == cuerpo.nombre)
    )
    if duplicada is not None:
        raise HTTPException(
            status_code=409,
            detail="Ya existe una causa probable con ese nombre.",
        )
    causa = CausaProbable(nombre=cuerpo.nombre)
    session.add(causa)
    session.commit()
    session.refresh(causa)
    return causa


@router.put("/causas/{causa_id}", response_model=CausaListaDTO)
def editar_causa(
    causa_id: int,
    cuerpo: CausaEditaDTO,
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("administracion")),
) -> CausaProbable:
    causa = session.get(CausaProbable, causa_id)
    if causa is None:
        raise HTTPException(status_code=404, detail="Causa no encontrada.")
    duplicada = session.scalar(
        select(CausaProbable).where(
            CausaProbable.nombre == cuerpo.nombre,
            CausaProbable.id != causa_id,
        )
    )
    if duplicada is not None:
        raise HTTPException(
            status_code=409,
            detail="Ya existe una causa probable con ese nombre.",
        )
    causa.nombre = cuerpo.nombre
    session.commit()
    session.refresh(causa)
    return causa


@router.delete("/causas/{causa_id}", status_code=204)
def eliminar_causa(
    causa_id: int,
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("administracion")),
) -> None:
    causa = session.get(CausaProbable, causa_id)
    if causa is None:
        raise HTTPException(status_code=404, detail="Causa no encontrada.")
    tiene_recomendaciones = session.scalar(
        exists().where(RecomendacionCatalogo.causa_probable_id == causa_id).select()
    )
    if tiene_recomendaciones:
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar la causa: tiene recomendaciones asociadas.",
        )
    session.delete(causa)
    session.commit()


# ---------------------------------------------------------------- recomendaciones
@router.get("/recomendaciones", response_model=list[RecomendacionListaDTO])
def listar_recomendaciones(
    causa_probable_id: int | None = None,
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("administracion")),
) -> list[RecomendacionListaDTO]:
    """Listado plano del catálogo para la tabla densa de /admin (sketch 012),
    filtrable por causa. El catálogo vivo sigue sirviéndose por los GET
    públicos sin cambios."""
    consulta = select(RecomendacionCatalogo).order_by(
        RecomendacionCatalogo.causa_probable_id, RecomendacionCatalogo.titulo
    )
    if causa_probable_id is not None:
        consulta = consulta.where(
            RecomendacionCatalogo.causa_probable_id == causa_probable_id
        )
    filas = session.scalars(consulta).all()
    return [_dto_recomendacion(session, fila) for fila in filas]


@router.post(
    "/recomendaciones", response_model=RecomendacionListaDTO, status_code=201
)
def crear_recomendacion(
    cuerpo: RecomendacionNuevaDTO,
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("administracion")),
) -> RecomendacionListaDTO:
    causa = session.get(CausaProbable, cuerpo.causa_probable_id)
    if causa is None:
        raise HTTPException(status_code=404, detail="Causa no encontrada.")
    fila = RecomendacionCatalogo(
        causa_probable_id=cuerpo.causa_probable_id,
        titulo=cuerpo.titulo,
        tipo_intervencion=cuerpo.tipo_intervencion,
        riesgo_que_ataca=cuerpo.riesgo_que_ataca,
        descripcion=cuerpo.descripcion,
        responsable_tipico=cuerpo.responsable_tipico,
        plazo_tipico=cuerpo.plazo_tipico,
        prerrequisitos=cuerpo.prerrequisitos,
        requiere_apoyo_externo=cuerpo.requiere_apoyo_externo,
    )
    session.add(fila)
    session.commit()
    session.refresh(fila)
    return _dto_recomendacion(session, fila)


@router.put(
    "/recomendaciones/{recomendacion_id}", response_model=RecomendacionListaDTO
)
def editar_recomendacion(
    recomendacion_id: int,
    cuerpo: RecomendacionEditaDTO,
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("administracion")),
) -> RecomendacionListaDTO:
    fila = session.get(RecomendacionCatalogo, recomendacion_id)
    if fila is None:
        raise HTTPException(status_code=404, detail="Recomendación no encontrada.")
    fila.titulo = cuerpo.titulo
    fila.tipo_intervencion = cuerpo.tipo_intervencion
    fila.riesgo_que_ataca = cuerpo.riesgo_que_ataca
    fila.descripcion = cuerpo.descripcion
    fila.responsable_tipico = cuerpo.responsable_tipico
    fila.plazo_tipico = cuerpo.plazo_tipico
    fila.prerrequisitos = cuerpo.prerrequisitos
    fila.requiere_apoyo_externo = cuerpo.requiere_apoyo_externo
    session.commit()
    session.refresh(fila)
    return _dto_recomendacion(session, fila)


@router.delete("/recomendaciones/{recomendacion_id}", status_code=204)
def eliminar_recomendacion(
    recomendacion_id: int,
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("administracion")),
) -> None:
    fila = session.get(RecomendacionCatalogo, recomendacion_id)
    if fila is None:
        raise HTTPException(status_code=404, detail="Recomendación no encontrada.")
    referenciada = session.scalar(
        exists().where(Decision.recomendacion_id == recomendacion_id).select()
    )
    if referenciada:
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar la recomendación: hay decisiones que la usan.",
        )
    session.delete(fila)
    session.commit()
