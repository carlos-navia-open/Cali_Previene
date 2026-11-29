"""Servicio de ingesta: cargar / purgar / recargar en transacción todo-o-nada (D-11).

Expuesto DOS veces con la MISMA lógica (D-13): por endpoints
(`/api/admin/ingesta`) y por CLI (`uv run python -m app.cli_ingesta`).
"""
from __future__ import annotations

from datetime import date
from threading import RLock

from sqlalchemy import func, insert, select
from sqlalchemy.orm import Session

from app.models import (
    ActorVial,
    AgregadoActor,
    CausaProbable,
    Decision,
    EventoNearness,
    Ejecucion,
    Interseccion,
    PeriodoAgregado,
    RegistroIngesta,
)
from app.providers.base import ProveedorEventos
from app.providers.factory import get_proveedor
from app.services.cerradura import cerradura_ingesta
from app.services.parametros import ParametrosNoSembrados

# WR-05: serializa cargar/recargar dentro del proceso (SQLite + FastAPI con
# endpoints síncronos comparten proceso): dos POST concurrentes ya no pueden
# pasar ambos la verificación con `existentes = 0` (carrera check-then-insert).
# C-3: UN solo RLock por proceso, compartido por cargar/purgar/recargar, el
# registro de decisiones y los parámetros — vive en services/cerradura.py
# (módulo hoja SIN dependencias) para que parametros/priorizacion/decisiones
# puedan importarlo sin ciclos.


class FuenteYaCargada(ValueError):
    """La fuente ya tiene eventos cargados; se sugiere recargar (409)."""


class DecisionesBloqueanPurga(ValueError):
    """Hay decisiones registradas sobre eventos simulados: purgar las dejaría
    huérfanas (SQLite no impone FKs sin pragma) — se exige gestión previa (409)."""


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
        deja la BD como estaba (D-11). Serializado con la cerradura
        compartida para cerrar la carrera check-then-insert (WR-05).
        """
        with cerradura_ingesta:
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
                sembrar_escenario_demo(self.session)  # D-19/D-20 (Fase 4)
                return total
            except Exception:
                self.session.rollback()
                raise

    def _persistir_fuente(self, fuente: str) -> int:
        # WR-04: el dataset se materializa UNA sola vez — cada llamada a
        # `cargar_eventos()` ejecuta la generación completa (decenas de miles
        # de DTOs en el simulado) y, con una fuente no determinista, consumirlo
        # dos veces podría hacer divergir el diccionario de causas de las filas
        # insertadas (FK nula o causa fantasma).
        eventos = self.proveedor.cargar_eventos()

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

        # 1b. Causas probables que traen los eventos (D-11): get-or-create por
        # nombre — la FK queda íntegra aunque la regla del generador y el seed
        # del lifespan diverjan.
        causas: dict[str, CausaProbable] = {}
        for dto in eventos:
            if dto.causa_probable is None or dto.causa_probable in causas:
                continue
            causa = self.session.scalar(
                select(CausaProbable).where(CausaProbable.nombre == dto.causa_probable)
            )
            if causa is None:
                causa = CausaProbable(nombre=dto.causa_probable)
                self.session.add(causa)
                self.session.flush()
            causas[dto.causa_probable] = causa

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
                    fuente=fuente,  # WR-02: marcación de origen para la purga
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
        # D-18: la banda se CONGELA con los umbrales VIGENTES del momento,
        # leidos UNA vez por carga (los eventos de la tanda nacen con la
        # misma vara; los cambios posteriores de umbrales no los tocan).
        # Import perezoso: evita el ciclo inesta→parametros→cerradura al
        # construir el módulo (los routers importan servicios al arrancar).
        from app.services.parametros import leer_parametros
        from app.services.priorizacion import (
            ALTO_MAX_DEFECTO,
            CRITICO_MAX_DEFECTO,
            banda_de,
        )

        # El CLI (D-13) corre SIN lifespan: si la fila de parámetros no está
        # sembrada, la tanda congela con los defaults del producto (1.0/3.0)
        # en lugar de fallar — la fila se siembra al arrancar la app.
        try:
            critico_max, alto_max = leer_parametros(self.session)
        except ParametrosNoSembrados:
            critico_max, alto_max = CRITICO_MAX_DEFECTO, ALTO_MAX_DEFECTO
        filas = [
            {
                "interseccion_id": intersecciones[e.interseccion].id,
                "fecha_hora": e.fecha_hora,
                "pet_segundos": e.pet_segundos,
                "actor_principal_id": actores[e.actor_principal].id,
                "actor_secundario_id": (
                    actores[e.actor_secundario].id if e.actor_secundario else None
                ),
                "causa_probable_id": (
                    causas[e.causa_probable].id if e.causa_probable else None
                ),
                "es_simulado": e.es_simulado,  # D-09: marcación en BD
                "banda": banda_de(e.pet_segundos, critico_max, alto_max),  # D-18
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
    def _guardar_decisiones(self) -> None:
        """Guardia ANTES de borrar (Pitfall 2, REC-04): si hay decisiones que
        referencien eventos simulados, la purga las dejaría huérfanas — se
        bloquea con mensaje operable. La carrera guardia↔registro está cerrada
        por contrato: `registrar_decision` (03-01) adquiere la MISMA cerradura
        de proceso (`cerradura_ingesta`), así un registro no puede confirmar
        entre esta guardia y el borrado (C-3)."""
        from app.models import Decision

        con_decisiones = self.session.scalar(
            select(func.count(Decision.id))
            .join(EventoNearness, Decision.evento_id == EventoNearness.id)
            .where(EventoNearness.es_simulado.is_(True))
        )
        if con_decisiones:
            raise DecisionesBloqueanPurga(
                "Hay decisiones registradas sobre eventos de demostración. "
                "Gestione o anule esas decisiones antes de purgar, o la memoria "
                "de decisión quedaría huérfana."
            )

    def _purgar_sin_commit(self) -> int:
        """Borra SOLO datos simulados SIN cerrar la transacción (D-11, WR-02).

        - Eventos: solo filas con es_simulado=TRUE (D-09) — los eventos reales
          (es_simulado=FALSE) sobreviven.
        - RegistroIngesta, PeriodoAgregado y AgregadoActor NO tienen columna
          `es_simulado`: se borran solo sus filas de la fuente simulada
          (`fuente == "simulado"`, misma convención que `estado()` usa para
          derivar `es_simulado`) — el registro de auditoría (D-20) y los
          agregados reales (línea base de Fase 4) sobreviven a la purga.
          `AgregadoActor` se borra por su periodo (FK), sin columna propia.

        Devuelve el número de eventos eliminados. El commit/rollback lo hace
        quien llama: es lo que permite que `recargar` sea todo-o-nada (WR-04).
        """
        total = self.session.scalar(
            select(func.count(EventoNearness.id)).where(EventoNearness.es_simulado.is_(True))
        )
        self.session.query(EventoNearness).filter(
            EventoNearness.es_simulado.is_(True)
        ).delete(synchronize_session=False)
        self.session.query(RegistroIngesta).filter(
            RegistroIngesta.fuente == "simulado"
        ).delete(synchronize_session=False)
        periodos_simulados = select(PeriodoAgregado.id).where(
            PeriodoAgregado.fuente == "simulado"
        )
        self.session.query(AgregadoActor).filter(
            AgregadoActor.periodo_id.in_(periodos_simulados)
        ).delete(synchronize_session=False)
        self.session.query(PeriodoAgregado).filter(
            PeriodoAgregado.fuente == "simulado"
        ).delete(synchronize_session=False)
        return int(total or 0)

    def purgar(self) -> int:
        """Borra SOLO los datos simulados (D-11) en su propia transacción.

        Eventos con es_simulado=TRUE y filas de la fuente simulada en registro
        y agregados (WR-02); los datos reales sobreviven. Catálogos y agregados
        se recargan. Con decisiones sobre eventos simulados → 409 (Pitfall 2).
        Devuelve el número de eventos eliminados.
        """
        with cerradura_ingesta:
            try:
                self._guardar_decisiones()
                total = self._purgar_sin_commit()
                self.session.commit()
                return total
            except Exception:
                self.session.rollback()
                raise

    # ---------------------------------------------------------------- recargar
    def recargar(self) -> int:
        """Purga + carga en UNA transacción todo-o-nada (D-11/D-14).

        WR-04: la purga NO hace commit — si la carga falla, el rollback
        restaura los datos simulados tal como estaban (la BD nunca queda vacía).
        """
        with cerradura_ingesta:
            fuente = self.proveedor.nombre()
            try:
                self._guardar_decisiones()  # Pitfall 2: memoria de decisión protegida
                self._purgar_sin_commit()
                total = self._persistir_fuente(fuente)
                self.session.commit()
                sembrar_escenario_demo(self.session)  # D-19/D-20 (Fase 4)
                return total
            except Exception:
                self.session.rollback()
                raise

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


# ------------------------------------------------------------------ escenario demo (D-19/D-20, Fase 4)
def _recomendacion_coherente(session: Session, evento: EventoNearness | None):
    """Primera recomendacion del catalogo coherente con la causa del evento
    (ajuste 4, 26-nov-2026): misma causa_probable_id; si el evento es None, su
    causa es None o no hay recomendacion para esa causa, cae a la primera del
    catalogo. Devuelve None solo si el catalogo esta vacio."""
    from app.models import RecomendacionCatalogo

    if evento is not None and evento.causa_probable_id is not None:
        por_causa = session.scalar(
            select(RecomendacionCatalogo).where(
                RecomendacionCatalogo.causa_probable_id == evento.causa_probable_id
            )
        )
        if por_causa is not None:
            return por_causa
    return session.scalar(select(RecomendacionCatalogo).limit(1))


def sembrar_escenario_demo(session) -> None:
    """Siembra la historia completa del producto tras cada carga (D-19/D-20).

    - UNA intervenci�n ejecutada con fecha real PASADA (FECHA_REAL_DEMO, dentro
      de feb-oct 2026 para que las ventanas 4+4 del comparativo nazcan
      completas) con evidencia foto marcada y proxima revision a +28 dias.
    - UN caso con fecha objetivo pasada SIN ejecucion (queda vencido � las
      tres capas del sketch 007 que la usuaria valido).

    - Ajuste 4 (26-nov-2026): el caso vencido nace con una recomendacion real
      del catalogo coherente con la causa de su evento; el parche de
      idempotencia (antes del retorno temprano por la nota de ejecucion)
      actualiza sin duplicar la decision vencida sin recomendacion en bases
      ya cargadas al recargar.

    IDEMPOTENCIA (Pitfall 6): get-or-create por marca determinista � la nota
    de ejecucion con texto fijo y la decision vencida por su fecha objetivo
    fija; recargar NUNCA duplica ejecuciones ni evidencias. Todo nace
    es_simulado=True (marca de datos simulados). La mejora visible del
    comparativo (menos criticos y PET minimo que sube en la ventana despues,
    D-19) la produce la distribucion del generador sobre la interseccion
    intervenida � el sembrado no altera la carga normal.
    """
    from datetime import date, timedelta
    from pathlib import Path

    from app.config import BACKEND_ROOT, get_settings
    from app.models import Evidencia, Persona, RecomendacionCatalogo
    from app.services.generador import (
        CASO_VENCIDO_DEMO,
        FECHA_REAL_DEMO,
        INTERSECCION_DEMO,
        NOTA_EJECUCION_DEMO,
        NOMBRE_ARCHIVO_FOTO_DEMO,
    )

    # Ajuste 4 (26-nov-2026): parche de idempotencia ANTES del retorno temprano
    # — en bases ya cargadas, la decision vencida sembrada sin recomendacion se
    # actualiza aqui (mismo id, sin duplicar) al recargar. Solo toca decisiones
    # con la marca determinista del sembrado Y recomendacion_id nula
    # (T-261126-01: jamas toca decisiones de usuarios reales).
    vencida_parche = session.scalar(
        select(Decision).where(Decision.texto_final == CASO_VENCIDO_DEMO)
    )
    if vencida_parche is not None and vencida_parche.recomendacion_id is None:
        evento_parche = session.get(EventoNearness, vencida_parche.evento_id)
        rec_parche = _recomendacion_coherente(session, evento_parche)
        if rec_parche is not None:
            vencida_parche.recomendacion_id = rec_parche.id
            session.commit()

    # Marca de idempotencia: la ejecucion demo existe ya (por su nota fija).
    if session.scalar(select(Ejecucion).where(Ejecucion.nota == NOTA_EJECUCION_DEMO)):
        return

    interseccion = session.scalar(
        select(Interseccion).where(Interseccion.nombre == INTERSECCION_DEMO)
    )
    if interseccion is None:
        return  # sin la interseccion ancla no hay escenario (carga atipica)

    responsable = session.scalar(select(Persona).where(Persona.rol == "ejecucion"))
    registrador = session.scalar(select(Persona).where(Persona.rol == "decision"))
    recomendacion = session.scalar(select(RecomendacionCatalogo).limit(1))
    if responsable is None or registrador is None:
        return  # sin catalogo de personas no hay demo (seed del lifespan cubre)

    # --- Intervencion ejecutada (ventanas completas, D-20) ---
    evento_intervenido = session.scalar(
        select(EventoNearness)
        .where(EventoNearness.interseccion_id == interseccion.id)
        .order_by(EventoNearness.fecha_hora.asc())
        .limit(1)
    )
    if evento_intervenido is not None:
        decision = Decision(
            evento_id=evento_intervenido.id,
            version=1,
            estado="seguimiento",  # D-05: con ejecucion registrada
            recomendacion_id=recomendacion.id if recomendacion else None,
            texto_final="Intervencion demo: reduccion de velocidad y pintura de ceja",
            responsable_id=responsable.id,
            registrado_por_id=registrador.id,
            fecha_objetivo=FECHA_REAL_DEMO - timedelta(days=14),
        )
        session.add(decision)
        session.flush()
        ejecucion = Ejecucion(
            decision_id=decision.id,
            responsable_id=responsable.id,
            nota=NOTA_EJECUCION_DEMO,  # MARCA de idempotencia
            fecha_real=FECHA_REAL_DEMO,
            proxima_revision=FECHA_REAL_DEMO + timedelta(days=28),
        )
        session.add(ejecucion)
        session.flush()

        # Foto demo: bytes PNG minimos escritos con nombre FIJO determinista
        # (mismo archivo re-escrito, jamas duplicado) � ruta relativa D-03.
        evidencias_dir = Path(get_settings().evidencias_dir)
        if not evidencias_dir.is_absolute():
            evidencias_dir = BACKEND_ROOT / evidencias_dir
        evidencias_dir.mkdir(parents=True, exist_ok=True)
        (evidencias_dir / NOMBRE_ARCHIVO_FOTO_DEMO).write_bytes(
            b"\x89PNG\r\n\x1a\n" + b"\x00" * 128
        )
        session.add(
            Evidencia(
                ejecucion_id=ejecucion.id,
                ruta=f"evidencias/{NOMBRE_ARCHIVO_FOTO_DEMO}",
                tipo="foto",
                nombre_original=NOMBRE_ARCHIVO_FOTO_DEMO,
            )
        )

    # --- Caso vencido (fecha objetivo pasada SIN ejecucion � sketch 007) ---
    evento_vencido = session.scalar(
        select(EventoNearness)
        .where(EventoNearness.interseccion_id == interseccion.id)
        .order_by(EventoNearness.fecha_hora.desc())
        .limit(1)
    )
    if evento_vencido is not None and evento_vencido.id != (evento_intervenido.id if evento_intervenido else None):
        vencida_existente = session.scalar(
            select(Decision).where(Decision.texto_final == CASO_VENCIDO_DEMO)
        )
        if vencida_existente is None:
            # Ajuste 4 (26-nov-2026): el caso vencido nace con una recomendacion
            # real del catalogo, coherente con la causa de su evento.
            rec_vencido = _recomendacion_coherente(session, evento_vencido)
            session.add(
                Decision(
                    evento_id=evento_vencido.id,
                    version=(
                        session.scalar(
                            select(func.max(Decision.version)).where(
                                Decision.evento_id == evento_vencido.id
                            )
                        )
                        or 0
                    )
                    + 1,
                    estado="en_curso",
                    recomendacion_id=rec_vencido.id if rec_vencido else None,
                    texto_final=CASO_VENCIDO_DEMO,  # MARCA de idempotencia
                    responsable_id=responsable.id,
                    registrado_por_id=registrador.id,
                    fecha_objetivo=date.today() - timedelta(days=10),  # pasada
                )
            )

    session.commit()
