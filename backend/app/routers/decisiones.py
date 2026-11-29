"""API de decisiones: registro con historial y memoria consultable (REC-04).

SOLO creación y lectura — el historial es inmutable (D-07): no existen rutas
que modifiquen o borren decisiones. Los errores de dominio se traducen a
HTTP con detail en español operable (patrón delgado de admin_ingesta.py).
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, aliased

from app.auth import require_rol, usuario_actual
from app.db import get_session
from app.models import (
    Decision,
    EventoNearness,
    Interseccion,
    Persona,
    RecomendacionCatalogo,
)
from app.schemas.decisiones import (
    DecisionDTO,
    DecisionFilaDTO,
    DecisionListaDTO,
    DecisionNuevaDTO,
    EstadoDecision,
    etiqueta_estado,
)
from app.services.decisiones import (
    AnulacionInvalida,
    DecisionDuplicada,
    EventoNoEncontrado,
    PersonaNoEncontrada,
    RecomendacionNoEncontrada,
    ServicioDecisiones,
)

router = APIRouter(tags=["decisiones"])


@router.post(
    "/eventos/{evento_id}/decisiones",
    status_code=201,
    response_model=DecisionDTO,
)
def registrar_decision(
    evento_id: int,
    cuerpo: DecisionNuevaDTO,
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("decision", "administracion")),
) -> DecisionDTO:
    """Registra una decisión (o la anulación de la vigente) como versión nueva (D-06/D-07)."""
    servicio = ServicioDecisiones(session)
    try:
        decision = servicio.registrar_decision(evento_id, cuerpo)
    except EventoNoEncontrado as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except (AnulacionInvalida, DecisionDuplicada) as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except (PersonaNoEncontrada, RecomendacionNoEncontrada) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    # IN-04: el título de la recomendación se resuelve aquí (C-2) — la
    # respuesta del POST trae el contrato completo sin placeholders.
    titulo_recomendacion = None
    if decision.recomendacion_id is not None:
        recomendacion = session.get(RecomendacionCatalogo, decision.recomendacion_id)
        titulo_recomendacion = recomendacion.titulo if recomendacion else None
    # Hallazgo UAT fase 03 (test 11, minor): a cargo de quién queda el caso —
    # nombre resuelto en el backend (C-2), nunca por el cliente.
    responsable_fila = session.get(Persona, decision.responsable_id)
    return DecisionDTO(
        id=decision.id,
        evento_id=decision.evento_id,
        version=decision.version,
        estado=decision.estado,
        estado_etiqueta=etiqueta_estado(decision.estado),
        recomendacion_id=decision.recomendacion_id,
        recomendacion_titulo=titulo_recomendacion,
        texto_final=decision.texto_final,
        responsable_id=decision.responsable_id,
        registrado_por_id=decision.registrado_por_id,
        responsable_nombre=responsable_fila.nombre if responsable_fila else None,
        apoyo_externo=decision.apoyo_externo,
        fecha_objetivo=decision.fecha_objetivo,
        fecha_registro=decision.fecha_registro,
    )


@router.get("/decisiones", response_model=DecisionListaDTO)
def listar_decisiones(
    responsable_id: int | None = None,
    estado: EstadoDecision | None = None,
    interseccion_id: int | None = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: Session = Depends(get_session),
    usuario: object = Depends(usuario_actual),
) -> DecisionListaDTO:
    """Memoria de decisión con filtros y datos resueltos en el backend (C-2).

    La consulta hace JOIN decision→evento_nearness→intersección (el filtro
    interseccion_id y los campos interseccion_nombre/evento_fecha_hora lo
    exigen) y dos alias de persona para los nombres resueltos.
    """
    responsable = aliased(Persona)
    registrador = aliased(Persona)
    recomendacion = aliased(RecomendacionCatalogo)
    consulta = (
        select(Decision, EventoNearness, Interseccion, recomendacion, responsable, registrador)
        .join(EventoNearness, Decision.evento_id == EventoNearness.id)
        .join(Interseccion, EventoNearness.interseccion_id == Interseccion.id)
        .join(responsable, Decision.responsable_id == responsable.id)
        .join(registrador, Decision.registrado_por_id == registrador.id)
        .join(recomendacion, Decision.recomendacion_id == recomendacion.id, isouter=True)
    )
    if estado is not None:
        consulta = consulta.where(Decision.estado == estado)
    if interseccion_id is not None:
        consulta = consulta.where(EventoNearness.interseccion_id == interseccion_id)
    if responsable_id is not None:
        consulta = consulta.where(Decision.responsable_id == responsable_id)

    total = int(session.scalar(select(func.count()).select_from(consulta.subquery())) or 0)
    filas = session.execute(
        consulta.order_by(Decision.fecha_registro.desc(), Decision.id.desc())
        .offset(offset)
        .limit(limit)
    ).all()

    decisiones = [
        DecisionFilaDTO(
            id=decision.id,
            evento_id=evento.id,
            version=decision.version,
            estado=decision.estado,
            estado_etiqueta=etiqueta_estado(decision.estado),
            interseccion_id=interseccion.id,
            interseccion_nombre=interseccion.nombre,
            evento_fecha_hora=evento.fecha_hora,
            recomendacion_id=decision.recomendacion_id,
            recomendacion_titulo=item_recomendacion.titulo if item_recomendacion else None,
            texto_final=decision.texto_final,
            apoyo_externo=decision.apoyo_externo,
            fecha_objetivo=decision.fecha_objetivo,
            fecha_registro=decision.fecha_registro,
            responsable_id=responsable_fila.id,
            responsable_nombre=responsable_fila.nombre,
            registrado_por_id=registrador_fila.id,
            registrado_por_nombre=registrador_fila.nombre,
        )
        for decision, evento, interseccion, item_recomendacion, responsable_fila, registrador_fila in filas
    ]
    return DecisionListaDTO(total=total, offset=offset, limit=limit, decisiones=decisiones)
