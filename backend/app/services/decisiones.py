"""Servicio de decisiones: registro append-only con historial (REC-04).

- C-3: toma la MISMA cerradura de proceso que la ingesta — un registro de
  decisión no puede confirmar entre la guardia y el borrado de una purga.
- Anulación (C-1): POST con estado 'anulada' crea una versión nueva que
  HEREDA contenido y responsables de la vigente (409 si no hay vigente o ya
  está anulada).
- El conflicto de unicidad (evento_id, version) se traduce a
  DecisionDuplicada SOLO si el ORIGEN de la excepción es esa constraint
  (verificado por el mensaje que SQLite reporta por columnas); cualquier otra
  violación de integridad se RELANZA.
"""
from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Decision, EventoNearness, Persona, RecomendacionCatalogo
from app.schemas.decisiones import DecisionNuevaDTO
from app.services.cerradura import cerradura_ingesta


class EventoNoEncontrado(LookupError):
    """El evento no existe (→ 404)."""


class PersonaNoEncontrada(LookupError):
    """Falta un responsable o no existe en el catálogo de personas (→ 422)."""


class RecomendacionNoEncontrada(LookupError):
    """La recomendación no existe o no pertenece a la causa marcada (→ 422)."""


class AnulacionInvalida(ValueError):
    """La anulación no tiene una decisión vigente válida que anular (→ 409)."""


class DecisionDuplicada(RuntimeError):
    """Dos envíos proponen la misma versión del evento (→ 409)."""


def _es_conflicto_version(error: IntegrityError) -> bool:
    """Verdadero SOLO si el ORIGEN es la constraint única (evento_id, version)
    de decision.

    IN-01: SQLite reporta la violación por columnas; PostgreSQL la reporta por
    el NOMBRE de la constraint ("duplicate key value violates unique
    constraint \"uq_decision_evento_version\""). Comparar contra ambos deja
    preparada la migración prevista en ADR-0001 sin cambiar el comportamiento
    actual.
    """
    origen = f"{error.orig or ''} {error}".lower()
    es_sqlite = "unique constraint failed" in origen and "decision.evento_id" in origen
    es_postgresql = "uq_decision_evento_version" in origen
    return es_sqlite or es_postgresql


class ServicioDecisiones:
    """Registro de decisiones bajo la cerradura compartida con la ingesta."""

    def __init__(self, session: Session) -> None:
        self.session = session

    # ------------------------------------------------------------------ consultas
    def decision_vigente(self, evento_id: int) -> Decision | None:
        """Fila de mayor versión del evento (D-07) o None si nunca se decidió."""
        return self.session.scalar(
            select(Decision)
            .where(Decision.evento_id == evento_id)
            .order_by(Decision.version.desc())
            .limit(1)
        )

    def _proxima_version(self, evento_id: int) -> int:
        """max(version) + 1 del evento — método propio para que las pruebas
        puedan forzar el conflicto de unicidad (Test 8)."""
        actual = self.session.scalar(
            select(func.max(Decision.version)).where(Decision.evento_id == evento_id)
        )
        return (actual or 0) + 1

    # ------------------------------------------------------------------ registro
    def registrar_decision(self, evento_id: int, datos: DecisionNuevaDTO) -> Decision:
        """Registra una versión nueva de decisión (D-06/D-07).

        La anulación hereda contenido y responsables de la vigente (C-1);
        los demás estados exigen responsables existentes (D-09, 422 operable).
        Todo el ciclo leer-versión/insertar/confirmar ocurre bajo la cerradura
        de la ingesta (C-3).
        """
        with cerradura_ingesta:
            evento = self.session.get(EventoNearness, evento_id)
            if evento is None:
                raise EventoNoEncontrado("Evento no encontrado.")

            if datos.estado == "anulada":
                vigente = self.decision_vigente(evento_id)
                if vigente is None:
                    raise AnulacionInvalida(
                        "No hay decisión vigente que anular para este evento."
                    )
                if vigente.estado == "anulada":
                    raise AnulacionInvalida("La decisión vigente ya está anulada.")
                # Enmienda D-05 (Fase 4): las decisiones NACEN en_curso — la
                # anulación aplica a decidida (filas históricas) o en_curso;
                # seguimiento/cerrada tienen su propio flujo (ejecutar/cerrar).
                if vigente.estado not in ("decidida", "en_curso"):
                    raise AnulacionInvalida(
                        "Solo se puede anular una decisión decidida o en curso."
                    )
                # C-1: la versión nueva HEREDA de la vigente contenido y
                # responsables — el historial queda autocontenido.
                recomendacion_id = vigente.recomendacion_id
                texto_final = vigente.texto_final
                apoyo_externo = vigente.apoyo_externo
                fecha_objetivo = vigente.fecha_objetivo
                responsable_id = vigente.responsable_id
                registrado_por_id = vigente.registrado_por_id
            else:
                responsable_id, registrado_por_id = self._validar_personas(datos)
                # WR-02/IN-03: la recomendación existe y es coherente con la
                # causa marcada (o con la sugerida si no se cambió).
                self._validar_recomendacion(evento, datos)
                recomendacion_id = datos.recomendacion_id
                texto_final = datos.texto_final
                apoyo_externo = datos.apoyo_externo
                fecha_objetivo = datos.fecha_objetivo

            decision = Decision(
                evento_id=evento_id,
                version=self._proxima_version(evento_id),
                estado=datos.estado,
                recomendacion_id=recomendacion_id,
                texto_final=texto_final,
                responsable_id=responsable_id,
                registrado_por_id=registrado_por_id,
                apoyo_externo=apoyo_externo,
                fecha_objetivo=fecha_objetivo,
            )
            self.session.add(decision)
            try:
                self.session.commit()
            except IntegrityError as error:
                self.session.rollback()
                if _es_conflicto_version(error):
                    raise DecisionDuplicada(
                        "La decisión ya fue registrada. Actualice la página e "
                        "inténtelo de nuevo."
                    ) from error
                raise  # violación de integridad ajena: se relanza
            return decision

    def _validar_personas(self, datos: DecisionNuevaDTO) -> tuple[int, int]:
        """Responsables obligatorios y existentes para estados que no son
        anulación (D-09 — 422 operable si faltan o no existen)."""
        if datos.responsable_id is None or datos.registrado_por_id is None:
            raise PersonaNoEncontrada(
                "Indica quién ejecutará la decisión y quién la registró."
            )
        for persona_id, mensaje in (
            (
                datos.responsable_id,
                "El responsable de ejecución no existe en el catálogo de personas.",
            ),
            (
                datos.registrado_por_id,
                "Quien registra no existe en el catálogo de personas.",
            ),
        ):
            if self.session.get(Persona, persona_id) is None:
                raise PersonaNoEncontrada(mensaje)
        return datos.responsable_id, datos.registrado_por_id

    def _validar_recomendacion(self, evento: EventoNearness, datos: DecisionNuevaDTO) -> None:
        """WR-02/IN-03: la recomendación debe EXISTIR (un id fantasma llegaría
        al commit como IntegrityError ajena → 500 inoperable) y pertenecer a
        la causa marcada del evento — la que viaja en el cuerpo (`causa_id`)
        o, si no se cambió de causa, la causa sugerida del propio evento.
        Falla con 422 operable en ambos casos (patrón de `_validar_personas`).
        """
        if datos.recomendacion_id is None:
            return
        recomendacion = self.session.get(RecomendacionCatalogo, datos.recomendacion_id)
        if recomendacion is None:
            raise RecomendacionNoEncontrada(
                "La recomendación indicada no existe en el catálogo."
            )
        causa_objetivo = (
            datos.causa_id if datos.causa_id is not None else evento.causa_probable_id
        )
        if causa_objetivo is not None and recomendacion.causa_probable_id != causa_objetivo:
            raise RecomendacionNoEncontrada(
                "La recomendación indicada no pertenece a la causa marcada del evento."
            )
