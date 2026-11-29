"""API de ejecución: registro multipart con evidencia (EXEC-01, D-01..D-04).

Patrón delgado de routers/decisiones.py: delega en el servicio y traduce
errores de dominio a HTTP con detail en español operable. El multipart exige
python-multipart (checkpoint T-04-SC aprobado) — sin él FastAPI rechaza la
request al validar.
"""
from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import require_rol, usuario_actual
from app.db import get_session
from app.models import Ejecucion, Evidencia, Persona
from app.schemas.decisiones import DecisionDTO, etiqueta_estado
from app.schemas.ejecucion import (
    CierreDTO,
    EjecucionDTO,
    EjecucionNuevaDTO,
    EvidenciaDTO,
)
from app.services.decisiones import PersonaNoEncontrada
from app.services.ejecucion import (
    CasoNoPropio,
    DecisionNoEncontrado,
    EvidenciaInvalida,
    EstadoInvalido,
    ServicioEjecucion,
)

router = APIRouter(tags=["decisiones"])


def _evidencias_de_sesion(session: Session, ejecucion_id: int) -> list[EvidenciaDTO]:
    """Evidencias de una ejecución con la URL servida computada server-side
    (patrón video_url: el cliente solo muestra `/media/{ruta}`)."""
    filas = session.scalars(
        select(Evidencia)
        .where(Evidencia.ejecucion_id == ejecucion_id)
        .order_by(Evidencia.id)
    ).all()
    return [
        EvidenciaDTO(
            id=e.id,
            ruta=e.ruta,
            url_servida=f"/media/{e.ruta}",
            tipo=e.tipo,
            nombre_original=e.nombre_original,
        )
        for e in filas
    ]


def _ejecucion_dto(session: Session, ejecucion: Ejecucion) -> EjecucionDTO:
    responsable = session.get(Persona, ejecucion.responsable_id)
    return EjecucionDTO(
        id=ejecucion.id,
        decision_id=ejecucion.decision_id,
        nota=ejecucion.nota,
        fecha_real=ejecucion.fecha_real,
        proxima_revision=ejecucion.proxima_revision,
        responsable_id=ejecucion.responsable_id,
        responsable_nombre=responsable.nombre if responsable else "",
        evidencias=_evidencias_de_sesion(session, ejecucion.id),
    )


@router.post(
    "/decisiones/{decision_id}/ejecucion",
    status_code=201,
    response_model=EjecucionDTO,
)
def registrar_ejecucion(
    decision_id: int,
    nota: str | None = Form(None),
    fecha_real: date | None = Form(None),
    proxima_revision: date | None = Form(None),
    responsable_id: int | None = Form(None),
    fotos: list[UploadFile] | None = File(None),
    documento: UploadFile | None = File(None),
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("operacion", "administracion")),
) -> EjecucionDTO:
    """Registra la ejecución de la decisión vigente con evidencia (D-01..D-04).

    Multipart: ≥1 foto obligatoria, documento opcional, nota y fecha real
    obligatorias (D-01/D-02); responsable sugerido de la decisión y editable
    (D-04). El caso pasa a seguimiento sin acción extra (D-05).
    """
    servicio = ServicioEjecucion(session)
    datos = EjecucionNuevaDTO(
        nota=nota,
        fecha_real=fecha_real,
        proxima_revision=proxima_revision,
        responsable_id=responsable_id,
    )
    try:
        ejecucion = servicio.registrar_ejecucion(
            decision_id, datos, fotos or [], documento, usuario=usuario
        )
    except DecisionNoEncontrado as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except CasoNoPropio as error:
        # ROLE-02/T-5-05: el rol operación solo ejecuta casos propios (403).
        raise HTTPException(status_code=403, detail=str(error)) from error
    except EstadoInvalido as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except (EvidenciaInvalida, PersonaNoEncontrada) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return _ejecucion_dto(session, ejecucion)


@router.post("/decisiones/{decision_id}/cierre", response_model=DecisionDTO)
def cerrar_caso(
    decision_id: int,
    cuerpo: CierreDTO,
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("decision", "administracion")),
) -> DecisionDTO:
    """Cierra el caso con auditoría (D-05/D-06/D-08; EXEC-02).

    Solo desde seguimiento; exige una identidad de cierre existente y
    DISTINTA del ejecutor de la última ejecución (guard server-side "no juez
    y parte", D-06). Observaciones opcionales (D-08). Responde 200: es una
    actualización de la fila vigente, no una creación.
    """
    servicio = ServicioEjecucion(session)
    try:
        decision = servicio.cerrar_caso(decision_id, cuerpo)
    except DecisionNoEncontrado as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except EstadoInvalido as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except PersonaNoEncontrada as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    cerrador = session.get(Persona, decision.cerrada_por_id)
    return DecisionDTO(
        id=decision.id,
        evento_id=decision.evento_id,
        version=decision.version,
        estado=decision.estado,
        estado_etiqueta=etiqueta_estado(decision.estado),
        recomendacion_id=decision.recomendacion_id,
        texto_final=decision.texto_final,
        responsable_id=decision.responsable_id,
        registrado_por_id=decision.registrado_por_id,
        apoyo_externo=decision.apoyo_externo,
        fecha_objetivo=decision.fecha_objetivo,
        fecha_registro=decision.fecha_registro,
        cerrada_por_id=decision.cerrada_por_id,
        cerrada_por_nombre=cerrador.nombre if cerrador else None,
        fecha_cierre=decision.fecha_cierre,
        observaciones_cierre=decision.observaciones_cierre,
    )
