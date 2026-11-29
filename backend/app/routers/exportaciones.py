"""Endpoints de exportación (Fase 5, EXPORT-01..04; D-02/D-10/D-15/D-11).

Escalonado por rol (D-02) — el backend es quien hace cumplir:
- Ficha PDF del caso: consulta, decisión, administración (todos menos operación).
- Informe de decisiones (SOLO Excel, rango libre): decisión, administración.
- Comparativo antes/después (PDF): decisión, administración.
- Excel crudo: administración.

CADA exportación exitosa escribe BitacoraDescarga ANTES de responder (D-10):
acción "ficha_pdf" | "informe_excel" | "comparativo_pdf" | "excel_crudo" con
detalle legible (rango o evento). La marca DATOS SIMULADOS · PILOTO va en el
encabezado de todos los documentos (D-15) y la nota de Ley 1581 en los que
contienen datos de personas (D-11).
"""
from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import require_rol
from app.db import get_session
from app.models import (
    ActorVial,
    BitacoraDescarga,
    Decision,
    Ejecucion,
    EventoNearness,
    Interseccion,
    Persona,
    RecomendacionCatalogo,
)
from app.schemas.decisiones import etiqueta_estado
from app.services.comparativos import ComparativoNoDisponible, ServicioComparativos
from app.services.exportacion_pdf import comparativo_pdf, ficha_pdf
from app.services.exportacion_xlsx import generar_excel_crudo, generar_informe

router = APIRouter(
    prefix="/exportaciones",
    tags=["exportaciones"],
)


def _registrar_bitacora(
    session: Session, usuario_id: int, accion: str, detalle: str
) -> None:
    """D-10: cada exportación exitosa añade una fila — ANTES del commit."""
    session.add(BitacoraDescarga(usuario_id=usuario_id, accion=accion, detalle=detalle))


@router.get("/ficha/{evento_id}")
def descargar_ficha(
    evento_id: int,
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("consulta", "decision", "administracion")),
) -> Response:
    """Ficha PDF del caso (EXPORT-01, D-02: todos menos operación).

    Evento inexistente → 404. El contenido arma el evento, la prioridad
    explicada, la recomendación de la decisión vigente, la decisión y la
    ejecución/estado. Lleva nota de Ley 1581 (datos de personas, D-11).
    """
    fila = session.execute(
        select(EventoNearness, Interseccion, ActorVial)
        .join(Interseccion, EventoNearness.interseccion_id == Interseccion.id)
        .join(ActorVial, EventoNearness.actor_principal_id == ActorVial.id, isouter=True)
        .where(EventoNearness.id == evento_id)
    ).first()
    if fila is None:
        raise HTTPException(status_code=404, detail="Evento no encontrado.")
    evento, interseccion, actor_principal = fila
    actor_secundario = (
        session.get(ActorVial, evento.actor_secundario_id)
        if evento.actor_secundario_id
        else None
    )

    # Decisión vigente (mayor versión) con su recomendación y responsable.
    vigente = session.scalars(
        select(Decision)
        .where(Decision.evento_id == evento_id, Decision.estado != "anulada")
        .order_by(Decision.version.desc())
        .limit(1)
    ).first()
    recomendacion = (
        session.get(RecomendacionCatalogo, vigente.recomendacion_id)
        if vigente and vigente.recomendacion_id
        else None
    )
    responsable = (
        session.get(Persona, vigente.responsable_id) if vigente else None
    )
    ejecucion = (
        session.scalars(
            select(Ejecucion).where(Ejecucion.decision_id == vigente.id).limit(1)
        ).first()
        if vigente
        else None
    )

    bytes_pdf = ficha_pdf(
        {
            "evento_id": evento.id,
            "interseccion_nombre": interseccion.nombre,
            "fecha_hora": evento.fecha_hora.strftime("%d de %B de %Y · %H:%M"),
            "pet_segundos": evento.pet_segundos,
            "actor_principal": actor_principal.nombre if actor_principal else "—",
            "actor_secundario": actor_secundario.nombre if actor_secundario else "—",
            "fuente": evento.fuente,
            "periodo": evento.fecha_hora.strftime("%B %Y").capitalize(),
            "criterio": f"Actor prioritario primero, luego PET de menor a mayor.",
            "limitaciones": "Datos de demostración generados a partir de agregados reales; no sustituyen la operación de la plataforma.",
            "recomendacion": recomendacion.titulo if recomendacion else (vigente.texto_final if vigente else "—"),
            "decision": vigente.texto_final or (recomendacion.titulo if recomendacion else "—") if vigente else "—",
            "quien_decidio": responsable.nombre if responsable else "—",
            "cuando_decision": vigente.fecha_registro.strftime("%d/%m/%Y %H:%M") if vigente else "—",
            "estado": etiqueta_estado(vigente.estado) if vigente else "—",
            "ejecucion_nota": ejecucion.nota if ejecucion else "—",
            "ejecucion_fecha": ejecucion.fecha_real.isoformat() if ejecucion else "—",
            "ejecucion_responsable": (
                session.get(Persona, ejecucion.responsable_id).nombre
                if ejecucion and session.get(Persona, ejecucion.responsable_id)
                else "—"
            ),
            "proxima_revision": ejecucion.proxima_revision.isoformat() if ejecucion and ejecucion.proxima_revision else "—",
        }
        if vigente
        else {
            "evento_id": evento.id,
            "interseccion_nombre": interseccion.nombre,
            "fecha_hora": evento.fecha_hora.strftime("%d de %B de %Y · %H:%M"),
            "pet_segundos": evento.pet_segundos,
            "actor_principal": actor_principal.nombre if actor_principal else "—",
            "actor_secundario": actor_secundario.nombre if actor_secundario else "—",
            "fuente": evento.fuente,
            "periodo": evento.fecha_hora.strftime("%B %Y").capitalize(),
            "criterio": "Actor prioritario primero, luego PET de menor a mayor.",
            "limitaciones": "Datos de demostración generados a partir de agregados reales; no sustituyen la operación de la plataforma.",
        }
    )

    _registrar_bitacora(
        session, usuario.id, "ficha_pdf", f"Descargó la ficha PDF del caso EV-{evento.id}"
    )
    session.commit()
    return Response(
        content=bytes_pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="ficha-EV-{evento.id}.pdf"'},
    )


@router.get("/informe")
def descargar_informe(
    desde: date = Query(...),
    hasta: date = Query(...),
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("decision", "administracion")),
) -> Response:
    """Informe de decisiones del periodo (EXPORT-02, D-12/D-13): SOLO Excel
    con rango de fechas LIBRE desde/hasta (desde > hasta → 422 — Pitfall 8)."""
    if desde > hasta:
        raise HTTPException(
            status_code=422,
            detail="La fecha inicial no puede ser posterior a la fecha final.",
        )
    bytes_xlsx = generar_informe(session, desde, hasta)
    _registrar_bitacora(
        session,
        usuario.id,
        "informe_excel",
        f"Exportó el informe de decisiones {desde.isoformat()} → {hasta.isoformat()}",
    )
    session.commit()
    return Response(
        content=bytes_xlsx,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f'attachment; filename="informe-decisiones-{desde.isoformat()}-{hasta.isoformat()}.xlsx"'
        },
    )


@router.get("/comparativo")
def descargar_comparativo(
    interseccion_id: int | None = Query(None),
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("decision", "administracion")),
) -> Response:
    """Comparativo antes/después en PDF (EXPORT-03).

    interseccion_id ausente = "Todas": itera las intersecciones con
    intervenciones ejecutadas llamando ServicioComparativos.comparativo() por
    CADA una y agrega los resultados — SIN modificar el servicio (F-3).
    404 solo si no hay NINGUNA intersección con datos."""
    servicio = ServicioComparativos(session)
    if interseccion_id is not None:
        try:
            datos = servicio.comparativo(interseccion_id)
        except ComparativoNoDisponible as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        bytes_pdf = comparativo_pdf(datos.model_dump())
        nombre_archivo = f"comparativo-{interseccion_id}.pdf"
        detalle_bitacora = f"Exportó el comparativo de la intersección {datos.interseccion_nombre}"
    else:
        comparativos = [
            servicio.comparativo(resumen.interseccion_id)
            for resumen in servicio.intervenciones()
        ]
        if not comparativos:
            raise HTTPException(
                status_code=404,
                detail="No hay intersecciones con intervenciones ejecutadas.",
            )
        # Agregado para el PDF "Todas": una sección por intersección —
        # comparativo_pdf recibe UN dict con listas de filas.
        datos_agregados = {
            "interseccion_nombre": "Todas las intersecciones intervenidas",
            "secciones": [c.model_dump() for c in comparativos],
        }
        bytes_pdf = comparativo_pdf(datos_agregados)
        nombre_archivo = "comparativo-todas.pdf"
        detalle_bitacora = "Exportó el comparativo de todas las intersecciones intervenidas"

    _registrar_bitacora(session, usuario.id, "comparativo_pdf", detalle_bitacora)
    session.commit()
    return Response(
        content=bytes_pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{nombre_archivo}"'},
    )


@router.get("/crudo")
def descargar_crudo(
    session: Session = Depends(get_session),
    usuario: object = Depends(require_rol("administracion")),
) -> Response:
    """Excel crudo de 3 hojas (EXPORT-04, D-14) — solo administración."""
    bytes_xlsx = generar_excel_crudo(session)
    _registrar_bitacora(
        session, usuario.id, "excel_crudo", "Exportó el Excel de datos crudos"
    )
    session.commit()
    return Response(
        content=bytes_xlsx,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": 'attachment; filename="datos-crudos-cali-previene.xlsx"'
        },
    )
