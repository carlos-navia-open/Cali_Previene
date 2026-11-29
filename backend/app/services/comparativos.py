"""Servicio del comparativo antes/después (D-12/D-13/D-14, D-18; COMP-01/02).

- El ancla es la ÚLTIMA fecha real de ejecución de la intersección
  (Supuesto A3 — la re-intervención D-07 reinicia el comparativo).
- Ventanas SEMIABIERTAS [inicio, fin) de 4 semanas, con `date` normalizado a
  `datetime` a las 00:00 (Pitfall 7 — misma convención de rango_mes).
- Recálculo de bandas con los umbrales VIGENTES para AMBAS ventanas (D-18 —
  misma vara): la banda congelada de cada evento NO se usa aquí y el PET
  guardado nunca cambia.
- D-13: los conteos parciales de una ventana "después" incompleta viajan
  igual, con `ventana_completa=false` y `dias_restantes`.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Decision, Ejecucion, EventoNearness, Interseccion
from app.schemas.ejecucion import ComparativoDTO, ComparativoResumenDTO
from app.services.parametros import leer_parametros
from app.services.priorizacion import banda_de

# D-12: ventanas fijas de 4 semanas — el ejemplo del propio COMP-01.
CUATRO_SEMANAS = timedelta(days=28)

# Claves de conteo por banda — SIEMPRE presentes (el cliente nunca las deriva).
BANDAS = ("critico", "alto", "moderado")


class ComparativoNoDisponible(LookupError):
    """La intersección no existe o no tiene intervenciones ejecutadas (→ 404)."""


class ServicioComparativos:
    """Cálculo del impacto de las intervenciones por intersección."""

    def __init__(self, session: Session) -> None:
        self.session = session

    # ------------------------------------------------------------- anclas
    def _ultima_ejecucion(self, interseccion_id: int) -> tuple[Ejecucion, Interseccion] | None:
        """Última ejecución de la intersección (ancla — Supuesto A3) con su
        intersección, o None si no hay intervenciones ejecutadas."""
        fila = self.session.execute(
            select(Ejecucion, Interseccion)
            .join(Decision, Ejecucion.decision_id == Decision.id)
            .join(EventoNearness, Decision.evento_id == EventoNearness.id)
            .join(Interseccion, EventoNearness.interseccion_id == Interseccion.id)
            .where(EventoNearness.interseccion_id == interseccion_id)
            .order_by(Ejecucion.fecha_real.desc(), Ejecucion.id.desc())
            .limit(1)
        ).first()
        return fila

    def intervenciones(self) -> list[ComparativoResumenDTO]:
        """Intersecciones con ejecuciones y su ancla (para los chips del front)."""
        filas = self.session.execute(
            select(Interseccion, Ejecucion.fecha_real, Ejecucion.id)
            .join(EventoNearness, EventoNearness.interseccion_id == Interseccion.id)
            .join(Decision, Decision.evento_id == EventoNearness.id)
            .join(Ejecucion, Ejecucion.decision_id == Decision.id)
            .order_by(Interseccion.nombre.asc(), Ejecucion.fecha_real.desc(), Ejecucion.id.desc())
        ).all()
        # La última ejecución por intersección (la primera fila de cada una).
        anclas: dict[int, ComparativoResumenDTO] = {}
        for interseccion, fecha_real, _id in filas:
            if interseccion.id not in anclas:
                anclas[interseccion.id] = ComparativoResumenDTO(
                    interseccion_id=interseccion.id,
                    interseccion_nombre=interseccion.nombre,
                    fecha_real=fecha_real,
                )
        return list(anclas.values())

    # ------------------------------------------------------------- comparativo
    def comparativo(self, interseccion_id: int) -> ComparativoDTO:
        """Duelo de cifras antes/después de la intervención (COMP-01/COMP-02)."""
        ancla = self._ultima_ejecucion(interseccion_id)
        if ancla is None:
            raise ComparativoNoDisponible(
                "Esa intersección no tiene intervenciones ejecutadas."
            )
        ejecucion, interseccion = ancla
        fecha_real = ejecucion.fecha_real

        # Ventanas semiabiertas ±28 días, date → datetime 00:00 (Pitfall 7).
        antes_inicio = fecha_real - CUATRO_SEMANAS
        despues_fin = fecha_real + CUATRO_SEMANAS
        antes_inicio_dt = datetime.combine(antes_inicio, datetime.min.time())
        despues_fin_dt = datetime.combine(despues_fin, datetime.min.time())
        despues_inicio_dt = datetime.combine(fecha_real, datetime.min.time())

        # D-18: recálculo con la vara VIGENTE para ambas ventanas — la banda
        # congelada del evento NO se usa aquí; el PET guardado nunca cambia.
        critico_max, alto_max = leer_parametros(self.session)
        eventos = self.session.scalars(
            select(EventoNearness).where(
                EventoNearness.interseccion_id == interseccion_id,
                EventoNearness.fecha_hora >= antes_inicio_dt,
                EventoNearness.fecha_hora < despues_fin_dt,
            )
        ).all()

        conteos = {
            "antes": {banda: 0 for banda in BANDAS},
            "despues": {banda: 0 for banda in BANDAS},
        }
        pet_min: dict[str, float | None] = {"antes": None, "despues": None}
        for evento in eventos:
            lado = "antes" if evento.fecha_hora < despues_inicio_dt else "despues"
            banda = banda_de(evento.pet_segundos, critico_max, alto_max)
            conteos[lado][banda] += 1
            if pet_min[lado] is None or evento.pet_segundos < pet_min[lado]:
                pet_min[lado] = evento.pet_segundos

        # D-13: aviso honesto de ventana parcial — los datos parciales viajan
        # igual, nunca se ocultan.
        hoy = date.today()
        ventana_completa = hoy >= despues_fin
        dias_restantes = (despues_fin - hoy).days if not ventana_completa else None

        # Ajuste 3 (2026-11-26): cifra titular de críticos calculada AQUÍ — el
        # cliente nunca deriva conteos (C-2). Sin críticos antes, el % de
        # disminución NO es computable: viaja None — no se inventa 0 ni 100.
        criticos_antes = conteos["antes"]["critico"]
        criticos_despues = conteos["despues"]["critico"]
        disminucion_criticos_pct = (
            round((criticos_antes - criticos_despues) / criticos_antes * 100, 1)
            if criticos_antes > 0
            else None
        )

        return ComparativoDTO(
            interseccion_id=interseccion.id,
            interseccion_nombre=interseccion.nombre,
            fecha_real=fecha_real,
            ventana_antes_inicio=antes_inicio,
            ventana_antes_fin=fecha_real,
            ventana_despues_inicio=fecha_real,
            ventana_despues_fin=despues_fin,
            conteos_antes=conteos["antes"],
            conteos_despues=conteos["despues"],
            pet_minimo_antes=pet_min["antes"],
            pet_minimo_despues=pet_min["despues"],
            criticos_antes=criticos_antes,
            criticos_despues=criticos_despues,
            disminucion_criticos_pct=disminucion_criticos_pct,
            ventana_completa=ventana_completa,
            dias_restantes=dias_restantes,
        )
