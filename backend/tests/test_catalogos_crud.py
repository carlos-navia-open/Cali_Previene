"""CRUD del catálogo de recomendaciones/causas por el rol administración
(Fase 5, D-04/D-13 de Fase 3).

- Matriz: administración opera; consulta/decisión/operación → 403 en TODA
  mutación (T-5-21, patrón de test_usuarios.py).
- Guard de referencias (T-5-22): causa con recomendaciones → 409;
  recomendación referenciada por una decisión → 409 — la trazabilidad de las
  decisiones queda intacta (prohibición D-04).
- Causa duplicada → 409; causa inexistente en POST recomendaciones → 404;
  exceso de longitud → 422 (Field espeja String(n) — T-5-23).
- Los GET públicos de catalogos.py sirven el catálogo VIVO a los 4 roles sin
  cambios: una recomendación creada por API aparece enseguida.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import hashear_contrasena
from app.models import Persona, Usuario

CONTRASENA = "ContrasenaSegura8"

RECOMENDACION_NUEVA = {
    "causa_probable_id": 0,  # se fija en cada test con la causa sembrada
    "titulo": "Ampliar el tiempo de cruce peatonal",
    "tipo_intervencion": "Señalización",
    "riesgo_que_ataca": "Cruces precipitados de peatones",
    "descripcion": "Aumentar el tiempo del semáforo peatonal en las horas de más tránsito.",
    "responsable_tipico": "Secretaría de Movilidad",
    "plazo_tipico": "Corto plazo",
    "prerrequisitos": "Estudio de tiempos de cruce",
    "requiere_apoyo_externo": False,
}


def _ingresar(cliente: TestClient, usuario: str = "admin", contrasena: str = "CaliPreviene2026"):
    respuesta = cliente.post(
        "/api/auth/login", json={"usuario": usuario, "contrasena": contrasena}
    )
    assert respuesta.status_code == 200, respuesta.text
    return respuesta


@pytest.fixture
def usuarios_varios(sesion_prueba: Session) -> dict:
    """Un usuario por rol (get-or-create — usuario UNIQUE)."""
    creados = {}
    for nombre, usuario, rol in [
        ("Consulta Cinco", "consulta.c", "consulta"),
        ("Decididora Seis", "decididor.d", "decision"),
        ("Operador Cuatro", "operador.c", "operacion"),
    ]:
        persona = sesion_prueba.query(Persona).filter(Persona.nombre == nombre).first()
        if persona is None:
            persona = Persona(nombre=nombre, rol="decision")
            sesion_prueba.add(persona)
            sesion_prueba.flush()
        fila = sesion_prueba.query(Usuario).filter(Usuario.usuario == usuario).first()
        if fila is None:
            fila = Usuario(
                persona_id=persona.id,
                usuario=usuario,
                password_hash=hashear_contrasena(CONTRASENA),
                rol=rol,
                activo=True,
            )
            sesion_prueba.add(fila)
            sesion_prueba.commit()
        creados[rol] = fila
    return creados


@pytest.fixture
def causa_id(sesion_prueba: Session) -> int:
    """El id de la primera causa sembrada por sembrar_catalogos."""
    from sqlalchemy import select

    from app.models import CausaProbable

    return sesion_prueba.scalar(select(CausaProbable.id).order_by(CausaProbable.id))


# ---------------------------------------------------------------- causas
def test_admin_crea_edita_y_elimina_causa(
    cliente_auth_real: TestClient, sesion_prueba: Session
) -> None:
    _ingresar(cliente_auth_real)
    # Crear → 201 y fila en BD.
    respuesta = cliente_auth_real.post(
        "/api/admin/catalogo/causas", json={"nombre": "Distancia entre vehículos corta"}
    )
    assert respuesta.status_code == 201, respuesta.text
    id_causa = respuesta.json()["id"]
    # Editar → 200.
    respuesta = cliente_auth_real.put(
        f"/api/admin/catalogo/causas/{id_causa}", json={"nombre": "Distancia corta"}
    )
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["nombre"] == "Distancia corta"
    # Eliminar (sin recomendaciones) → 204 y desaparece.
    respuesta = cliente_auth_real.delete(f"/api/admin/catalogo/causas/{id_causa}")
    assert respuesta.status_code == 204, respuesta.text
    assert (
        cliente_auth_real.get(f"/api/admin/catalogo/causas/{id_causa}").status_code
        in (404, 405)
    )


def test_causa_duplicada_409(cliente_auth_real: TestClient, causa_id: int) -> None:
    _ingresar(cliente_auth_real)
    # El nombre de la causa sembrada ya existe.
    nombre = cliente_auth_real.get("/api/causas").json()[0]["nombre"]
    respuesta = cliente_auth_real.post("/api/admin/catalogo/causas", json={"nombre": nombre})
    assert respuesta.status_code == 409, respuesta.text


def test_eliminar_causa_con_recomendaciones_409(
    cliente_auth_real: TestClient, causa_id: int
) -> None:
    _ingresar(cliente_auth_real)
    # La causa sembrada tiene recomendaciones del catálogo semilla.
    respuesta = cliente_auth_real.delete(f"/api/admin/catalogo/causas/{causa_id}")
    assert respuesta.status_code == 409, respuesta.text
    assert "recomendaciones" in respuesta.json()["detail"]


# ---------------------------------------------------------------- recomendaciones
def test_admin_crea_edita_y_elimina_recomendacion(
    cliente_auth_real: TestClient, causa_id: int, sesion_prueba: Session
) -> None:
    _ingresar(cliente_auth_real)
    cuerpo = {**RECOMENDACION_NUEVA, "causa_probable_id": causa_id}
    respuesta = cliente_auth_real.post("/api/admin/catalogo/recomendaciones", json=cuerpo)
    assert respuesta.status_code == 201, respuesta.text
    datos = respuesta.json()
    assert datos["causa_nombre"]
    assert datos["titulo"] == cuerpo["titulo"]
    # Editar (sin reasignar la causa) → 200.
    respuesta = cliente_auth_real.put(
        f"/api/admin/catalogo/recomendaciones/{datos['id']}",
        json={**cuerpo, "titulo": "Ampliar el cruce peatonal"},
    )
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["titulo"] == "Ampliar el cruce peatonal"
    # Eliminar (sin decisiones que la referencien) → 204.
    respuesta = cliente_auth_real.delete(
        f"/api/admin/catalogo/recomendaciones/{datos['id']}"
    )
    assert respuesta.status_code == 204, respuesta.text


def test_recomendacion_con_causa_inexistente_404(
    cliente_auth_real: TestClient,
) -> None:
    _ingresar(cliente_auth_real)
    cuerpo = {**RECOMENDACION_NUEVA, "causa_probable_id": 999999}
    respuesta = cliente_auth_real.post("/api/admin/catalogo/recomendaciones", json=cuerpo)
    assert respuesta.status_code == 404, respuesta.text


def test_texto_excesivo_422(cliente_auth_real: TestClient, causa_id: int) -> None:
    _ingresar(cliente_auth_real)
    cuerpo = {**RECOMENDACION_NUEVA, "causa_probable_id": causa_id, "titulo": "x" * 151}
    respuesta = cliente_auth_real.post("/api/admin/catalogo/recomendaciones", json=cuerpo)
    assert respuesta.status_code == 422, respuesta.text


# ---------------------------------------------------------------- matriz de roles
def test_otros_roles_403_en_todas_las_mutaciones(
    cliente_auth_real: TestClient, usuarios_varios, causa_id: int
) -> None:
    cuerpo = {**RECOMENDACION_NUEVA, "causa_probable_id": causa_id}
    for usuario in ("consulta.c", "decididor.d", "operador.c"):
        cliente_auth_real.cookies.clear()
        _ingresar(cliente_auth_real, usuario, CONTRASENA)
        assert (
            cliente_auth_real.post("/api/admin/catalogo/causas", json={"nombre": "X"}).status_code
            == 403
        )
        assert (
            cliente_auth_real.put(
                f"/api/admin/catalogo/causas/{causa_id}", json={"nombre": "X"}
            ).status_code
            == 403
        )
        assert (
            cliente_auth_real.delete(f"/api/admin/catalogo/causas/{causa_id}").status_code
            == 403
        )
        assert (
            cliente_auth_real.post(
                "/api/admin/catalogo/recomendaciones", json=cuerpo
            ).status_code
            == 403
        )
        assert (
            cliente_auth_real.put(
                "/api/admin/catalogo/recomendaciones/1", json=cuerpo
            ).status_code
            == 403
        )
        assert (
            cliente_auth_real.delete(
                "/api/admin/catalogo/recomendaciones/1"
            ).status_code
            == 403
        )


def test_sin_sesion_401(cliente_auth_real: TestClient) -> None:
    assert (
        cliente_auth_real.post(
            "/api/admin/catalogo/causas", json={"nombre": "X"}
        ).status_code
        == 401
    )


# ---------------------------------------------------------------- catálogo vivo
def test_recomendacion_creada_aparece_en_catalogo_publico(
    cliente_auth_real: TestClient, causa_id: int, sesion_prueba: Session
) -> None:
    """El catálogo vivo se sirve por los GET públicos SIN cambios: el detalle
    del evento (GET /api/eventos/{id}?causa_id=X) lista las recomendaciones de
    la causa — una creada por el CRUD aparece enseguida (REC-01)."""
    from datetime import datetime

    from app.models import ActorVial, EventoNearness, Interseccion

    _ingresar(cliente_auth_real)
    cuerpo = {**RECOMENDACION_NUEVA, "causa_probable_id": causa_id}
    creada = cliente_auth_real.post("/api/admin/catalogo/recomendaciones", json=cuerpo).json()

    interseccion = sesion_prueba.query(Interseccion).first()
    if interseccion is None:
        interseccion = Interseccion(nombre="I-Viva")
        sesion_prueba.add(interseccion)
        sesion_prueba.flush()
    actor = sesion_prueba.query(ActorVial).first()
    if actor is None:
        actor = ActorVial(nombre="Peatón", peso_relativo=1.0)
        sesion_prueba.add(actor)
        sesion_prueba.flush()
    evento = EventoNearness(
        interseccion_id=interseccion.id,
        fecha_hora=datetime(2026, 10, 5, 8, 30, 0),
        pet_segundos=0.9,
        actor_principal_id=actor.id,
        es_simulado=True,
        banda="critico",
        fuente="prueba",
    )
    sesion_prueba.add(evento)
    sesion_prueba.commit()

    detalle = cliente_auth_real.get(
        f"/api/eventos/{evento.id}", params={"causa_id": causa_id}
    ).json()
    assert any(fila["id"] == creada["id"] for fila in detalle["recomendaciones"])


def test_recomendacion_referenciada_por_decision_409(
    cliente_auth_real: TestClient, causa_id: int, sesion_prueba: Session
) -> None:
    """Guard de trazabilidad: una decisión que usa la recomendación bloquea su
    borrado (409) — la decisión conserva su recomendación histórica (T-5-22)."""
    from datetime import date, datetime

    from app.models import (
        ActorVial,
        Decision,
        EventoNearness,
        Interseccion,
        Persona,
    )

    _ingresar(cliente_auth_real)
    # Recomendación nueva creada por el CRUD.
    cuerpo = {**RECOMENDACION_NUEVA, "causa_probable_id": causa_id}
    creada = cliente_auth_real.post("/api/admin/catalogo/recomendaciones", json=cuerpo).json()

    # Evento + personas + decisión que la referencia (mínimo viable).
    interseccion = sesion_prueba.query(Interseccion).first()
    if interseccion is None:
        interseccion = Interseccion(nombre="I-Prueba")
        sesion_prueba.add(interseccion)
        sesion_prueba.flush()
    actor = sesion_prueba.query(ActorVial).first()
    if actor is None:
        actor = ActorVial(nombre="Peatón", peso_relativo=1.0)
        sesion_prueba.add(actor)
        sesion_prueba.flush()
    evento = EventoNearness(
        interseccion_id=interseccion.id,
        fecha_hora=datetime(2026, 10, 5, 8, 30, 0),
        pet_segundos=0.9,
        actor_principal_id=actor.id,
        es_simulado=True,
        banda="critico",
        fuente="prueba",
    )
    sesion_prueba.add(evento)
    sesion_prueba.flush()
    responsable = sesion_prueba.query(Persona).first()
    if responsable is None:
        responsable = Persona(nombre="Responsable Prueba", rol="decision")
        sesion_prueba.add(responsable)
        sesion_prueba.flush()
    decision = Decision(
        evento_id=evento.id,
        version=1,
        estado="decidida",
        recomendacion_id=creada["id"],
        responsable_id=responsable.id,
        registrado_por_id=responsable.id,
        fecha_objetivo=date(2026, 12, 1),
    )
    sesion_prueba.add(decision)
    sesion_prueba.commit()

    respuesta = cliente_auth_real.delete(
        f"/api/admin/catalogo/recomendaciones/{creada['id']}"
    )
    assert respuesta.status_code == 409, respuesta.text
    assert "decisiones" in respuesta.json()["detail"]
