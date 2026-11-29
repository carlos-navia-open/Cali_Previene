"""Pruebas del comparativo antes/después (COMP-01/COMP-02; D-12/D-13/D-14, D-18).

Patrón de test_decisiones.py: eventos artesanales por sesión alrededor de una
fecha real fija (2026-08-15), ejecución demo insertada por sesión directa (el
modelo llega de 04-01). El comparativo RECALCULA bandas con los umbrales
vigentes (D-18) — los conteos de las pruebas se escriben asumiendo los
umbrales por defecto 1.0/3.0 o cambiándolos explícitamente.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import (
    ActorVial,
    Decision,
    Ejecucion,
    EventoNearness,
    Interseccion,
    Persona,
    RecomendacionCatalogo,
    CausaProbable,
)
from app.services.parametros import guardar_parametros, sembrar_parametros
from app.services.priorizacion import banda_de
from app.schemas.parametros import ParametrosBandasDTO

FECHA_REAL = date(2026, 8, 15)


@pytest.fixture
def catalogo(sesion_prueba: Session) -> dict:
    """Causa + recomendación + personas mínimas para la decisión del caso.

    Get-or-create de la causa: con el seed activo (lifespan) "Semáforo" puede
    existir ya (patrón de test_decisiones.py)."""
    causa = (
        sesion_prueba.query(CausaProbable).filter(CausaProbable.nombre == "Semáforo").first()
    )
    if causa is None:
        causa = CausaProbable(nombre="Semáforo")
        sesion_prueba.add(causa)
        sesion_prueba.flush()
    rec = RecomendacionCatalogo(
        causa_probable_id=causa.id,
        titulo="Ajustar el temporizador del semáforo",
        tipo_intervencion="Ajuste operativo",
        riesgo_que_ataca="Conflicto por tiempo insuficiente de cruce",
        descripcion="Revisar y ajustar los tiempos del semáforo.",
        responsable_tipico="Secretaría de Movilidad",
        plazo_tipico="2 semanas",
        prerrequisitos="Diagnóstico técnico previo",
        requiere_apoyo_externo=False,
    )
    responsable = Persona(nombre="Agente comparativo", rol="ejecucion")
    registrador = Persona(nombre="Funcionaria comparativo", rol="decision")
    sesion_prueba.add_all([rec, responsable, registrador])
    sesion_prueba.commit()
    return {
        "causa_id": causa.id,
        "recomendacion_id": rec.id,
        "responsable_id": responsable.id,
        "registrado_por_id": registrador.id,
    }


def _insertar_evento(
    sesion: Session, interseccion_id: int, actor_id: int, pet: float, fecha_hora: datetime
) -> int:
    evento = EventoNearness(
        interseccion_id=interseccion_id,
        fecha_hora=fecha_hora,
        pet_segundos=pet,
        actor_principal_id=actor_id,
        banda=banda_de(pet),  # D-18 (Fase 4): congelada en la inserción
        fuente="simulado",
    )
    sesion.add(evento)
    sesion.commit()
    return evento.id


@pytest.fixture
def escenario(sesion_prueba: Session, catalogo: dict) -> dict:
    """Intersección intervenida con eventos en/fuera de las ventanas 4+4 de la
    fecha real 2026-08-15, y el caso con su ejecución (ancla).

    Ventanas: antes [2026-07-18, 2026-08-15) · después [2026-08-15, 2026-09-12).
    Mejora visible (D-19): antes 1 crítico (PET 0,5) — después 0 críticos y
    PET mínimo que sube (1,2).
    """
    inter = Interseccion(nombre="Carrera 56 - Calle 9")
    actor = ActorVial(nombre="Motocicleta", peso_relativo=1.0)
    sesion_prueba.add_all([inter, actor])
    sesion_prueba.flush()

    eventos = {
        "antes_critico": _insertar_evento(sesion_prueba, inter.id, actor.id, 0.5, datetime(2026, 7, 20, 8, 0)),
        "antes_alto": _insertar_evento(sesion_prueba, inter.id, actor.id, 1.5, datetime(2026, 7, 25, 8, 0)),
        "antes_moderado": _insertar_evento(sesion_prueba, inter.id, actor.id, 3.5, datetime(2026, 8, 1, 8, 0)),
        "despues_alto": _insertar_evento(sesion_prueba, inter.id, actor.id, 1.2, datetime(2026, 8, 20, 8, 0)),
        "despues_moderado": _insertar_evento(sesion_prueba, inter.id, actor.id, 4.0, datetime(2026, 9, 1, 8, 0)),
        "fuera_antes": _insertar_evento(sesion_prueba, inter.id, actor.id, 0.2, datetime(2026, 7, 10, 8, 0)),
        "fuera_despues": _insertar_evento(sesion_prueba, inter.id, actor.id, 0.2, datetime(2026, 9, 20, 8, 0)),
    }

    ev = sesion_prueba.get(EventoNearness, eventos["antes_critico"])
    decision = Decision(
        evento_id=ev.id,
        version=1,
        estado="seguimiento",
        recomendacion_id=catalogo["recomendacion_id"],
        responsable_id=catalogo["responsable_id"],
        registrado_por_id=catalogo["registrado_por_id"],
        fecha_objetivo=date(2026, 8, 1),
    )
    sesion_prueba.add(decision)
    sesion_prueba.flush()
    ejecucion = Ejecucion(
        decision_id=decision.id,
        responsable_id=catalogo["responsable_id"],
        nota="Intervención demo del comparativo",
        fecha_real=FECHA_REAL,
        proxima_revision=FECHA_REAL + timedelta(days=28),
    )
    sesion_prueba.add(ejecucion)
    sesion_prueba.commit()
    return {"interseccion_id": inter.id, "eventos": eventos, "ejecucion_id": ejecucion.id}


def test_comparativo_ventanas_conteos_y_pet_minimo(
    cliente: TestClient, escenario: dict
) -> None:
    respuesta = cliente.get(f"/api/comparativos/{escenario['interseccion_id']}")
    assert respuesta.status_code == 200, respuesta.text
    cuerpo = respuesta.json()

    # D-12: las 4 fechas de ventanas declaradas SIEMPRE (sketch 009).
    assert cuerpo["ventana_antes_inicio"] == "2026-07-18"
    assert cuerpo["ventana_antes_fin"] == "2026-08-15"
    assert cuerpo["ventana_despues_inicio"] == "2026-08-15"
    assert cuerpo["ventana_despues_fin"] == "2026-09-12"
    assert cuerpo["fecha_real"] == "2026-08-15"

    # D-14: conteos por banda por lado (recalculados con la vara vigente) y
    # PET mínimo como cifra titular.
    assert cuerpo["conteos_antes"] == {"critico": 1, "alto": 1, "moderado": 1}
    assert cuerpo["conteos_despues"] == {"critico": 0, "alto": 1, "moderado": 1}
    assert cuerpo["pet_minimo_antes"] == 0.5
    assert cuerpo["pet_minimo_despues"] == 1.2

    # Ajuste 3: cifra titular de críticos calculada en el backend (1 antes →
    # 0 después: −100 %).
    assert cuerpo["criticos_antes"] == 1
    assert cuerpo["criticos_despues"] == 0
    assert cuerpo["disminucion_criticos_pct"] == 100.0

    # D-13: la ventana después ya cumple las 4 semanas (fecha real de agosto).
    assert cuerpo["ventana_completa"] is True
    assert cuerpo["dias_restantes"] is None

    # Ventanas semiabiertas: los eventos fuera NO cuentan (0,2 s de jul 10 y
    # sep 20 quedan fuera de [jul 18, sep 12)).
    assert sum(cuerpo["conteos_antes"].values()) == 3
    assert sum(cuerpo["conteos_despues"].values()) == 2


def test_comparativo_ventana_parcial_con_aviso_honesto(
    cliente: TestClient, escenario: dict, catalogo: dict, sesion_prueba: Session
) -> None:
    """D-13: con fecha real reciente, ventana_completa=false, dias_restantes>0
    y los conteos PARCIALES viajan igual — nunca se ocultan."""
    inter = Interseccion(nombre="Calle 5 - Carrera 80")
    actor = sesion_prueba.query(ActorVial).first()
    sesion_prueba.add(inter)
    sesion_prueba.flush()

    fecha_real = date.today() - timedelta(days=5)
    # Antes (completa): un crítico. Después (parcial): un moderado.
    _insertar_evento(sesion_prueba, inter.id, actor.id, 0.8, datetime.combine(fecha_real - timedelta(days=10), datetime.min.time()))
    _insertar_evento(sesion_prueba, inter.id, actor.id, 3.2, datetime.combine(fecha_real + timedelta(days=2), datetime.min.time()))

    ev = sesion_prueba.query(EventoNearness).filter(EventoNearness.interseccion_id == inter.id).first()
    decision = Decision(
        evento_id=ev.id,
        version=1,
        estado="seguimiento",
        recomendacion_id=catalogo["recomendacion_id"],
        responsable_id=catalogo["responsable_id"],
        registrado_por_id=catalogo["registrado_por_id"],
    )
    sesion_prueba.add(decision)
    sesion_prueba.flush()
    sesion_prueba.add(
        Ejecucion(
            decision_id=decision.id,
            responsable_id=catalogo["responsable_id"],
            nota="Intervención reciente",
            fecha_real=fecha_real,
        )
    )
    sesion_prueba.commit()

    respuesta = cliente.get(f"/api/comparativos/{inter.id}")
    assert respuesta.status_code == 200, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["ventana_completa"] is False
    assert cuerpo["dias_restantes"] == 23  # 28 − 5 días transcurridos
    # Los datos parciales viajan igual (D-13).
    assert cuerpo["conteos_despues"] == {"critico": 0, "alto": 0, "moderado": 1}
    assert cuerpo["conteos_antes"] == {"critico": 1, "alto": 0, "moderado": 0}
    # Ajuste 3: el backend NO oculta las cifras aunque la ventana esté parcial
    # — viajan igual (criticos_antes 1 → 0 después: −100 %). El gating de
    # presentación ("Pendiente") vive en el frontend (Comparativo.tsx).
    assert cuerpo["criticos_antes"] == 1
    assert cuerpo["criticos_despues"] == 0
    assert cuerpo["disminucion_criticos_pct"] == 100.0


def test_disminucion_criticos_sin_criticos_antes_es_none(
    cliente: TestClient, catalogo: dict, sesion_prueba: Session
) -> None:
    """Ajuste 3: sin críticos en la ventana antes, el % de disminución NO es
    computable — viaja None (no se inventa 0 ni 100), aunque haya críticos
    después o las ventanas estén completas."""
    inter = Interseccion(nombre="Calle 9 - Carrera 50")
    actor = ActorVial(nombre="Motocicleta", peso_relativo=1.0)
    sesion_prueba.add_all([inter, actor])
    sesion_prueba.flush()

    # Solo eventos alto/moderado en ambas ventanas (ningún crítico).
    _insertar_evento(sesion_prueba, inter.id, actor.id, 1.5, datetime(2026, 8, 1, 8, 0))
    _insertar_evento(sesion_prueba, inter.id, actor.id, 3.5, datetime(2026, 8, 10, 8, 0))
    _insertar_evento(sesion_prueba, inter.id, actor.id, 1.2, datetime(2026, 8, 20, 8, 0))
    _insertar_evento(sesion_prueba, inter.id, actor.id, 4.0, datetime(2026, 9, 1, 8, 0))

    ev = sesion_prueba.query(EventoNearness).filter(EventoNearness.interseccion_id == inter.id).first()
    decision = Decision(
        evento_id=ev.id,
        version=1,
        estado="seguimiento",
        recomendacion_id=catalogo["recomendacion_id"],
        responsable_id=catalogo["responsable_id"],
        registrado_por_id=catalogo["registrado_por_id"],
    )
    sesion_prueba.add(decision)
    sesion_prueba.flush()
    sesion_prueba.add(
        Ejecucion(
            decision_id=decision.id,
            responsable_id=catalogo["responsable_id"],
            nota="Intervención sin críticos previos",
            fecha_real=FECHA_REAL,
        )
    )
    sesion_prueba.commit()

    respuesta = cliente.get(f"/api/comparativos/{inter.id}")
    assert respuesta.status_code == 200, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["criticos_antes"] == 0
    assert cuerpo["criticos_despues"] == 0
    assert cuerpo["disminucion_criticos_pct"] is None


def test_comparativo_recalcula_con_umbrales_vigentes_sin_tocar_pet(
    cliente: TestClient, escenario: dict, sesion_prueba: Session
) -> None:
    """D-18: misma vara para ambas ventanas — cambiar los umbrales cambia los
    conteos del comparativo mientras el PET guardado no cambia."""
    antes = cliente.get(f"/api/comparativos/{escenario['interseccion_id']}").json()
    assert antes["conteos_antes"]["critico"] == 1  # PET 0,5 < 1,0

    # Nueva vara: crítico < 2,0 → el PET 1,5 de la ventana antes pasa a crítico.
    guardar_parametros(sesion_prueba, ParametrosBandasDTO(critico_max=2.0, alto_max=4.0))

    despues = cliente.get(f"/api/comparativos/{escenario['interseccion_id']}").json()
    # Con la vara nueva (crítico < 2, alto < 4): PET 0,5 y 1,5 → críticos;
    # PET 3,5 → alto (ya no moderado). PET mínimo intacto (D-18).
    assert despues["conteos_antes"] == {"critico": 2, "alto": 1, "moderado": 0}
    assert despues["conteos_despues"] == {"critico": 1, "alto": 0, "moderado": 1}
    # El PET guardado NUNCA cambia (D-18) — siguen siendo los mismos eventos.
    assert despues["pet_minimo_antes"] == 0.5
    assert despues["pet_minimo_despues"] == 1.2


def test_comparativo_sin_ejecuciones_404_y_lista_de_intervenciones(
    cliente: TestClient, escenario: dict, sesion_prueba: Session
) -> None:
    # Intersección SIN ejecuciones → 404 operable.
    otra = Interseccion(nombre="Carrera 80 - Calle 2")
    sesion_prueba.add(otra)
    sesion_prueba.commit()
    vacia = cliente.get(f"/api/comparativos/{otra.id}")
    assert vacia.status_code == 404
    assert "no tiene intervenciones ejecutadas" in vacia.json()["detail"]

    # La lista trae las intersecciones intervenidas con su ancla.
    lista = cliente.get("/api/comparativos")
    assert lista.status_code == 200, lista.text
    cuerpo = lista.json()
    assert len(cuerpo) == 1
    assert cuerpo[0]["interseccion_id"] == escenario["interseccion_id"]
    assert cuerpo[0]["interseccion_nombre"] == "Carrera 56 - Calle 9"
    assert cuerpo[0]["fecha_real"] == "2026-08-15"


def test_seed_parametros_idempotente_en_lifespan(cliente: TestClient, sesion_prueba: Session) -> None:
    """El lifespan siembra la fila única (1.0/3.0) y el get-or-create no
    duplica: re-sembrar devuelve la misma fila (COMP-03)."""
    cliente.get("/api/health")  # el lifespan ya corrió con el TestClient
    primera = sembrar_parametros(sesion_prueba)
    segunda = sembrar_parametros(sesion_prueba)
    assert primera.id == segunda.id
    assert (primera.critico_max, primera.alto_max) == (1.0, 3.0)
