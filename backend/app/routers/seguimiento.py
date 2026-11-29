"""API de seguimiento: decisión vigente por evento con computados server-side
(D-09/D-10/D-11; EXEC-03).

El backend sirve estado_etiqueta, es_vencida y dias_vencido YA calculados —
el cliente NUNCA deriva estados, etiquetas ni conteos (C-2). La "vencida" es
una vista computada: JAMÁS existe como estado almacenado (D-09).
"""
from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, aliased

from app.auth import require_rol, usuario_actual
from app.db import get_session
from app.models import (
    Decision,
    Ejecucion,
    EventoNearness,
    Interseccion,
    Persona,
    RecomendacionCatalogo,
)
from app.schemas.decisiones import EstadoDecision, etiqueta_estado
from app.schemas.ejecucion import SeguimientoFilaDTO, SeguimientoListaDTO

router = APIRouter(tags=["seguimiento"])

# D-09: únicos estados que pueden estar vencidos — fecha objetivo pasada y
# sin ejecución registrada. Seguimiento (ya ejecutado), cerrada y anulada
# jamás cuentan como vencidos.
ESTADOS_VENCIBLES = ("decidida", "en_curso")


@router.get("/seguimiento", response_model=SeguimientoListaDTO)
def listar_seguimiento(
    estado: EstadoDecision | None = None,
    solo_vencidos: bool = False,
    offset: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: Session = Depends(get_session),
    usuario: object = Depends(usuario_actual),
) -> SeguimientoListaDTO:
    """Casos vigentes (decisión de mayor versión por evento) con nombres
    resueltos (C-2), próxima revisión de la ejecución (D-11), vencidos
    computados (D-09), filtros estado/solo_vencidos (D-10), paginación y
    conteos de KPI del conjunto completo.

    Orden estable: fecha objetivo ascendente con nulos al final, luego id —
    lo más próximo o vencido primero (sketch 007).
    """
    # Decisión VIGENTE (mayor versión) por evento.
    vigentes = (
        select(Decision.evento_id, func.max(Decision.version).label("max_version"))
        .group_by(Decision.evento_id)
        .subquery()
    )
    responsable = aliased(Persona)
    recomendacion = aliased(RecomendacionCatalogo)
    filas = session.execute(
        select(Decision, EventoNearness, Interseccion, responsable, recomendacion)
        .join(
            vigentes,
            (Decision.evento_id == vigentes.c.evento_id)
            & (Decision.version == vigentes.c.max_version),
        )
        .join(EventoNearness, Decision.evento_id == EventoNearness.id)
        .join(Interseccion, EventoNearness.interseccion_id == Interseccion.id)
        # WR-04: el responsable viaja isouter (como recomendacion) — hoy
        # responsable_id es NOT NULL, pero una integridad futura imperfecta
        # (purga parcial, import manual) NO debe eliminar casos del
        # seguimiento silenciosamente: la fila viaja con None y el cliente
        # muestra "—".
        .join(responsable, Decision.responsable_id == responsable.id, isouter=True)
        .join(recomendacion, Decision.recomendacion_id == recomendacion.id, isouter=True)
        .order_by(
            Decision.fecha_objetivo.is_(None),  # nulos al final
            Decision.fecha_objetivo.asc(),
            Decision.id.asc(),
        )
    ).all()

    hoy = date.today()
    ids_vigentes = [decision.id for decision, *_ in filas]

    # Última ejecución por caso (D-11: proxima_revision y fecha real viajan
    # en la fila — el cliente nunca las busca).
    ejecuciones: dict[int, Ejecucion] = {}
    if ids_vigentes:
        for ejecucion in session.scalars(
            select(Ejecucion)
            .where(Ejecucion.decision_id.in_(ids_vigentes))
            .order_by(Ejecucion.id)
        ).all():
            ejecuciones[ejecucion.decision_id] = ejecucion  # la última gana

    def _es_vencida(decision: Decision) -> bool:
        """Matriz D-09 (hallazgo de revisión): true SOLO para decidida/
        en_curso con fecha objetivo PASADA y sin ejecución registrada; false
        para seguimiento/cerrada/anulada — una ANULADA con fecha pasada NO es
        vencida ni entra en el filtro solo_vencidos ni en el KPI."""
        if decision.estado not in ESTADOS_VENCIBLES:
            return False
        if decision.fecha_objetivo is None or decision.fecha_objetivo >= hoy:
            return False
        return decision.id not in ejecuciones

    filas_dto: list[SeguimientoFilaDTO] = []
    conteos = {"en_curso": 0, "seguimiento": 0, "vencidos": 0, "cerrados": 0}
    for decision, evento, interseccion, resp, rec in filas:
        ejecucion = ejecuciones.get(decision.id)
        vencida = _es_vencida(decision)
        filas_dto.append(
            SeguimientoFilaDTO(
                decision_id=decision.id,
                evento_id=evento.id,
                version=decision.version,
                estado=decision.estado,
                estado_etiqueta=etiqueta_estado(decision.estado),
                interseccion_id=interseccion.id,
                interseccion_nombre=interseccion.nombre,
                recomendacion_titulo=rec.titulo if rec is not None else None,
                pet_segundos=evento.pet_segundos,
                # WR-04: tolerantes a responsable ausente (join isouter) —
                # el cliente renderiza el fallback "—".
                responsable_id=resp.id if resp is not None else None,
                responsable_nombre=resp.nombre if resp is not None else None,
                fecha_objetivo=decision.fecha_objetivo,
                proxima_revision=ejecucion.proxima_revision if ejecucion else None,
                fecha_real_ejecucion=ejecucion.fecha_real if ejecucion else None,
                es_vencida=vencida,
                dias_vencido=(hoy - decision.fecha_objetivo).days if vencida else None,
            )
        )
        # KPI del conjunto completo de casos vigentes (D-10) — ANTES de
        # filtros y paginación: los contadores son del tablero, no de la página.
        if decision.estado == "en_curso":
            conteos["en_curso"] += 1
        elif decision.estado == "seguimiento":
            conteos["seguimiento"] += 1
        elif decision.estado == "cerrada":
            conteos["cerrados"] += 1
        if vencida:
            conteos["vencidos"] += 1

    if estado is not None:
        filas_dto = [fila for fila in filas_dto if fila.estado == estado]
    if solo_vencidos:
        filas_dto = [fila for fila in filas_dto if fila.es_vencida]

    total = len(filas_dto)
    pagina = filas_dto[offset : offset + limit]
    return SeguimientoListaDTO(
        total=total, offset=offset, limit=limit, conteos=conteos, filas=pagina
    )


@router.get("/ejecucion/mis-casos", response_model=SeguimientoListaDTO)
def mis_casos(
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("operacion")),
) -> SeguimientoListaDTO:
    """Casos del rol operación (ROLE-02, D-01): decisiones VIGENTES (mayor
    versión por evento) con Decision.responsable_id == usuario.persona_id y
    estado en (decidida, en_curso, seguimiento) — los casos PENDIENTES de
    ejecutar deben verse para poder ejecutarlos (decisión del planner sobre
    la Pregunta Abierta 4: filtrar por filas de Ejecucion dejaría invisibles
    los casos aún no ejecutados). Orden fecha_objetivo ascendente — vencida
    primero (hereda la regla del sketch 007), con ejecución y evidencias
    cuando existan (mismo contrato de fila del seguimiento)."""
    usuario_ope = usuario  # require_rol garantiza el tipo Usuario
    vigentes = (
        select(Decision.evento_id, func.max(Decision.version).label("max_version"))
        .group_by(Decision.evento_id)
        .subquery()
    )
    responsable = aliased(Persona)
    recomendacion = aliased(RecomendacionCatalogo)
    filas = session.execute(
        select(Decision, EventoNearness, Interseccion, responsable, recomendacion)
        .join(
            vigentes,
            (Decision.evento_id == vigentes.c.evento_id)
            & (Decision.version == vigentes.c.max_version),
        )
        .join(EventoNearness, Decision.evento_id == EventoNearness.id)
        .join(Interseccion, EventoNearness.interseccion_id == Interseccion.id)
        .join(responsable, Decision.responsable_id == responsable.id, isouter=True)
        .join(recomendacion, Decision.recomendacion_id == recomendacion.id, isouter=True)
        .where(
            Decision.responsable_id == usuario_ope.persona_id,
            Decision.estado.in_(("decidida", "en_curso", "seguimiento")),
        )
        .order_by(
            Decision.fecha_objetivo.is_(None),  # nulos al final
            Decision.fecha_objetivo.asc(),
            Decision.id.asc(),
        )
    ).all()

    hoy = date.today()
    ids_vigentes = [decision.id for decision, *_ in filas]
    ejecuciones: dict[int, Ejecucion] = {}
    if ids_vigentes:
        for ejecucion in session.scalars(
            select(Ejecucion)
            .where(Ejecucion.decision_id.in_(ids_vigentes))
            .order_by(Ejecucion.id)
        ).all():
            ejecuciones[ejecucion.decision_id] = ejecucion  # la última gana

    filas_dto: list[SeguimientoFilaDTO] = []
    conteos = {"en_curso": 0, "seguimiento": 0, "vencidos": 0, "cerrados": 0}
    for decision, evento, interseccion, resp, rec in filas:
        ejecucion = ejecuciones.get(decision.id)
        vencida = (
            decision.estado in ESTADOS_VENCIBLES
            and decision.fecha_objetivo is not None
            and decision.fecha_objetivo < hoy
            and decision.id not in ejecuciones
        )
        filas_dto.append(
            SeguimientoFilaDTO(
                decision_id=decision.id,
                evento_id=evento.id,
                version=decision.version,
                estado=decision.estado,
                estado_etiqueta=etiqueta_estado(decision.estado),
                interseccion_id=interseccion.id,
                interseccion_nombre=interseccion.nombre,
                recomendacion_titulo=rec.titulo if rec is not None else None,
                pet_segundos=evento.pet_segundos,
                responsable_id=resp.id if resp is not None else None,
                responsable_nombre=resp.nombre if resp is not None else None,
                fecha_objetivo=decision.fecha_objetivo,
                proxima_revision=ejecucion.proxima_revision if ejecucion else None,
                fecha_real_ejecucion=ejecucion.fecha_real if ejecucion else None,
                es_vencida=vencida,
                dias_vencido=(hoy - decision.fecha_objetivo).days if vencida else None,
            )
        )
        if decision.estado == "en_curso":
            conteos["en_curso"] += 1
        elif decision.estado == "seguimiento":
            conteos["seguimiento"] += 1
        if vencida:
            conteos["vencidos"] += 1

    total = len(filas_dto)
    return SeguimientoListaDTO(total=total, offset=0, limit=total or 1, conteos=conteos, filas=filas_dto)
