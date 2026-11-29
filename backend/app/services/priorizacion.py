"""Servicio de priorización: cascada PRIOR-01 calculada en el backend.

La cascada (decisión de stack fijada: NUNCA lógica de priorización en el
navegador) ordena cada prioridad — una prioridad es UN evento nearness
concreto (D-01) — por:

1. Actor prioritario primero ("Peatón" del catálogo, decisión del
   2026-11-26 — ajuste 1 de la comparación con la plataforma real; revierte
   el piloto del 16-nov que priorizaba Motocicleta porque los agregados no
   traían peatones).
2. PET ascendente (el casi-accidente más inminente primero).
3. Recurrencia crítica descendente: críticos PET < 1 s de la MISMA
   intersección dentro del periodo (desempate).
4. ID ascendente: clave final de orden TOTAL para paginar sin repetir ni
   saltar filas (contrato de `test_api.py:70-89`).

Periodo (D-09): con `anio`/`mes` el ranking y la recurrencia se acotan al
mes [primer día, primer día siguiente); sin ellos (opcionales) la ventana
cubre TODOS los eventos y la cascada ordena sin acotar periodo — la UI
siempre envía mes, este caso existe para pruebas y consumo directo (Round 2).

Fallos de integridad: si el catálogo no trae el actor prioritario por su
nombre EXACTO se lanza `ActorPrioritarioAusente` — la cascada NUNCA degrada
a solo-PET en silencio (hallazgo HIGH de revisión).
"""
from __future__ import annotations

from datetime import datetime
from typing import Callable

from sqlalchemy import ColumnElement, ScalarSelect, case, func, select
from sqlalchemy.orm import Session, aliased

from app.models import (
    ActorVial,
    CausaProbable,
    Decision,
    ETIQUETAS_ESTADO,
    EventoNearness,
    Ejecucion,
    Evidencia,
    Interseccion,
    Persona,
    RecomendacionCatalogo,
)
from app.schemas.api import (
    FranjaCriticaDTO,
    IndicadoresDTO,
    InterseccionCriticaDTO,
    PaginaPrioridadesDTO,
    PeriodoDTO,
    PrioridadDTO,
)
from app.schemas.decisiones import DecisionDTO, DetalleEventoDTO

# Nombre EXACTO del actor prioritario en el catálogo ActorVial: "Peatón"
# (con tilde), actor sintético que el proveedor simulado agrega por celda
# (providers/simulado_cgm.py, ajuste 1 del 2026-11-26 — memo
# .planning/decisions/2026-11-26-ajustes-comparacion-plataforma-real.md;
# revierte el piloto del 16-nov que priorizaba "Motocicleta"). Resolver un
# nombre inexacto devolvería None y degradaría la cascada en silencio.
ACTOR_PRIORITARIO = "Peatón"

# Fase 4 (D-16/D-17): ÚNICAS constantes de los umbrales de banda — los
# defaults de `banda_de` Y el seed de `sembrar_parametros` (services/
# parametros.py) las importan: una sola fuente del número (hallazgo LOW de
# revisión — sin duplicación latente de umbrales).
CRITICO_MAX_DEFECTO: float = 1.0
ALTO_MAX_DEFECTO: float = 3.0

# Umbral de evento crítico para la recurrencia — re-alias de la constante
# única (D-17): deja de ser una fuente independiente del número.
PET_CRITICO_SEGUNDOS = CRITICO_MAX_DEFECTO

# Denominación institucional de la fuente (D-13): la BD guarda "simulado"
# (providers/simulado_cgm.py); el DTO expone el nombre oficial de la
# plataforma con su marca simulada. Una fuente no simulada se expone tal
# cual, sin marca (hallazgo LOW de revisión — mapeo documentado).
FUENTE_INSTITUCIONAL = "Plataforma central CGM Cali y analítica de tráfico"
FUENTE_SIMULADA = f"{FUENTE_INSTITUCIONAL} (simulada)"

# Limitaciones del piloto que acompañan la explicación (PRIOR-02, D-13).
LIMITACIONES_PILOTO = (
    "Datos de demostración generados a partir de agregados reales; "
    "no sustituyen la operación de la plataforma."
)

# Nombres de mes en es-CO para el selector y la explicación (D-09/D-14).
MESES_ES_CO = (
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
)


def banda_de(pet_segundos: float, critico_max: float = 1.0, alto_max: float = 3.0) -> str:
    """Banda de severidad server-side (D-05/D-06), parametrizada (D-17).

    Umbrales inyectables con defaults compatibles (1.0/3.0) para que la suite
    de Fase 2 siga verde sin tocar sus llamadas: crítico < critico_max, alto
    >= critico_max y < alto_max, moderado >= alto_max con límite superior
    ABIERTO — un PET de 6,2 s también es moderado y ninguna fila queda sin
    clase. La ingesta pasa los umbrales VIGENTES de la BD para congelar la
    banda (D-18) y el comparativo para recalcular ambas ventanas con la misma
    vara (D-18)."""
    if pet_segundos < critico_max:
        return "critico"
    if pet_segundos < alto_max:
        return "alto"
    return "moderado"


def pet_con_coma(pet_segundos: float) -> str:
    """PET con coma decimal y dos decimales (D-14): 0.74 → "0,74"."""
    return f"{pet_segundos:.2f}".replace(".", ",")


def periodo_etiqueta(anio: int, mes: int) -> str:
    """Etiqueta del periodo en es-CO: (2026, 10) → "octubre 2026"."""
    return f"{MESES_ES_CO[mes - 1]} {anio}"


def franja_de_hora(hora: int) -> str:
    """Clasifica una hora (0–23) en su franja con las MISMAS fronteras de
    FRANJAS (mañana 6–12, tarde 12–18, noche 18–6 cruzando medianoche).

    Fuente ÚNICA de las fronteras para Python puro: la regla demostrativa del
    generador (services/generador.py) y el armado del detalle del evento la
    LLAMAN — jamás re-definen la partición (hallazgo de revisión de 03-02).
    Para SQL vive la contraparte FRANJAS (func.extract); sincronía obligatoria
    probada en test_recomendaciones.py::test_franja_de_hora_usa_las_mismas_fronteras_de_franjas.
    """
    if 6 <= hora < 12:
        return "manana"
    if 12 <= hora < 18:
        return "tarde"
    return "noche"


# D-10: franjas horarias del tablero — mañana 6–12 h, tarde 12–18 h,
# noche 18–6 h (cruza medianoche). `func.extract` funciona en SQLite Y
# PostgreSQL (ADR 0001); NUNCA func.strftime (solo SQLite).
FRANJAS: dict[str, Callable[[ColumnElement[int]], ColumnElement[bool]]] = {
    "manana": lambda h: (h >= 6) & (h < 12),
    "tarde": lambda h: (h >= 12) & (h < 18),
    "noche": lambda h: (h >= 18) | (h < 6),
}

# Rango horario contractual de cada franja para el chip (D-11): el backend
# sirve la etiqueta completa; el frontend NO la arma con formato libre.
RANGOS_FRANJA = {
    "manana": "6–12 h",
    "tarde": "12–18 h",
    "noche": "18–6 h",
}

# Orden de desempate final de la franja crítica (documentado: críticos desc
# → volumen total desc → mañana/tarde/noche).
ORDEN_DESEMPATE_FRANJA = ("manana", "tarde", "noche")


class ActorPrioritarioAusente(ValueError):
    """El catálogo ActorVial no trae el actor prioritario vigente ('Peatón').

    Fallo de integridad de catálogo: el router NO la captura — el 500 ruidoso
    es intencional (patrón de `FuenteYaCargada` en services/ingesta.py).
    """


def rango_mes(anio: int, mes: int) -> tuple[datetime, datetime]:
    """Rango semiestricto del mes: [primer día, primer día siguiente)."""
    inicio = datetime(anio, mes, 1)
    if mes == 12:
        fin = datetime(anio + 1, 1, 1)
    else:
        fin = datetime(anio, mes + 1, 1)
    return inicio, fin


class EventoNoEncontrado(LookupError):
    """El evento (o la causa pedida para su detalle) no existe (→ 404)."""


class ServicioPriorizacion:
    """Consulta y ordena las prioridades del tablero con la cascada PRIOR-01."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def _actor_prioritario(self) -> tuple[int, str]:
        """Resuelve ID Y nombre por nombre EXACTO del catálogo en UNA consulta;
        ausencia → error ruidoso. El nombre alimenta el criterio derivado del
        actor real (ajuste 1, 2026-11-26): nada de actores escritos a mano."""
        fila = self.session.execute(
            select(ActorVial.id, ActorVial.nombre).where(ActorVial.nombre == ACTOR_PRIORITARIO)
        ).first()
        if fila is None:
            raise ActorPrioritarioAusente(
                f"El catálogo de actores viales no trae el actor prioritario "
                f"'{ACTOR_PRIORITARIO}'. Verifique que la base de datos esté "
                "correctamente enlazada y cargada."
            )
        return int(fila[0]), str(fila[1])

    def _recurrencia_critica(self, evento_ext, inicio: datetime | None, fin: datetime | None) -> ScalarSelect:
        """Subconsulta correlacionada: críticos PET < 1 s de la intersección de la fila.

        Con periodo, la ventana se acota al mes; sin periodo cubre todos los
        eventos (semántica documentada en el docstring del módulo).
        """
        condiciones = [
            EventoNearness.interseccion_id == evento_ext.interseccion_id,
            # D-18 (Fase 4): la recurrencia cuenta por la banda CONGELADA del
            # evento — coherencia tablero↔ranking con lo que el usuario ve
            # (decisión del planner sobre la pregunta abierta 2 del RESEARCH).
            EventoNearness.banda == "critico",
        ]
        if inicio is not None and fin is not None:
            condiciones.append(EventoNearness.fecha_hora >= inicio)
            condiciones.append(EventoNearness.fecha_hora < fin)
        return (
            select(func.count(EventoNearness.id))
            .where(*condiciones)
            .correlate(evento_ext)
            .scalar_subquery()
        )

    def prioridades(
        self,
        anio: int | None = None,
        mes: int | None = None,
        interseccion_id: int | None = None,
        actor_id: int | None = None,
        franja: str | None = None,
        solo_sin_decision: bool = False,
        offset: int = 0,
        limit: int = 100,
    ) -> PaginaPrioridadesDTO:
        """Lista paginada de prioridades ordenada por la cascada (PRIOR-01).

        Los filtros (D-02) definen qué se ve; el orden interno SIEMPRE es la
        cascada dentro del resultado filtrado. Con `solo_sin_decision=True`
        (D-17) se excluyen las filas con decisión vigente — la condición se
        aplica a filas Y conteo (paginación honesta, hallazgo de revisión).

        Chip de decisión embebido (D-16, Pattern 4): UNA sola consulta por
        página trae también la decisión VIGENTE (max version por evento, LEFT
        JOIN) y el título de su recomendación del catálogo (segundo LEFT
        JOIN) — NUNCA una consulta por fila ni una segunda query para el
        resumen (Pitfall 4).
        """
        id_prioritario, nombre_prioritario = self._actor_prioritario()

        inicio, fin = (None, None)
        if anio is not None and mes is not None:
            inicio, fin = rango_mes(anio, mes)

        evento_ext = aliased(EventoNearness)
        # Rendimiento (hallazgo UAT fase 03, test 13): la subconsulta
        # correlacionada de _recurrencia_critica en el ORDER BY obliga a
        # SQLite a evaluarla por CADA fila del mes antes de aplicar el LIMIT
        # (medido: 11,6 s con 3.082 filas; 18 s sin acotar mes). El mismo
        # valor calculado UNA vez: subconsulta AGRUPADA por intersección +
        # LEFT JOIN — sin fan-out (una fila por intersección) y sin índice
        # compuesto que ayude a la variante correlacionada. Medido tras el
        # cambio: 0,03 s para las mismas 25 filas y el mismo ranking.
        condiciones_rec = [EventoNearness.banda == "critico"]
        if inicio is not None and fin is not None:
            condiciones_rec.append(EventoNearness.fecha_hora >= inicio)
            condiciones_rec.append(EventoNearness.fecha_hora < fin)
        criticos_por_interseccion = (
            select(
                EventoNearness.interseccion_id.label("interseccion_id"),
                func.count(EventoNearness.id).label("criticos"),
            )
            .where(*condiciones_rec)
            .group_by(EventoNearness.interseccion_id)
            .subquery()
        )
        recurrencia = func.coalesce(criticos_por_interseccion.c.criticos, 0)
        es_prioritario = case(
            (evento_ext.actor_principal_id == id_prioritario, 0), else_=1
        )

        # Decisión VIGENTE por evento: max(version) agrupado por evento_id
        # (misma técnica de subconsulta correlacionada de _recurrencia_critica).
        vigente = aliased(Decision)
        recomendacion_vigente = aliased(RecomendacionCatalogo)
        ultima_version = (
            select(func.max(Decision.version))
            .where(Decision.evento_id == evento_ext.id)
            .correlate(evento_ext)
            .scalar_subquery()
        )
        consulta = (
            select(
                evento_ext,
                recurrencia.label("recurrencia_critica"),
                vigente.id,
                vigente.version,
                vigente.estado,
                vigente.texto_final,
                recomendacion_vigente.titulo,
            )
            .select_from(evento_ext)
            .outerjoin(
                criticos_por_interseccion,
                evento_ext.interseccion_id == criticos_por_interseccion.c.interseccion_id,
            )
            .outerjoin(vigente, (vigente.evento_id == evento_ext.id) & (vigente.version == ultima_version))
            .outerjoin(
                recomendacion_vigente,
                vigente.recomendacion_id == recomendacion_vigente.id,
            )
        )
        consulta = self._aplicar_filtros(
            consulta, evento_ext, inicio, fin, interseccion_id, actor_id, franja
        )
        if solo_sin_decision:
            # D-17: solo filas SIN decisión vigente — espejado en el conteo abajo.
            consulta = consulta.where(vigente.id.is_(None))
        consulta = consulta.order_by(
            es_prioritario.asc(),                      # 1) actor prioritario primero
            evento_ext.pet_segundos.asc(),             # 2) PET ascendente
            recurrencia.desc(),                        # 3) recurrencia crítica desc (JOIN agrupado)
            evento_ext.id.asc(),                       # 4) orden total estable
        )

        conteo = select(func.count(evento_ext.id)).select_from(evento_ext)
        conteo = conteo.outerjoin(
            vigente, (vigente.evento_id == evento_ext.id) & (vigente.version == ultima_version)
        )
        conteo = self._aplicar_filtros(
            conteo, evento_ext, inicio, fin, interseccion_id, actor_id, franja
        )
        if solo_sin_decision:
            conteo = conteo.where(vigente.id.is_(None))  # espejo del filtro de filas
        total = int(self.session.scalar(conteo) or 0)
        filas = self.session.execute(consulta.offset(offset).limit(limit)).all()

        periodo = periodo_etiqueta(anio, mes) if anio is not None and mes is not None else ""
        prioridades = []
        for posicion, fila in enumerate(filas):
            (
                evento,
                recurrencia_valor,
                decision_id,
                decision_version,
                decision_estado,
                decision_texto,
                decision_titulo,
            ) = fila
            dto = self._dto(
                evento,
                rank=offset + posicion + 1,
                recurrencia_critica=int(recurrencia_valor or 0),
                id_prioritario=id_prioritario,
                nombre_prioritario=nombre_prioritario,
                periodo=periodo,
            )
            # Chip embebido (D-16): resumen = texto final o título del catálogo.
            dto.estado_decision = decision_estado
            dto.decision_version = decision_version
            dto.decision_resumen = decision_texto or decision_titulo
            prioridades.append(dto)
        return PaginaPrioridadesDTO(
            total=total, offset=offset, limit=limit, prioridades=prioridades
        )

    def _aplicar_filtros(
        self,
        consulta,
        evento_ext,
        inicio: datetime | None,
        fin: datetime | None,
        interseccion_id: int | None,
        actor_id: int | None,
        franja: str | None,
    ):
        """Filtros compartidos por la lista y los indicadores (Pitfall 8):
        mes semiabierto, intersección, actor (principal o secundario) y franja
        horaria. Mismo conjunto filtrado para ambos endpoints (D-02/D-11)."""
        if inicio is not None and fin is not None:
            consulta = consulta.where(
                evento_ext.fecha_hora >= inicio, evento_ext.fecha_hora < fin
            )
        if interseccion_id is not None:
            consulta = consulta.where(evento_ext.interseccion_id == interseccion_id)
        if actor_id is not None:
            consulta = consulta.where(
                (evento_ext.actor_principal_id == actor_id)
                | (evento_ext.actor_secundario_id == actor_id)
            )
        if franja is not None:
            hora = func.extract("hour", evento_ext.fecha_hora)
            consulta = consulta.where(FRANJAS[franja](hora))
        return consulta

    def periodos(self) -> list[PeriodoDTO]:
        """Meses con eventos, orden descendente (D-09/Pitfall 11): el frontend
        inicializa el selector en el primero — el más reciente con datos."""
        anio = func.extract("year", EventoNearness.fecha_hora)
        mes = func.extract("month", EventoNearness.fecha_hora)
        filas = self.session.execute(
            select(anio, mes).distinct().order_by(anio.desc(), mes.desc())
        ).all()
        return [
            PeriodoDTO(
                anio=int(anio_valor),
                mes=int(mes_valor),
                etiqueta=periodo_etiqueta(int(anio_valor), int(mes_valor)),
            )
            for anio_valor, mes_valor in filas
        ]

    def indicadores(
        self,
        anio: int | None = None,
        mes: int | None = None,
        interseccion_id: int | None = None,
        actor_id: int | None = None,
        franja: str | None = None,
    ) -> IndicadoresDTO:
        """Los cuatro indicadores del mes (D-16) bajo los MISMOS filtros de la
        lista (Pitfall 8). Sin datos → null, nunca un cero engañoso (D-12)."""
        inicio, fin = (None, None)
        if anio is not None and mes is not None:
            inicio, fin = rango_mes(anio, mes)

        def _conjunto_filtrado():
            consulta = select(EventoNearness)
            return self._aplicar_filtros(
                consulta, EventoNearness, inicio, fin, interseccion_id, actor_id, franja
            )

        base = _conjunto_filtrado().subquery()
        evento = aliased(EventoNearness, base)

        total = int(self.session.scalar(select(func.count(evento.id))) or 0)
        if total == 0:
            # Periodo/filtro sin datos: medidas null, no ceros (D-12).
            return IndicadoresDTO()

        # Ajuste 2 (2026-11-26): la cifra cuenta la banda CONGELADA (columna
        # banda, D-18) — mismo criterio que el ranking y el detalle del evento;
        # cambiar el umbral en Administración ya no diverge las dos cifras.
        criticos = int(
            self.session.scalar(
                select(func.count(evento.id)).where(evento.banda == "critico")
            )
            or 0
        )
        pet_minimo = self.session.scalar(select(func.min(evento.pet_segundos)))

        # Intersección más crítica: agrupar críticos por intersección,
        # desempate cantidad desc → nombre asc (orden reproducible). Ajuste 2
        # (2026-11-26): mismo criterio de banda congelada que el conteo global.
        fila_critica = self.session.execute(
            select(Interseccion.id, Interseccion.nombre, func.count(evento.id).label("criticos"))
            .join(evento, evento.interseccion_id == Interseccion.id)
            .where(evento.banda == "critico")
            .group_by(Interseccion.id, Interseccion.nombre)
            .order_by(func.count(evento.id).desc(), Interseccion.nombre.asc())
            .limit(1)
        ).first()

        # Actor prioritario VIGENTE (hoy Peatón, ajuste 1 del 2026-11-26) como
        # principal O secundario (el evento "participa" el actor prioritario);
        # id resuelto por el MISMO mecanismo del servicio, sin fallback
        # silencioso (hallazgo de revisión). El campo del DTO sigue llamándose
        # eventos_con_motociclista (contrato de API intacto): el rótulo visible
        # cambia en el frontend.
        id_prioritario, _nombre_prioritario = self._actor_prioritario()
        con_moto = int(
            self.session.scalar(
                select(func.count(evento.id)).where(
                    (evento.actor_principal_id == id_prioritario)
                    | (evento.actor_secundario_id == id_prioritario)
                )
            )
            or 0
        )

        return IndicadoresDTO(
            eventos_criticos=criticos,
            pet_minimo=float(pet_minimo) if pet_minimo is not None else None,
            interseccion_mas_critica=(
                InterseccionCriticaDTO(id=fila_critica[0], nombre=fila_critica[1], criticos=int(fila_critica[2]))
                if fila_critica is not None
                else None
            ),
            eventos_con_motociclista=con_moto,
            franja_critica=self._franja_critica(inicio, fin, interseccion_id, actor_id, franja),
        )

    def _franja_critica(
        self,
        inicio: datetime | None,
        fin: datetime | None,
        interseccion_id: int | None,
        actor_id: int | None,
        franja: str | None,
    ) -> FranjaCriticaDTO | None:
        """Franja con más críticos (D-11): desempate críticos desc → volumen
        total desc → orden fijo mañana/tarde/noche. Si ya hay filtro de franja
        activo, la franja crítica se calcula sobre el resto del día (sin
        auto-referenciarse)."""
        conteos: dict[str, tuple[int, int]] = {}
        for nombre_franja, condicion in FRANJAS.items():
            consulta = select(EventoNearness)
            consulta = self._aplicar_filtros(
                consulta, EventoNearness, inicio, fin, interseccion_id, actor_id, None
            )
            hora = func.extract("hour", EventoNearness.fecha_hora)
            consulta = consulta.where(condicion(hora))
            total_franja = int(self.session.scalar(select(func.count()).select_from(consulta.subquery())) or 0)
            criticos_franja = int(
                self.session.scalar(
                    select(func.count()).select_from(
                        consulta.where(EventoNearness.pet_segundos < PET_CRITICO_SEGUNDOS).subquery()
                    )
                )
                or 0
            )
            if total_franja > 0:
                conteos[nombre_franja] = (criticos_franja, total_franja)

        if not conteos:
            return None
        if franja is not None and franja in conteos:
            del conteos[franja]
            if not conteos:
                # Solo hay datos en la franja ya filtrada: sin franja crítica
                # alternativa que mostrar.
                return None

        mejor = max(
            conteos.items(),
            key=lambda item: (item[1][0], item[1][1], -ORDEN_DESEMPATE_FRANJA.index(item[0])),
        )
        return FranjaCriticaDTO(franja=mejor[0], rango=RANGOS_FRANJA[mejor[0]])

    def _dto(
        self,
        evento: EventoNearness,
        rank: int,
        recurrencia_critica: int,
        id_prioritario: int,
        periodo: str,
        nombre_prioritario: str = "",
    ) -> PrioridadDTO:
        """Fila del tablero con su explicación auditable (PRIOR-02, D-13).

        ENMIENDA D-13 2026-11-20 (G-02-16, UAT): el criterio es la mini-frase
        contractual corta "Prioritario: {actor} · PET {pet} s" — la
        recurrencia se muestra como número aparte en el panel y el periodo ya
        está en la fila; fuente y limitaciones siguen en el DTO para el aviso
        único al pie del tablero (sin pérdida de auditabilidad).
        """
        es_prioritario = evento.actor_principal_id == id_prioritario
        # Ajuste 1 (2026-11-26): el criterio se DERIVA del nombre real del
        # actor prioritario resuelto del catálogo ("Prioritario: peatón ·
        # PET 0,74 s") — nada de actores del piloto anterior escritos a mano.
        actor_texto = (
            (nombre_prioritario or ACTOR_PRIORITARIO).lower()
            if es_prioritario
            else "otro actor vial"
        )
        criterio = f"Prioritario: {actor_texto} · PET {pet_con_coma(evento.pet_segundos)} s"
        return PrioridadDTO(
            id=evento.id,
            rank=rank,
            pet_segundos=evento.pet_segundos,
            # D-18: la pill/tarjeta muestran la banda con que fue clasificado
            # (columna congelada) — no una re-derivación en caliente.
            banda=evento.banda,
            interseccion_id=evento.interseccion_id,
            actor_principal_id=evento.actor_principal_id,
            actor_secundario_id=evento.actor_secundario_id,
            es_actor_prioritario=es_prioritario,
            recurrencia_critica=recurrencia_critica,
            fecha_hora=evento.fecha_hora,
            es_simulado=evento.es_simulado,
            video_url=evento.video_url,
            fuente=FUENTE_SIMULADA if evento.es_simulado else evento.fuente,
            periodo=periodo,
            criterio=criterio,
            limitaciones=LIMITACIONES_PILOTO if evento.es_simulado else "",
        )

    # ------------------------------------------------------------------ detalle del evento
    def detalle_evento(self, evento_id: int, causa_id: int | None = None) -> "DetalleEventoDTO":
        """Arma el DetalleEventoDTO de la pantalla /evento/:id (D-02/D-04).

        - Franja calculada LLAMANDO a `franja_de_hora` (mismas fronteras de
          FRANJAS — jamás una partición local; iteración 2 del checker).
        - interseccion_nombre y nombres de actores resueltos con JOIN a
          catálogos (patrón C-2 de DecisionListaDTO).
        - Recomendaciones filtradas EN EL BACKEND por la causa pedida
          (`causa_id`) o, por defecto, por la causa sugerida del evento (D-11
          — decisión de stack: nunca lógica de negocio en el navegador).
        - Causa inexistente o evento inexistente → EventoNoEncontrado (404).
        """
        from app.schemas.decisiones import (  # import perezoso: evita ciclo con schemas
            CausaDTO,
            DetalleEventoDTO,
            RecomendacionDTO,
        )
        from app.schemas.ejecucion import (  # perezoso: mismo motivo
            EjecucionDetalleDTO,
            EvidenciaDTO,
        )

        fila = self.session.execute(
            select(EventoNearness, Interseccion, ActorVial)
            .join(Interseccion, EventoNearness.interseccion_id == Interseccion.id)
            .join(ActorVial, EventoNearness.actor_principal_id == ActorVial.id)
            .where(EventoNearness.id == evento_id)
        ).first()
        if fila is None:
            raise EventoNoEncontrado("Evento no encontrado")
        evento, interseccion, actor_principal = fila

        actor_secundario = None
        if evento.actor_secundario_id is not None:
            actor_secundario = self.session.get(ActorVial, evento.actor_secundario_id)

        causa_sugerida = None
        if evento.causa_probable_id is not None:
            causa_fila = self.session.get(CausaProbable, evento.causa_probable_id)
            if causa_fila is not None:
                causa_sugerida = CausaDTO.model_validate(causa_fila)

        # Causa pedida (cambio de causa en pantalla) o la sugerida por defecto.
        causa_para_recomendaciones = causa_sugerida
        if causa_id is not None:
            causa_pedida = self.session.get(CausaProbable, causa_id)
            if causa_pedida is None:
                raise EventoNoEncontrado("La causa pedida no existe en el catálogo.")
            causa_para_recomendaciones = CausaDTO.model_validate(causa_pedida)

        recomendaciones = []
        if causa_para_recomendaciones is not None:
            recomendaciones = [
                RecomendacionDTO.model_validate(rec)
                for rec in self.session.scalars(
                    select(RecomendacionCatalogo)
                    .where(RecomendacionCatalogo.causa_probable_id == causa_para_recomendaciones.id)
                    .order_by(RecomendacionCatalogo.id)
                ).all()
            ]

        # Historial del evento ordenado por versión (D-07).
        decisiones_historial = self.session.scalars(
            select(Decision)
            .where(Decision.evento_id == evento_id)
            .order_by(Decision.version)
        ).all()

        # D-05 (Fase 4): ejecución vigente del caso — la ÚLTIMA de la decisión
        # VIGENTE, con evidencias y URLs servidas (bloque de evidencia del
        # cierre del UI-SPEC). None mientras el caso no tenga ejecución.
        ejecucion_dto = None
        vigente = next(
            (d for d in decisiones_historial if d.version == max(x.version for x in decisiones_historial)),
            None,
        ) if decisiones_historial else None
        if vigente is not None:
            ultima = self.session.scalar(
                select(Ejecucion)
                .where(Ejecucion.decision_id == vigente.id)
                .order_by(Ejecucion.id.desc())
                .limit(1)
            )
            if ultima is not None:
                evidencias = self.session.scalars(
                    select(Evidencia)
                    .where(Evidencia.ejecucion_id == ultima.id)
                    .order_by(Evidencia.id)
                ).all()
                responsable = self.session.get(Persona, ultima.responsable_id)
                ejecucion_dto = EjecucionDetalleDTO(
                    id=ultima.id,
                    decision_id=ultima.decision_id,
                    nota=ultima.nota,
                    fecha_real=ultima.fecha_real,
                    proxima_revision=ultima.proxima_revision,
                    responsable_id=ultima.responsable_id,
                    responsable_nombre=responsable.nombre if responsable else "",
                    evidencias=[
                        EvidenciaDTO(
                            id=evidencia.id,
                            ruta=evidencia.ruta,
                            # Patrón video_url: el cliente solo muestra la URL.
                            url_servida=f"/media/{evidencia.ruta}",
                            tipo=evidencia.tipo,
                            nombre_original=evidencia.nombre_original,
                        )
                        for evidencia in evidencias
                    ],
                )

        # IN-04: títulos de las recomendaciones del historial resueltos en UNA
        # consulta (C-2 — el cliente nunca resuelve nada).
        ids_recomendaciones = {
            d.recomendacion_id for d in decisiones_historial if d.recomendacion_id is not None
        }
        titulos_recomendaciones: dict[int, str] = {}
        if ids_recomendaciones:
            titulos_recomendaciones = {
                rec.id: rec.titulo
                for rec in self.session.scalars(
                    select(RecomendacionCatalogo).where(
                        RecomendacionCatalogo.id.in_(ids_recomendaciones)
                    )
                ).all()
            }

        # Hallazgo UAT fase 03 (test 11, minor): a cargo de quién está cada
        # versión — nombres de responsables resueltos en UNA consulta (C-2).
        ids_responsables = {d.responsable_id for d in decisiones_historial}
        nombres_responsables: dict[int, str] = {}
        if ids_responsables:
            nombres_responsables = {
                p.id: p.nombre
                for p in self.session.scalars(
                    select(Persona).where(Persona.id.in_(ids_responsables))
                ).all()
            }

        # Explicación repetible (D-04): mismas piezas del tablero (PRIOR-02).
        # Ajuste 1 (2026-11-26): el criterio prioritario usa el nombre REAL del
        # actor principal que el JOIN ya trae ("Prioritario: peatón · PET … s")
        # — derivado del catálogo, no escrito a mano.
        anio, mes = evento.fecha_hora.year, evento.fecha_hora.month
        criterio = (
            f"Prioritario: {actor_principal.nombre.lower()} · PET {pet_con_coma(evento.pet_segundos)} s"
            if evento.actor_principal_id == self._actor_prioritario()[0]
            else f"Otro actor vial · PET {pet_con_coma(evento.pet_segundos)} s"
        )
        # Recurrencia crítica de la intersección del evento acotada al mes del
        # evento — misma vara y mismo alcance que la fila del tablero con
        # filtro de mes (Ajuste 2, 2026-11-26).
        # BUG (hallazgo durante los fixes de UAT fase 03): envolver la
        # subconsulta correlacionada en select() SIN FROM externo rompe la
        # correlación — SQLite la evalúa como producto cruzado de la tabla
        # consigo misma (medido: 10.917.765 = suma de críticos² por
        # intersección; el valor real de la intersección 4 es 696). La
        # correlación exige un FROM externo real: select(ea.id, sub) con
        # WHERE ea.id == evento_id (verificado: 696, coherente con el tablero).
        evento_alias = aliased(EventoNearness)
        fila_rec = self.session.execute(
            select(
                evento_alias.id,
                self._recurrencia_critica(
                    evento_alias, *rango_mes(evento.fecha_hora.year, evento.fecha_hora.month)
                ),
            ).where(evento_alias.id == evento.id)
        ).first()
        # La columna de la subconsulta es la SEGUNDA de la fila (la primera es
        # el id del FROM externo — .scalar() tomaría el id).
        recurrencia = int(fila_rec[1]) if fila_rec is not None else 0

        return DetalleEventoDTO(
            id=evento.id,
            interseccion_id=evento.interseccion_id,
            interseccion_nombre=interseccion.nombre,
            fecha_hora=evento.fecha_hora,
            franja=franja_de_hora(evento.fecha_hora.hour),
            pet_segundos=evento.pet_segundos,
            actor_principal_id=evento.actor_principal_id,
            actor_principal_nombre=actor_principal.nombre,
            actor_secundario_id=evento.actor_secundario_id,
            actor_secundario_nombre=actor_secundario.nombre if actor_secundario else None,
            es_simulado=evento.es_simulado,
            video_url=evento.video_url,
            fuente=FUENTE_SIMULADA if evento.es_simulado else evento.fuente,
            banda=banda_de(evento.pet_segundos),
            criterio=criterio,
            recurrencia_critica=recurrencia,
            periodo=periodo_etiqueta(anio, mes),
            limitaciones=LIMITACIONES_PILOTO if evento.es_simulado else "",
            causa_sugerida=causa_sugerida,
            recomendaciones=recomendaciones,
            ejecucion=ejecucion_dto,
            decisiones=[
                DecisionDTO(
                    id=d.id,
                    evento_id=d.evento_id,
                    version=d.version,
                    estado=d.estado,
                    estado_etiqueta=ETIQUETAS_ESTADO.get(d.estado, d.estado),
                    recomendacion_id=d.recomendacion_id,
                    recomendacion_titulo=titulos_recomendaciones.get(d.recomendacion_id),
                    texto_final=d.texto_final,
                    responsable_id=d.responsable_id,
                    registrado_por_id=d.registrado_por_id,
                    responsable_nombre=nombres_responsables.get(d.responsable_id),
                    apoyo_externo=d.apoyo_externo,
                    fecha_objetivo=d.fecha_objetivo,
                    fecha_registro=d.fecha_registro,
                )
                for d in decisiones_historial
            ],
        )
