"""Servicio de ingesta: cargar / purgar / recargar en transacción todo-o-nada (D-11).

Expuesto DOS veces con la MISMA lógica (D-13): por endpoints
(`/api/admin/ingesta`) y por CLI (`uv run python -m app.cli_ingesta`).
"""
from __future__ import annotations

from datetime import date

from sqlalchemy import func, insert, select
from sqlalchemy.orm import Session

from app.models import (
    ActorVial,
    AgregadoActor,
    EventoNearness,
    Interseccion,
    PeriodoAgregado,
    RegistroIngesta,
)
from app.providers.base import ProveedorEventos
from app.providers.factory import get_proveedor


class FuenteYaCargada(ValueError):
    """La fuente ya tiene eventos cargados; se sugiere recargar (409)."""


class ServicioIngesta:
    """Orquesta el proveedor y la persistencia todo-o-nada (D-11)."""

    def __init__(self, session: Session, proveedor: ProveedorEventos | None = None) -> None:
        self.session = session
        self.proveedor = proveedor or get_proveedor()

    # ------------------------------------------------------------------ cargar
    def cargar(self) -> int:
        """Carga catálogos + agregados + eventos de la fuente configurada.

        Idempotente: rechaza si ya hay eventos de esa fuente (sugerir recargar).
        Devuelve el total de eventos insertados. Todo-o-nada: cualquier error
        deja la BD como estaba (D-11).
        """
        fuente = self.proveedor.nombre()
        existentes = self.session.scalar(
            select(func.count(EventoNearness.id)).where(EventoNearness.fuente == fuente)
        )
        if existentes:
            raise FuenteYaCargada(
                f"Ya hay {existentes} eventos de la fuente '{fuente}' en la base de datos. "
                "Use la acción Recargar para purgarlos y volver a cargar."
            )
        try:
            total = self._persistir_fuente(fuente)
            self.session.commit()
            return total
        except Exception:
            self.session.rollback()
            raise

    def _persistir_fuente(self, fuente: str) -> int:
        # 1. Catálogos (D-15): get-or-create por nombre.
        intersecciones: dict[str, Interseccion] = {}
        for dto in self.proveedor.cargar_intersecciones():
            existente = self.session.scalar(
                select(Interseccion).where(Interseccion.nombre == dto.nombre)
            )
            if existente is None:
                existente = Interseccion(nombre=dto.nombre)
                self.session.add(existente)
                self.session.flush()
            intersecciones[dto.nombre] = existente

        actores: dict[str, ActorVial] = {}
        for dto in self.proveedor.cargar_actores():
            existente = self.session.scalar(
                select(ActorVial).where(ActorVial.nombre == dto.nombre)
            )
            if existente is None:
                existente = ActorVial(nombre=dto.nombre, peso_relativo=dto.peso_relativo)
                self.session.add(existente)
                self.session.flush()
            actores[dto.nombre] = existente

        # 2. Agregados (D-18), incluidos los periodos "Promedio" (derivados,
        #    no fuente — el generador los ignora, Pitfall 3).
        periodos: dict[tuple[int, str], PeriodoAgregado] = {}
        for dto in self.proveedor.cargar_agregados():
            inter = intersecciones[dto.interseccion]
            clave = (inter.id, dto.periodo_etiqueta)
            periodo = periodos.get(clave)
            if periodo is None:
                periodo = PeriodoAgregado(
                    interseccion_id=inter.id,
                    etiqueta=dto.periodo_etiqueta,
                    fecha_inicio=dto.fecha_inicio,
                    fecha_fin=dto.fecha_fin,
                    total_near_misses=dto.total_near_misses,
                    es_promedio=dto.es_promedio,
                )
                self.session.add(periodo)
                self.session.flush()
                periodos[clave] = periodo
            self.session.add(
                AgregadoActor(
                    periodo_id=periodo.id,
                    actor_id=actores[dto.actor].id,
                    volumen=dto.volumen,
                    velocidad_kmh=dto.velocidad_kmh,
                    ttc_segundos=dto.ttc_segundos,
                    peso_relativo=dto.peso_relativo,
                )
            )

        # 3. Eventos individuales — inserción masiva (Core) por rendimiento.
        eventos = self.proveedor.cargar_eventos()
        filas = [
            {
                "interseccion_id": intersecciones[e.interseccion].id,
                "fecha_hora": e.fecha_hora,
                "pet_segundos": e.pet_segundos,
                "actor_principal_id": actores[e.actor_principal].id,
                "actor_secundario_id": (
                    actores[e.actor_secundario].id if e.actor_secundario else None
                ),
                "es_simulado": e.es_simulado,  # D-09: marcación en BD
                "video_url": e.video_url,  # D-23: por referencia
                "fuente": fuente,
            }
            for e in eventos
        ]
        if filas:
            self.session.execute(insert(EventoNearness), filas)

        # 4. Registro de ingesta (D-20): alimenta el resumen de /admin.
        fechas = [e.fecha_hora for e in eventos]
        self.session.add(
            RegistroIngesta(
                fuente=fuente,
                proveedor=type(self.proveedor).__name__,
                total_eventos=len(filas),
                periodo_inicio=min(fechas).date() if fechas else None,
                periodo_fin=max(fechas).date() if fechas else None,
                exito=True,
            )
        )
        return len(filas)

    # ------------------------------------------------------------------ purgar
    def purgar(self) -> int:
        """Borra SOLO filas con es_simulado=TRUE (D-11); catálogos y agregados se recargan.

        Los eventos con es_simulado=FALSE (datos reales futuros) sobreviven.
        Devuelve el número de eventos eliminados.
        """
        try:
            total = self.session.scalar(
                select(func.count(EventoNearness.id)).where(EventoNearness.es_simulado.is_(True))
            )
            self.session.query(EventoNearness).filter(
                EventoNearness.es_simulado.is_(True)
            ).delete(synchronize_session=False)
            self.session.query(RegistroIngesta).delete(synchronize_session=False)
            self.session.query(AgregadoActor).delete(synchronize_session=False)
            self.session.query(PeriodoAgregado).delete(synchronize_session=False)
            self.session.commit()
            return int(total or 0)
        except Exception:
            self.session.rollback()
            raise

    # ---------------------------------------------------------------- recargar
    def recargar(self) -> int:
        """Purga + carga en una sola operación lógica (D-11/D-14)."""
        self.purgar()
        return self.cargar()

    # ------------------------------------------------------------------ estado
    def estado(self) -> dict:
        """Resumen D-20: cuántos eventos, de qué periodo y con qué fuente.

        `es_simulado` refleja la fuente de la ÚLTIMA ingesta (la fuente activa),
        no una mezcla: tras recargar la fuente simulada con eventos reales
        residuales, /admin debe seguir mostrando que lo cargado es simulado.
        """
        ultima = self.session.scalar(
            select(RegistroIngesta).order_by(RegistroIngesta.fecha_ingesta.desc(), RegistroIngesta.id.desc())
        )
        total = int(
            self.session.scalar(select(func.count(EventoNearness.id))) or 0
        )
        simulados = int(
            self.session.scalar(
                select(func.count(EventoNearness.id)).where(EventoNearness.es_simulado.is_(True))
            )
            or 0
        )
        if ultima is not None:
            es_simulado = ultima.fuente == "simulado"
        else:
            es_simulado = total > 0 and simulados == total
        periodo_inicio = self.session.scalar(select(func.min(EventoNearness.fecha_hora)))
        periodo_fin = self.session.scalar(select(func.max(EventoNearness.fecha_hora)))
        return {
            "total_eventos": total,
            "periodo_inicio": periodo_inicio.date() if periodo_inicio else None,
            "periodo_fin": periodo_fin.date() if periodo_fin else None,
            "fuente": ultima.fuente if ultima else None,
            "es_simulado": es_simulado,
            "ultima_ingesta": (
                {
                    "fecha_ingesta": ultima.fecha_ingesta,
                    "fuente": ultima.fuente,
                    "total_eventos": ultima.total_eventos,
                    "exito": ultima.exito,
                }
                if ultima
                else None
            ),
        }
