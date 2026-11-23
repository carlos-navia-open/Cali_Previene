"""Seed idempotente de catálogos: causas, recomendaciones y personas (REC-01/REC-02).

Dato de referencia del producto: se siembra en el lifespan y NUNCA se toca en
el ciclo de purga/recarga de la ingesta (D-13: seed de solo lectura; el CRUD
llega en Fase 5). Contenido APROBADO por la usuaria en el checkpoint D-12 del
plan 03-01 (2026-11-22) antes de congelarse en código.

Las constantes de causa con nombre (CAUSE_*) y la tupla CAUSAS_SEMILLA son la
fuente única de verdad: la regla demostrativa del generador (plan 03-02)
importa estas constantes — jamás repite los strings.
"""
from __future__ import annotations

from typing import Final

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CausaProbable, Persona, RecomendacionCatalogo

# ---------------------------------------------------------------- causas (D-11)
CAUSE_SEMAFORO: Final = "Semáforo"
CAUSE_SENALIZACION: Final = "Señalización"
CAUSE_SEPARADOR: Final = "Separador vial"
CAUSE_VELOCIDAD: Final = "Velocidad"
CAUSE_PRIORIDAD: Final = "Prioridad de vía"
CAUSE_ESTADO_VIA: Final = "Estado de la vía"
CAUSE_ILUMINACION: Final = "Iluminación"
CAUSE_VISIBILIDAD: Final = "Visibilidad"

CAUSAS_SEMILLA: Final = (
    CAUSE_SEMAFORO,
    CAUSE_SENALIZACION,
    CAUSE_SEPARADOR,
    CAUSE_VELOCIDAD,
    CAUSE_PRIORIDAD,
    CAUSE_ESTADO_VIA,
    CAUSE_ILUMINACION,
    CAUSE_VISIBILIDAD,
)

# ---------------------------------------------------------------- recomendaciones (REC-02, D-14)
# Cada ítem: los 6 campos de REC-02 organizados por su causa probable (D-11).
RECOMENDACIONES_SEMILLA: Final[dict[str, tuple[dict[str, object], ...]]] = {
    CAUSE_SEMAFORO: (
        {
            "titulo": "Ajustar el temporizador del semáforo",
            "tipo_intervencion": "Ajuste operativo",
            "riesgo_que_ataca": "Cruces con poco tiempo para despejar la vía",
            "descripcion": (
                "Revisar los tiempos del semáforo y ajustarlos para que todos los "
                "actores alcancen a cruzar y despejar la intersección con calma."
            ),
            "responsable_tipico": "Secretaría de Movilidad",
            "plazo_tipico": "2 semanas",
            "prerrequisitos": "Diagnóstico técnico del semáforo",
            "requiere_apoyo_externo": False,
        },
        {
            "titulo": "Fortalecer la fuente de energía del semáforo",
            "tipo_intervencion": "Obra menor",
            "riesgo_que_ataca": "Semáforo apagado por bajones de energía",
            "descripcion": (
                "Dotar al semáforo de respaldo de energía para que no deje de "
                "funcionar durante los bajones de luz."
            ),
            "responsable_tipico": "Secretaría de Movilidad",
            "plazo_tipico": "1 mes",
            "prerrequisitos": "Solicitud a la empresa de energía",
            "requiere_apoyo_externo": True,
        },
        {
            "titulo": "Instalar semáforo peatonal",
            "tipo_intervencion": "Obra",
            "riesgo_que_ataca": "Peatones cruzan sin un tiempo propio para hacerlo",
            "descripcion": (
                "Instalar una luz propia para el cruce de peatones en la "
                "intersección, con su tiempo de cruce garantizado."
            ),
            "responsable_tipico": "Secretaría de Movilidad",
            "plazo_tipico": "3 meses",
            "prerrequisitos": "Estudio de flujo peatonal",
            "requiere_apoyo_externo": False,
        },
    ),
    CAUSE_SENALIZACION: (
        {
            "titulo": "Renovar la señalización vertical",
            "tipo_intervencion": "Mantenimiento",
            "riesgo_que_ataca": "Conductores no reciben la información de la vía",
            "descripcion": (
                "Reemplazar las señales desgastadas o dañadas para que la "
                "información de la vía se lea con claridad."
            ),
            "responsable_tipico": "Secretaría de Movilidad",
            "plazo_tipico": "1 mes",
            "prerrequisitos": "Inventario de señalización dañada",
            "requiere_apoyo_externo": False,
        },
        {
            "titulo": "Repintar la señalización horizontal",
            "tipo_intervencion": "Mantenimiento",
            "riesgo_que_ataca": "Líneas de carril y pasos peatonales borrados",
            "descripcion": (
                "Repintar las líneas del piso, incluidos los pasos peatonales, "
                "para ordenar el cruce de conductores y peatones."
            ),
            "responsable_tipico": "Secretaría de Movilidad",
            "plazo_tipico": "2 semanas",
            "prerrequisitos": "Cierre temporal del carril",
            "requiere_apoyo_externo": False,
        },
    ),
    CAUSE_SEPARADOR: (
        {
            "titulo": "Construir separador físico entre flujos",
            "tipo_intervencion": "Obra",
            "riesgo_que_ataca": "Maniobras de sobrepaso y giros inesperados",
            "descripcion": (
                "Levantar un separador físico que impida los sobremos y ordene "
                "los giros en la intersección."
            ),
            "responsable_tipico": "Secretaría de Infraestructura",
            "plazo_tipico": "3 meses",
            "prerrequisitos": "Diseño vial aprobado",
            "requiere_apoyo_externo": True,
        },
        {
            "titulo": "Delimitar el separador con elementos visibles",
            "tipo_intervencion": "Intervención preventiva",
            "riesgo_que_ataca": "Separador poco visible en la noche o la lluvia",
            "descripcion": (
                "Pintar y señalizar el separador existente con elementos "
                "reflectivos para que se vea desde la distancia."
            ),
            "responsable_tipico": "Secretaría de Movilidad",
            "plazo_tipico": "2 semanas",
            "prerrequisitos": "Ninguno",
            "requiere_apoyo_externo": False,
        },
    ),
    CAUSE_VELOCIDAD: (
        {
            "titulo": "Instalar reductores de velocidad",
            "tipo_intervencion": "Obra",
            "riesgo_que_ataca": "Exceso de velocidad al llegar a la intersección",
            "descripcion": (
                "Construir reductores de velocidad (policías acostados) en los "
                "accesos a la intersección."
            ),
            "responsable_tipico": "Secretaría de Infraestructura",
            "plazo_tipico": "1 mes",
            "prerrequisitos": "Estudio de velocidades",
            "requiere_apoyo_externo": True,
        },
        {
            "titulo": "Realizar operativos de control de velocidad",
            "tipo_intervencion": "Operativo",
            "riesgo_que_ataca": "Conductores que superan la velocidad permitida",
            "descripcion": (
                "Programar controles con agentes de tránsito en las horas de "
                "mayor conflicto para frenar el exceso de velocidad."
            ),
            "responsable_tipico": "Secretaría de Movilidad — agentes de tránsito",
            "plazo_tipico": "Permanente",
            "prerrequisitos": "Ninguno",
            "requiere_apoyo_externo": False,
        },
        {
            "titulo": "Colocar señalización de máxima velocidad",
            "tipo_intervencion": "Señalización",
            "riesgo_que_ataca": "Falta de recordatorio de la velocidad permitida",
            "descripcion": (
                "Instalar señales que recuerden la velocidad máxima permitida "
                "en los accesos a la intersección."
            ),
            "responsable_tipico": "Secretaría de Movilidad",
            "plazo_tipico": "1 semana",
            "prerrequisitos": "Ninguno",
            "requiere_apoyo_externo": False,
        },
    ),
    CAUSE_PRIORIDAD: (
        {
            "titulo": "Instalar señales de PARE o ceda el paso",
            "tipo_intervencion": "Obra menor",
            "riesgo_que_ataca": "Vías que llegan sin regla de prioridad clara",
            "descripcion": (
                "Colocar señales de PARE o ceda el paso para definir quién pasa "
                "primero en la intersección."
            ),
            "responsable_tipico": "Secretaría de Movilidad",
            "plazo_tipico": "2 semanas",
            "prerrequisitos": "Estudio de prioridad de vía",
            "requiere_apoyo_externo": False,
        },
        {
            "titulo": "Reforzar el respeto de la prioridad con operativos",
            "tipo_intervencion": "Operativo",
            "riesgo_que_ataca": "Conductores que no respetan la prioridad de vía",
            "descripcion": (
                "Vigilar con agentes el respeto de la prioridad en las horas "
                "críticas y orientar a los conductores."
            ),
            "responsable_tipico": "Secretaría de Movilidad — agentes de tránsito",
            "plazo_tipico": "Permanente",
            "prerrequisitos": "Ninguno",
            "requiere_apoyo_externo": False,
        },
    ),
    CAUSE_ESTADO_VIA: (
        {
            "titulo": "Reparar baches y huecos",
            "tipo_intervencion": "Obra",
            "riesgo_que_ataca": "Maniobras evasivas sobre la calzada dañada",
            "descripcion": (
                "Reparar los baches y huecos de la calzada para que los "
                "conductores no deban esquivarlos de improviso."
            ),
            "responsable_tipico": "Secretaría de Infraestructura",
            "plazo_tipico": "1 mes",
            "prerrequisitos": "Levantamiento del estado del pavimento",
            "requiere_apoyo_externo": True,
        },
        {
            "titulo": "Drenar y nivelar las zonas de encharcamiento",
            "tipo_intervencion": "Obra menor",
            "riesgo_que_ataca": "Charcos que esconden el estado real del piso",
            "descripcion": (
                "Destapar drenajes y nivelar las zonas donde se acumula agua "
                "para que el cruce sea predecible."
            ),
            "responsable_tipico": "Secretaría de Infraestructura",
            "plazo_tipico": "1 mes",
            "prerrequisitos": "Diagnóstico de drenajes",
            "requiere_apoyo_externo": True,
        },
    ),
    CAUSE_ILUMINACION: (
        {
            "titulo": "Ampliar la iluminación de la intersección",
            "tipo_intervencion": "Obra",
            "riesgo_que_ataca": "Visibilidad insuficiente en la noche",
            "descripcion": (
                "Agregar puntos de luz en la intersección para que conductores "
                "y peatones se vean con claridad en la noche."
            ),
            "responsable_tipico": "Secretaría de Infraestructura",
            "plazo_tipico": "2 meses",
            "prerrequisitos": "Diagnóstico de iluminación",
            "requiere_apoyo_externo": True,
        },
        {
            "titulo": "Reponer luminarias quemadas",
            "tipo_intervencion": "Mantenimiento",
            "riesgo_que_ataca": "Zonas oscuras por luminarias fuera de servicio",
            "descripcion": (
                "Cambiar las luminarias quemadas de la intersección y sus "
                "accesos."
            ),
            "responsable_tipico": "Secretaría de Infraestructura",
            "plazo_tipico": "1 semana",
            "prerrequisitos": "Ninguno",
            "requiere_apoyo_externo": False,
        },
    ),
    CAUSE_VISIBILIDAD: (
        {
            "titulo": "Podar la vegetación que obstruye la vista",
            "tipo_intervencion": "Mantenimiento",
            "riesgo_que_ataca": "Conductores y peatones no se ven entre sí",
            "descripcion": (
                "Podar arboles y maleza que impiden ver la intersección desde "
                "los accesos."
            ),
            "responsable_tipico": "Secretaría de Infraestructura",
            "plazo_tipico": "2 semanas",
            "prerrequisitos": "Ninguno",
            "requiere_apoyo_externo": False,
        },
        {
            "titulo": "Retirar obstáculos de la línea de visión",
            "tipo_intervencion": "Mantenimiento",
            "riesgo_que_ataca": "Elementos que bloquean la línea de visión del cruce",
            "descripcion": (
                "Retirar vallas, avisos u objetos que bloqueen la vista del "
                "cruce para quien se aproxima."
            ),
            "responsable_tipico": "Secretaría de Movilidad",
            "plazo_tipico": "2 semanas",
            "prerrequisitos": "Ninguno",
            "requiere_apoyo_externo": False,
        },
    ),
}

# ---------------------------------------------------------------- personas (D-09)
# Catálogo demostrativo de decisores y ejecutores — sin login en Fase 3 (ADR-0002).
PERSONAS_SEMILLA: Final[tuple[tuple[str, str], ...]] = (
    ("Funcionaria de decisión (demo)", "decision"),
    ("Analista del Observatorio (demo)", "decision"),
    ("Agente de tránsito (demo)", "ejecucion"),
    ("Cuadrilla de señalización (demo)", "ejecucion"),
)


def sembrar_catalogos(session: Session) -> None:
    """Siembra causas, recomendaciones y personas de forma idempotente.

    Get-or-create por nombre (mismo patrón que `_persistir_fuente` de la
    ingesta): reinicios y segundas ejecuciones no duplican filas.
    """
    # 1. Causas probables.
    causas: dict[str, CausaProbable] = {}
    for nombre in CAUSAS_SEMILLA:
        causa = session.scalar(select(CausaProbable).where(CausaProbable.nombre == nombre))
        if causa is None:
            causa = CausaProbable(nombre=nombre)
            session.add(causa)
            session.flush()
        causas[nombre] = causa

    # 2. Recomendaciones del catálogo (get-or-create por causa + título).
    for nombre_causa, items in RECOMENDACIONES_SEMILLA.items():
        causa = causas[nombre_causa]
        for item in items:
            existente = session.scalar(
                select(RecomendacionCatalogo).where(
                    RecomendacionCatalogo.causa_probable_id == causa.id,
                    RecomendacionCatalogo.titulo == item["titulo"],
                )
            )
            if existente is not None:
                continue
            session.add(
                RecomendacionCatalogo(
                    causa_probable_id=causa.id,
                    titulo=str(item["titulo"]),
                    tipo_intervencion=str(item["tipo_intervencion"]),
                    riesgo_que_ataca=str(item["riesgo_que_ataca"]),
                    descripcion=str(item["descripcion"]),
                    responsable_tipico=str(item["responsable_tipico"]),
                    plazo_tipico=str(item["plazo_tipico"]),
                    prerrequisitos=str(item["prerrequisitos"]),
                    requiere_apoyo_externo=bool(item["requiere_apoyo_externo"]),
                )
            )

    # 3. Personas del catálogo (decisores y ejecutores, D-09).
    for nombre, rol in PERSONAS_SEMILLA:
        persona = session.scalar(select(Persona).where(Persona.nombre == nombre))
        if persona is None:
            session.add(Persona(nombre=nombre, rol=rol))

    session.commit()
