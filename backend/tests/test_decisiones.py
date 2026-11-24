"""Pruebas del flujo de decisión: historial append-only v1→v2, anulación por
herencia (C-1), lista consultable con datos resueltos (C-2) y persistencia
(REC-04, D-06..D-09).

Patrón de test_api.py: fixtures `cliente`/`sesion_prueba` de conftest; eventos
y catálogos artesanales por sesión — NO depende del dataset del generador ni
del seed (el seed llega en Task 3 de este plan).
"""
from __future__ import annotations

from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import (
    ActorVial,
    CausaProbable,
    Decision,
    EventoNearness,
    Interseccion,
    Persona,
    RecomendacionCatalogo,
)
from app.schemas.decisiones import DecisionNuevaDTO
from app.services.decisiones import ServicioDecisiones
from app.services.priorizacion import banda_de


# ---------------------------------------------------------------- fixtures artesanales
@pytest.fixture
def catalogo(sesion_prueba: Session) -> dict:
    """Causa + recomendación + personas (decision/ejecucion) artesanales.

    Get-or-create: con el seed activo (lifespan, Task 3) la causa "Semáforo"
    puede existir ya — las pruebas filtran por las filas que crean, no por
    conteos globales.
    """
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
        descripcion="Revisar y ajustar los tiempos del semáforo de la intersección.",
        responsable_tipico="Secretaría de Movilidad",
        plazo_tipico="2 semanas",
        prerrequisitos="Diagnóstico técnico previo",
        requiere_apoyo_externo=False,
    )
    responsable = Persona(nombre="Agente de tránsito Uno", rol="ejecucion")
    registrador = Persona(nombre="Funcionaria de decisión Dos", rol="decision")
    sesion_prueba.add_all([rec, responsable, registrador])
    sesion_prueba.commit()
    return {
        "causa_id": causa.id,
        "recomendacion_id": rec.id,
        "responsable_id": responsable.id,
        "registrado_por_id": registrador.id,
    }


@pytest.fixture
def evento(sesion_prueba: Session) -> int:
    """Evento nearness artesanal en su propia intersección (patrón _ids)."""
    inter = Interseccion(nombre="Carrera 56 - Calle 9")
    actor = ActorVial(nombre="Motocicleta", peso_relativo=1.0)
    sesion_prueba.add_all([inter, actor])
    sesion_prueba.flush()
    ev = EventoNearness(
        interseccion_id=inter.id,
        fecha_hora=datetime(2026, 10, 15, 8, 30),
        pet_segundos=0.8,
        actor_principal_id=actor.id,
        banda=banda_de(0.8),  # D-18 (Fase 4): congelada en la inserción
        fuente="simulado",
    )
    sesion_prueba.add(ev)
    sesion_prueba.commit()
    return ev.id


def _cuerpo_decision(catalogo: dict, **cambios) -> dict:
    """Cuerpo válido por defecto para el POST de decisiones.

    Enmienda D-05 (Fase 4): las decisiones NACEN "en_curso" — crear con
    "decidida"/"seguimiento"/"cerrada" responde 422 (los mueve el flujo).
    """
    cuerpo = {
        "estado": "en_curso",
        "recomendacion_id": catalogo["recomendacion_id"],
        "texto_final": None,
        "responsable_id": catalogo["responsable_id"],
        "registrado_por_id": catalogo["registrado_por_id"],
        "apoyo_externo": None,
        "fecha_objetivo": "2026-11-30",
    }
    cuerpo.update(cambios)
    return cuerpo


# ---------------------------------------------------------------- Test 1: v1
def test_post_crea_decision_v1_con_etiqueta_es_co(
    cliente: TestClient, evento: int, catalogo: dict
) -> None:
    respuesta = cliente.post(
        f"/api/eventos/{evento}/decisiones", json=_cuerpo_decision(catalogo)
    )
    assert respuesta.status_code == 201, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["version"] == 1
    # Enmienda D-05 ("● En curso al registrar"): nace en_curso, no decidida.
    assert cuerpo["estado"] == "en_curso"
    assert cuerpo["estado_etiqueta"] == "En curso"  # etiqueta servida por el backend
    assert cuerpo["evento_id"] == evento
    assert cuerpo["recomendacion_id"] == catalogo["recomendacion_id"]
    assert cuerpo["responsable_id"] == catalogo["responsable_id"]
    assert cuerpo["registrado_por_id"] == catalogo["registrado_por_id"]
    assert cuerpo["fecha_objetivo"] == "2026-11-30"
    assert cuerpo["fecha_registro"]


# ---------------------------------------------------------------- Test 2: v2 sin tocar v1
def test_segundo_post_crea_v2_y_conserva_v1(
    cliente: TestClient, evento: int, catalogo: dict, sesion_prueba: Session
) -> None:
    primera = cliente.post(
        f"/api/eventos/{evento}/decisiones",
        json=_cuerpo_decision(catalogo, recomendacion_id=None, texto_final="Primera decisión"),
    )
    assert primera.status_code == 201, primera.text
    segunda = cliente.post(
        f"/api/eventos/{evento}/decisiones", json=_cuerpo_decision(catalogo)
    )
    assert segunda.status_code == 201, segunda.text
    assert segunda.json()["version"] == 2

    # La BD conserva AMBAS filas (historial append-only, D-07).
    filas = (
        sesion_prueba.query(Decision)
        .filter(Decision.evento_id == evento)
        .order_by(Decision.version)
        .all()
    )
    assert len(filas) == 2
    assert filas[0].texto_final == "Primera decisión"  # v1 intacta
    assert filas[1].recomendacion_id == catalogo["recomendacion_id"]

    # La vigente es la de MAYOR versión (D-07).
    vigente = ServicioDecisiones(sesion_prueba).decision_vigente(evento)
    assert vigente is not None and vigente.version == 2


# ---------------------------------------------------------------- Test 3 (C-1): anulación hereda
def test_anulacion_crea_version_nueva_que_hereda(
    cliente: TestClient, evento: int, catalogo: dict, sesion_prueba: Session
) -> None:
    v1_respuesta = cliente.post(
        f"/api/eventos/{evento}/decisiones",
        json=_cuerpo_decision(catalogo, apoyo_externo="Secretaría de Infraestructura"),
    )
    assert v1_respuesta.status_code == 201, v1_respuesta.text
    v1 = v1_respuesta.json()

    # Anulación: cuerpo SOLO con el estado — sin recomendación, texto ni responsables.
    anulacion = cliente.post(
        f"/api/eventos/{evento}/decisiones", json={"estado": "anulada"}
    )
    assert anulacion.status_code == 201, anulacion.text
    v2 = anulacion.json()
    assert v2["version"] == 2
    assert v2["estado"] == "anulada"
    assert v2["estado_etiqueta"] == "Anulada"
    # HEREDA de la vigente contenido y responsables (C-1).
    assert v2["recomendacion_id"] == v1["recomendacion_id"]
    assert v2["apoyo_externo"] == "Secretaría de Infraestructura"
    assert v2["fecha_objetivo"] == v1["fecha_objetivo"]
    assert v2["responsable_id"] == v1["responsable_id"]
    assert v2["registrado_por_id"] == v1["registrado_por_id"]

    # Ninguna fila previa cambió: conteo crece y v1 conserva sus valores.
    filas = (
        sesion_prueba.query(Decision)
        .filter(Decision.evento_id == evento)
        .order_by(Decision.version)
        .all()
    )
    assert len(filas) == 2
    assert filas[0].estado == "en_curso"  # nacimiento en_curso (enmienda D-05)
    assert filas[0].recomendacion_id == v1["recomendacion_id"]
    assert filas[0].apoyo_externo == "Secretaría de Infraestructura"


# ---------------------------------------------------------------- Test 4 (C-1): anulaciones inválidas → 409
def test_anulacion_invalida_responde_409_operable(
    cliente: TestClient, evento: int, catalogo: dict
) -> None:
    # Anular sin decisión vigente → 409 con mensaje operable.
    sin_vigente = cliente.post(
        f"/api/eventos/{evento}/decisiones", json={"estado": "anulada"}
    )
    assert sin_vigente.status_code == 409
    assert "No hay decisión vigente" in sin_vigente.json()["detail"]

    # Anular cuando la vigente ya está anulada → 409 con mensaje operable.
    primera = cliente.post(
        f"/api/eventos/{evento}/decisiones", json=_cuerpo_decision(catalogo)
    )
    assert primera.status_code == 201, primera.text
    anulada = cliente.post(
        f"/api/eventos/{evento}/decisiones", json={"estado": "anulada"}
    )
    assert anulada.status_code == 201, anulada.text
    de_nuevo = cliente.post(
        f"/api/eventos/{evento}/decisiones", json={"estado": "anulada"}
    )
    assert de_nuevo.status_code == 409
    assert "ya está anulada" in de_nuevo.json()["detail"]


# ---------------------------------------------------------------- Test 5: 404/422 operables
def test_validaciones_de_frontera_404_y_422(
    cliente: TestClient, evento: int, catalogo: dict
) -> None:
    # Estado "decidida" sin recomendacion_id ni texto_final → 422 operable.
    sin_contenido = cliente.post(
        f"/api/eventos/{evento}/decisiones",
        json={
            "estado": "en_curso",
            "responsable_id": catalogo["responsable_id"],
            "registrado_por_id": catalogo["registrado_por_id"],
        },
    )
    assert sin_contenido.status_code == 422

    # Enmienda D-05: crear con estados que solo mueve el flujo → 422 operable
    # ("decidida" queda para filas históricas).
    flujo = cliente.post(
        f"/api/eventos/{evento}/decisiones",
        json={
            "estado": "decidida",
            "recomendacion_id": catalogo["recomendacion_id"],
            "responsable_id": catalogo["responsable_id"],
            "registrado_por_id": catalogo["registrado_por_id"],
        },
    )
    assert flujo.status_code == 422
    assert "En curso" in flujo.json()["detail"][0]["msg"] or "En curso" in str(flujo.json()["detail"])

    # Sin responsable_id → 422 operable (servicio).
    sin_responsable = cliente.post(
        f"/api/eventos/{evento}/decisiones",
        json={
            "estado": "en_curso",
            "recomendacion_id": catalogo["recomendacion_id"],
            "registrado_por_id": catalogo["registrado_por_id"],
        },
    )
    assert sin_responsable.status_code == 422
    assert sin_responsable.json()["detail"]

    # Persona inexistente → 422 operable.
    fantasma = cliente.post(
        f"/api/eventos/{evento}/decisiones",
        json={
            "estado": "en_curso",
            "recomendacion_id": catalogo["recomendacion_id"],
            "responsable_id": 99999,
            "registrado_por_id": catalogo["registrado_por_id"],
        },
    )
    assert fantasma.status_code == 422
    assert fantasma.json()["detail"]

    # Anulación con contenido → 422 (C-1: el payload de anulación no lleva contenido).
    anulada_con_contenido = cliente.post(
        f"/api/eventos/{evento}/decisiones",
        json={"estado": "anulada", "texto_final": "no debería traer texto"},
    )
    assert anulada_con_contenido.status_code == 422

    # Evento inexistente → 404 con detail en español.
    ausente = cliente.post(
        f"/api/eventos/99999/decisiones", json=_cuerpo_decision(catalogo)
    )
    assert ausente.status_code == 404
    assert "no encontrado" in ausente.json()["detail"].lower()


# ---------------------------------------------------------------- Test 6 (C-2): lista con datos resueltos
def test_lista_con_filtros_paginacion_y_datos_resueltos(
    cliente: TestClient, evento: int, catalogo: dict, sesion_prueba: Session
) -> None:
    # Segundo evento en OTRA intersección, sin decisión.
    otra_inter = Interseccion(nombre="Calle 5 - Carrera 80")
    sesion_prueba.add(otra_inter)
    sesion_prueba.flush()
    actor = sesion_prueba.query(ActorVial).first()
    ev2 = EventoNearness(
        interseccion_id=otra_inter.id,
        fecha_hora=datetime(2026, 10, 16, 9, 0),
        pet_segundos=1.5,
        actor_principal_id=actor.id,
        banda=banda_de(1.5),  # D-18 (Fase 4)
        fuente="simulado",
    )
    sesion_prueba.add(ev2)
    sesion_prueba.commit()

    respuesta = cliente.post(
        f"/api/eventos/{evento}/decisiones", json=_cuerpo_decision(catalogo)
    )
    assert respuesta.status_code == 201, respuesta.text

    lista = cliente.get("/api/decisiones")
    assert lista.status_code == 200
    cuerpo = lista.json()
    assert cuerpo["total"] == 1
    assert cuerpo["offset"] == 0 and cuerpo["limit"] == 100
    fila = cuerpo["decisiones"][0]

    # C-2: CADA fila trae los datos resueltos por el backend — el cliente
    # NUNCA resuelve nombres ni fechas del evento (espejo de 03-05).
    for campo in (
        "id", "evento_id", "interseccion_id", "interseccion_nombre",
        "evento_fecha_hora", "recomendacion_id", "recomendacion_titulo",
        "texto_final", "apoyo_externo", "fecha_objetivo", "fecha_registro",
        "responsable_id", "responsable_nombre", "registrado_por_id",
        "registrado_por_nombre", "version", "estado", "estado_etiqueta",
    ):
        assert campo in fila, f"falta el campo resuelto '{campo}'"
    assert fila["evento_id"] == evento
    assert fila["interseccion_nombre"] == "Carrera 56 - Calle 9"
    assert fila["evento_fecha_hora"].startswith("2026-10-15")
    assert fila["recomendacion_titulo"] == "Ajustar el temporizador del semáforo"
    assert fila["responsable_nombre"] == "Agente de tránsito Uno"
    assert fila["registrado_por_nombre"] == "Funcionaria de decisión Dos"
    assert fila["estado_etiqueta"] == "En curso"  # nacimiento en_curso (D-05)

    # Filtro por interseccion_id (vía el JOIN evento→intersección).
    por_inter = cliente.get(
        "/api/decisiones", params={"interseccion_id": fila["interseccion_id"]}
    )
    assert por_inter.json()["total"] == 1
    otra = cliente.get("/api/decisiones", params={"interseccion_id": otra_inter.id})
    assert otra.json()["total"] == 0

    # Filtro por estado.
    anuladas = cliente.get("/api/decisiones", params={"estado": "anulada"})
    assert anuladas.json()["total"] == 0
    en_curso = cliente.get("/api/decisiones", params={"estado": "en_curso"})
    assert en_curso.json()["total"] == 1

    # Filtro por responsable_id.
    por_resp = cliente.get(
        "/api/decisiones", params={"responsable_id": catalogo["responsable_id"]}
    )
    assert por_resp.json()["total"] == 1
    vacio = cliente.get("/api/decisiones", params={"responsable_id": 99999})
    assert vacio.json()["total"] == 0

    # Paginación offset/limit.
    paginada = cliente.get("/api/decisiones", params={"offset": 0, "limit": 1})
    assert paginada.json()["total"] == 1
    assert len(paginada.json()["decisiones"]) == 1
    fuera = cliente.get("/api/decisiones", params={"offset": 5, "limit": 10})
    assert fuera.json()["total"] == 1
    assert fuera.json()["decisiones"] == []


# ---------------------------------------------------------------- Test 7: persistencia (REC-04)
def test_decisiones_persisten_al_reabrir_la_bd(
    cliente: TestClient, evento: int, catalogo: dict, sesion_factory
) -> None:
    respuesta = cliente.post(
        f"/api/eventos/{evento}/decisiones", json=_cuerpo_decision(catalogo)
    )
    assert respuesta.status_code == 201, respuesta.text

    # Sesión NUEVA sobre el mismo engine: las decisiones siguen ahí.
    with sesion_factory() as nueva:
        filas = nueva.query(Decision).filter(Decision.evento_id == evento).all()
        assert len(filas) == 1
        assert filas[0].version == 1
        assert filas[0].estado == "en_curso"  # enmienda D-05


# ---------------------------------------------------------------- Test 8: bordes de versiones
def test_bordes_de_versiones_constraint_real_duplicado_409_y_relance(
    cliente: TestClient,
    evento: int,
    catalogo: dict,
    sesion_prueba: Session,
    sesion_factory,
    monkeypatch,
) -> None:
    # 1. La constraint única (evento_id, version) es REAL: dos filas con la
    #    misma clave por sesión directa lanzan error de integridad.
    filas_duplicadas = [
        Decision(
            evento_id=evento,
            version=1,
            estado="decidida",
            recomendacion_id=catalogo["recomendacion_id"],
            responsable_id=catalogo["responsable_id"],
            registrado_por_id=catalogo["registrado_por_id"],
        ),
        Decision(
            evento_id=evento,
            version=1,
            estado="decidida",
            recomendacion_id=catalogo["recomendacion_id"],
            responsable_id=catalogo["responsable_id"],
            registrado_por_id=catalogo["registrado_por_id"],
        ),
    ]
    sesion_prueba.add_all(filas_duplicadas)
    with pytest.raises(IntegrityError):
        sesion_prueba.commit()
    sesion_prueba.rollback()

    # 2. Con _proxima_version forzada a devolver una versión ya existente, el
    #    registro por la API responde 409 con mensaje operable.
    primera = cliente.post(
        f"/api/eventos/{evento}/decisiones", json=_cuerpo_decision(catalogo)
    )
    assert primera.status_code == 201, primera.text
    monkeypatch.setattr(
        ServicioDecisiones, "_proxima_version", lambda self, evento_id: 1
    )
    duplicada = cliente.post(
        f"/api/eventos/{evento}/decisiones", json=_cuerpo_decision(catalogo)
    )
    assert duplicada.status_code == 409
    assert "Actualice la página" in duplicada.json()["detail"]

    # 3. Un error de integridad con mensaje AJENO a la constraint única se
    #    RELANZA (no se traduce a 409).
    def commit_roto() -> None:
        raise IntegrityError(
            "INSERT INTO decision ...", {}, Exception("FOREIGN KEY constraint failed")
        )

    with sesion_factory() as sesion_rota:
        monkeypatch.setattr(sesion_rota, "commit", commit_roto)
        servicio = ServicioDecisiones(sesion_rota)
        datos = DecisionNuevaDTO(
            recomendacion_id=catalogo["recomendacion_id"],
            responsable_id=catalogo["responsable_id"],
            registrado_por_id=catalogo["registrado_por_id"],
        )
        with pytest.raises(IntegrityError):
            servicio.registrar_decision(evento, datos)
