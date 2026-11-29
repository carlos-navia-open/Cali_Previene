"""Generación de Excel de exportación (Fase 5, EXPORT-02/04; D-12/D-13/D-14).

openpyxl con workbook NORMAL (no write-only): los tests releen el archivo
para afirmar el contenido (T-5-19).

- Informe de decisiones (EXPORT-02, D-12/D-13): SOLO Excel, con un rango de
  fechas LIBRE desde/hasta — nunca el mes del tablero (Pitfall 8).
- Excel crudo (EXPORT-04, D-14): UN archivo con 3 hojas de nombres fijos
  ("Eventos", "Decisiones", "Catalogos") — el PET va como FLOAT crudo en
  celda numérica: la coma es solo presentación de la interfaz y los PDF
  (Pitfall 7).
"""
from __future__ import annotations

from datetime import date, datetime

from openpyxl import Workbook
from openpyxl.worksheet.worksheet import Worksheet
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    ActorVial,
    CausaProbable,
    Decision,
    Ejecucion,
    Evidencia,
    EventoNearness,
    Interseccion,
    Persona,
    RecomendacionCatalogo,
)

ETIQUETAS_ESTADO = {
    "decidida": "Decidida",
    "en_curso": "En curso",
    "seguimiento": "Seguimiento",
    "cerrada": "Cerrada",
    "anulada": "Anulada",
}

MARCA_SIMULADOS = "DATOS SIMULADOS · PILOTO"


def _hoja(workbook: Workbook, titulo: str, encabezados: list[str]) -> Worksheet:
    hoja = workbook.create_sheet(title=titulo)
    hoja.append(encabezados)
    for celda in hoja[1]:
        celda.font = celda.font.copy(bold=True)
    return hoja


def _etiqueta(estado: str) -> str:
    """Etiqueta es-CO servida (mismo mapa de schemas/decisiones.py)."""
    return ETIQUETAS_ESTADO.get(estado, estado)


def generar_informe(session: Session, desde: date, hasta: date) -> bytes:
    """Informe de decisiones del periodo (EXPORT-02, D-12/D-13): SOLO Excel.

    Filas de decisiones cuyo fecha_registro cae en el rango [desde, hasta]
    (el rango es LIBRE — nunca el mes del tablero, Pitfall 8) con columnas
    qué/quién/cuándo/estado. La marca de simulados viaja como primera fila
    de contexto (D-15).
    """
    workbook = Workbook()
    # La hoja por defecto se convierte en el informe.
    hoja = workbook.active
    hoja.title = "Informe"
    hoja.append([MARCA_SIMULADOS])
    hoja.append([f"Decisiones registradas entre {desde.isoformat()} y {hasta.isoformat()}"])
    hoja.append(
        ["Qué (intersección · recomendación)", "Quién decidió", "Cuándo", "Estado"]
    )
    for celda in hoja[3]:
        celda.font = celda.font.copy(bold=True)

    filas = session.execute(
        select(Decision, Interseccion, RecomendacionCatalogo, Persona)
        .join(EventoNearness, Decision.evento_id == EventoNearness.id)
        .join(Interseccion, EventoNearness.interseccion_id == Interseccion.id)
        .join(
            RecomendacionCatalogo,
            Decision.recomendacion_id == RecomendacionCatalogo.id,
            isouter=True,
        )
        .join(Persona, Decision.responsable_id == Persona.id, isouter=True)
        .where(Decision.fecha_registro >= datetime.combine(desde, datetime.min.time()))
        .where(Decision.fecha_registro < datetime.combine(hasta, datetime.min.time()) + __import__("datetime").timedelta(days=1))
        .order_by(Decision.fecha_registro.asc(), Decision.id.asc())
    ).all()

    for decision, interseccion, recomendacion, responsable in filas:
        que = (
            f"{interseccion.nombre} · {recomendacion.titulo}"
            if recomendacion is not None
            else f"{interseccion.nombre} · {decision.texto_final or 'Decisión del catálogo'}"
        )
        hoja.append(
            [
                que,
                responsable.nombre if responsable else "—",
                decision.fecha_registro.strftime("%Y-%m-%d %H:%M"),
                _etiqueta(decision.estado),
            ]
        )

    buffer = io_bytes()
    workbook.save(buffer)
    buffer.seek(0)
    return buffer.read()


def io_bytes():
    """BytesIO local — evita sombrear el nombre del módulo io en los tests."""
    from io import BytesIO

    return BytesIO()


def generar_excel_crudo(session: Session) -> bytes:
    """Excel crudo (EXPORT-04, D-14): UN archivo con 3 hojas de nombres
    fijos. El PET va como FLOAT crudo en celda numérica (Pitfall 7 — la coma
    es solo presentación de la interfaz y los PDF)."""
    workbook = Workbook()
    workbook.remove(workbook.active)

    # ---- Hoja Eventos
    hoja_eventos = _hoja(
        workbook,
        "Eventos",
        ["id", "interseccion", "fecha_hora", "pet_segundos", "actor_principal", "actor_secundario"],
    )
    actores = {
        actor.id: actor.nombre for actor in session.scalars(select(ActorVial)).all()
    }
    eventos = session.scalars(
        select(EventoNearness).order_by(EventoNearness.id.asc())
    ).all()
    intersecciones = {
        i.id: i.nombre for i in session.scalars(select(Interseccion)).all()
    }
    for evento in eventos:
        hoja_eventos.append(
            [
                evento.id,
                intersecciones.get(evento.interseccion_id, ""),
                evento.fecha_hora.strftime("%Y-%m-%d %H:%M:%S"),
                evento.pet_segundos,  # FLOAT crudo — celda numérica (Pitfall 7)
                actores.get(evento.actor_principal_id, ""),
                actores.get(evento.actor_secundario_id, "") if evento.actor_secundario_id else "",
            ]
        )

    # ---- Hoja Decisiones (con ejecución y estado)
    hoja_decisiones = _hoja(
        workbook,
        "Decisiones",
        [
            "evento_id",
            "interseccion",
            "version",
            "estado",
            "responsable",
            "fecha_registro",
            "ejecucion_nota",
            "ejecucion_fecha_real",
            "evidencias",
        ],
    )
    filas = session.execute(
        select(Decision, Interseccion, Persona)
        .join(EventoNearness, Decision.evento_id == EventoNearness.id)
        .join(Interseccion, EventoNearness.interseccion_id == Interseccion.id, isouter=True)
        .join(Persona, Decision.responsable_id == Persona.id, isouter=True)
        .order_by(Decision.id.asc())
    ).all()
    for decision, interseccion, responsable in filas:
        ejecucion = session.scalars(
            select(Ejecucion).where(Ejecucion.decision_id == decision.id).limit(1)
        ).first()
        evidencias = (
            session.scalars(select(Evidencia).where(Evidencia.ejecucion_id == ejecucion.id)).all()
            if ejecucion is not None
            else []
        )
        hoja_decisiones.append(
            [
                decision.evento_id,
                interseccion.nombre if interseccion else "",
                decision.version,
                _etiqueta(decision.estado),
                responsable.nombre if responsable else "",
                decision.fecha_registro.strftime("%Y-%m-%d %H:%M"),
                ejecucion.nota if ejecucion else "",
                ejecucion.fecha_real.isoformat() if ejecucion else "",
                len(evidencias),
            ]
        )

    # ---- Hoja Catalogos (intersecciones, causas, recomendaciones)
    hoja_catalogos = _hoja(
        workbook,
        "Catalogos",
        ["tipo", "id", "nombre", "detalle"],
    )
    for interseccion in session.scalars(select(Interseccion).order_by(Interseccion.nombre)).all():
        hoja_catalogos.append(["interseccion", interseccion.id, interseccion.nombre, ""])
    for causa in session.scalars(select(CausaProbable).order_by(CausaProbable.nombre)).all():
        hoja_catalogos.append(["causa", causa.id, causa.nombre, ""])
    for recomendacion in session.scalars(
        select(RecomendacionCatalogo).order_by(RecomendacionCatalogo.id.asc())
    ).all():
        hoja_catalogos.append(["recomendacion", recomendacion.id, recomendacion.titulo, recomendacion.tipo_intervencion])

    buffer = io_bytes()
    workbook.save(buffer)
    buffer.seek(0)
    return buffer.read()
