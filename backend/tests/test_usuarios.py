"""CRUD de usuarios por el rol administración (Fase 5, D-04/D-05/D-06/D-08).

- Matriz: administración opera; consulta/decisión/operación → 403 (T-5-12).
- Contraseñas ≥8 (422 operable), guardadas SOLO como hash argon2id (D-09);
  las respuestas JAMÁS exponen password_hash (T-5-13).
- Sin borrado físico: solo desactivar/reactivar (D-05, sketch 012).
- Restablecer contraseña temporal y desactivar BORRAN las sesiones activas
  (Pitfall 6: el usuario desactivado no puede seguir operando con su cookie).
- El admin no puede desactivar su propia cuenta (409 — evita bloqueo total,
  T-5-14).
- usuario duplicado / persona ya vinculada → 409; rol inválido → 422.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import hashear_contrasena
from app.models import Persona, Sesion, Usuario

CONTRASENA = "ContrasenaSegura8"

CUERPO_NUEVO = {
    "nombre": "Nueva Funcionaria",
    "usuario": "nueva.f",
    "contrasena": CONTRASENA,
    "rol": "consulta",
}


def _ingresar(cliente: TestClient, usuario: str = "admin", contrasena: str = "CaliPreviene2026"):
    respuesta = cliente.post(
        "/api/auth/login", json={"usuario": usuario, "contrasena": contrasena}
    )
    assert respuesta.status_code == 200, respuesta.text
    return respuesta


@pytest.fixture
def usuarios_varios(sesion_prueba: Session) -> dict:
    """Un usuario por rol (get-or-create — nombre/usuario UNIQUE)."""
    creados = {}
    for nombre, usuario, rol in [
        ("Consulta Cinco", "consulta.c", "consulta"),
        ("Decididora Seis", "decididor.d", "decision"),
        ("Operador Cuatro", "operador.c", "operacion"),
    ]:
        persona = sesion_prueba.query(Persona).filter(Persona.nombre == nombre).first()
        if persona is None:
            persona = Persona(nombre=nombre, rol="decision" if rol != "operacion" else "ejecucion")
            sesion_prueba.add(persona)
            sesion_prueba.flush()
        fila = (
            sesion_prueba.query(Usuario).filter(Usuario.usuario == usuario).first()
        )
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


# ---------------------------------------------------------------- matriz de roles
def test_listar_solo_administracion(cliente_auth_real: TestClient, usuarios_varios) -> None:
    """GET /api/admin/usuarios: 200 admin; otros roles → 403 (T-5-12)."""
    _ingresar(cliente_auth_real)
    respuesta = cliente_auth_real.get("/api/admin/usuarios")
    assert respuesta.status_code == 200
    for usuario in ("consulta.c", "decididor.d", "operador.c"):
        cliente_auth_real.cookies.clear()
        _ingresar(cliente_auth_real, usuario, CONTRASENA)
        assert cliente_auth_real.get("/api/admin/usuarios").status_code == 403


# ---------------------------------------------------------------- creación
def test_crear_usuario_201_y_hash_sin_exponer(
    cliente_auth_real: TestClient, sesion_prueba: Session
) -> None:
    """POST crea Persona + Usuario; la respuesta JAMÁS incluye password_hash
    (T-5-13) y la BD guarda SOLO el hash (D-09)."""
    _ingresar(cliente_auth_real)
    respuesta = cliente_auth_real.post("/api/admin/usuarios", json=CUERPO_NUEVO)
    assert respuesta.status_code == 201, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["usuario"] == "nueva.f"
    assert cuerpo["rol"] == "consulta"
    assert cuerpo["nombre"] == "Nueva Funcionaria"
    assert "password_hash" not in cuerpo
    fila = sesion_prueba.scalars(
        select(Usuario).where(Usuario.usuario == "nueva.f")
    ).one()
    assert fila.password_hash != CONTRASENA
    assert fila.password_hash.startswith("$argon2")


def test_crear_usuario_duplicado_409(cliente_auth_real: TestClient, usuarios_varios) -> None:
    """usuario institucional duplicado → 409 operable."""
    _ingresar(cliente_auth_real)
    cuerpo = {**CUERPO_NUEVO, "usuario": "consulta.c", "nombre": "Otra Persona"}
    respuesta = cliente_auth_real.post("/api/admin/usuarios", json=cuerpo)
    assert respuesta.status_code == 409, respuesta.text


def test_crear_persona_ya_vinculada_409(cliente_auth_real: TestClient, usuarios_varios) -> None:
    """Persona con usuario ya vinculado (persona_id UNIQUE) → 409."""
    _ingresar(cliente_auth_real)
    cuerpo = {**CUERPO_NUEVO, "nombre": "Consulta Cinco", "usuario": "otra.c"}
    respuesta = cliente_auth_real.post("/api/admin/usuarios", json=cuerpo)
    assert respuesta.status_code == 409, respuesta.text


def test_crear_contrasena_corta_422_y_rol_invalido_422(cliente_auth_real: TestClient) -> None:
    """Política de contraseña ≥8 (A6) y rol Literal de 4 valores (D-08)."""
    _ingresar(cliente_auth_real)
    corta = cliente_auth_real.post(
        "/api/admin/usuarios", json={**CUERPO_NUEVO, "contrasena": "corta12"}
    )
    assert corta.status_code == 422
    rol_malo = cliente_auth_real.post(
        "/api/admin/usuarios", json={**CUERPO_NUEVO, "rol": "superadmin"}
    )
    assert rol_malo.status_code == 422


# ---------------------------------------------------------------- edición
def test_editar_usuario_200(cliente_auth_real: TestClient, usuarios_varios) -> None:
    """PUT edita nombre, usuario y rol (un rol por usuario — D-08)."""
    _ingresar(cliente_auth_real)
    consulta = usuarios_varios["consulta"]
    respuesta = cliente_auth_real.put(
        f"/api/admin/usuarios/{consulta.id}",
        json={"nombre": "Consulta Renombrada", "usuario": "consulta.c", "rol": "decision"},
    )
    assert respuesta.status_code == 200, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["nombre"] == "Consulta Renombrada"
    assert cuerpo["rol"] == "decision"
    assert "password_hash" not in cuerpo


# ---------------------------------------------------------------- restablecer (D-06)
def test_restablecer_contrasena_mata_sesiones(
    cliente_auth_real: TestClient, usuarios_varios, sesion_prueba: Session
) -> None:
    """D-06/Pitfall 6: la temporal la entrega el administrador; restablecer
    BORRA las sesiones activas — el usuario reingresa con la temporal."""
    operador = usuarios_varios["operacion"]
    _ingresar(cliente_auth_real)
    respuesta = cliente_auth_real.post(
        f"/api/admin/usuarios/{operador.id}/restablecer",
        json={"contrasena_temporal": "Temporal2026x"},
    )
    assert respuesta.status_code == 200, respuesta.text
    sesion_prueba.expire_all()
    assert (
        sesion_prueba.query(Sesion).filter(Sesion.usuario_id == operador.id).count() == 0
    )
    # La temporal funciona y la vieja no.
    cliente_auth_real.cookies.clear()
    vieja = cliente_auth_real.post(
        "/api/auth/login",
        json={"usuario": "operador.c", "contrasena": CONTRASENA},
    )
    assert vieja.status_code == 401
    temporal = cliente_auth_real.post(
        "/api/auth/login",
        json={"usuario": "operador.c", "contrasena": "Temporal2026x"},
    )
    assert temporal.status_code == 200


def test_restablecer_corto_422(cliente_auth_real: TestClient, usuarios_varios) -> None:
    """La temporal también respeta la política ≥8."""
    _ingresar(cliente_auth_real)
    operador = usuarios_varios["operacion"]
    respuesta = cliente_auth_real.post(
        f"/api/admin/usuarios/{operador.id}/restablecer",
        json={"contrasena_temporal": "corta"},
    )
    assert respuesta.status_code == 422


# ---------------------------------------------------------------- desactivar/reactivar (D-05)
def test_desactivar_mata_sesiones_y_bloquea_login(
    cliente_auth_real: TestClient, usuarios_varios, sesion_prueba: Session
) -> None:
    """Desactivar: sin borrado físico (D-05); mata sus sesiones (revocación);
    el desactivado NO puede ingresar (401); el historial se conserva."""
    operador = usuarios_varios["operacion"]
    _ingresar(cliente_auth_real)
    respuesta = cliente_auth_real.post(f"/api/admin/usuarios/{operador.id}/desactivar")
    assert respuesta.status_code == 200, respuesta.text
    sesion_prueba.expire_all()
    fila = sesion_prueba.get(Usuario, operador.id)
    assert fila.activo is False  # la fila existe (sin borrado)
    assert (
        sesion_prueba.query(Sesion).filter(Sesion.usuario_id == operador.id).count() == 0
    )
    cliente_auth_real.cookies.clear()
    ingreso = cliente_auth_real.post(
        "/api/auth/login",
        json={"usuario": "operador.c", "contrasena": CONTRASENA},
    )
    assert ingreso.status_code == 401


def test_reactivar_restaura_acceso(cliente_auth_real: TestClient, usuarios_varios) -> None:
    """Reactivar restaura el ingreso con la misma contraseña."""
    operador = usuarios_varios["operacion"]
    _ingresar(cliente_auth_real)
    assert (
        cliente_auth_real.post(f"/api/admin/usuarios/{operador.id}/desactivar").status_code
        == 200
    )
    assert (
        cliente_auth_real.post(f"/api/admin/usuarios/{operador.id}/reactivar").status_code
        == 200
    )
    cliente_auth_real.cookies.clear()
    ingreso = cliente_auth_real.post(
        "/api/auth/login",
        json={"usuario": "operador.c", "contrasena": CONTRASENA},
    )
    assert ingreso.status_code == 200


def test_admin_no_se_desactiva_a_si_mismo_409(cliente_auth_real: TestClient, sesion_prueba: Session) -> None:
    """T-5-14: el admin sembrado no puede desactivar su propia cuenta —
    evitar perder el único administrador (409 operable)."""
    _ingresar(cliente_auth_real)
    admin = sesion_prueba.scalars(
        select(Usuario).where(Usuario.usuario == "admin")
    ).one()
    respuesta = cliente_auth_real.post(f"/api/admin/usuarios/{admin.id}/desactivar")
    assert respuesta.status_code == 409, respuesta.text


def test_admin_no_puede_quitarse_el_rol_409(cliente_auth_real: TestClient, sesion_prueba: Session) -> None:
    """WR-2 de 05-REVIEW: el admin no puede quitarse a SÍ MISMO el rol de
    administración por la vía de la edición — con un solo administrador el
    sistema quedaría sin quien gestione usuarios/catálogo/parámetros (el
    mismo riesgo que T-5-14 ya previene por la vía del desactivo)."""
    _ingresar(cliente_auth_real)
    admin = sesion_prueba.scalars(
        select(Usuario).where(Usuario.usuario == "admin")
    ).one()
    respuesta = cliente_auth_real.put(
        f"/api/admin/usuarios/{admin.id}",
        json={
            "nombre": "Administrador del sistema",
            "usuario": "admin",
            "rol": "consulta",
        },
    )
    assert respuesta.status_code == 409, respuesta.text
    sesion_prueba.expire_all()
    fila = sesion_prueba.get(Usuario, admin.id)
    assert fila is not None and fila.rol == "administracion"


# ---------------------------------------------------------------- otros roles → 403
def test_operaciones_solo_administracion(cliente_auth_real: TestClient, usuarios_varios) -> None:
    """Crear/editar/restablecer/desactivar/reactivar → 403 para los otros roles."""
    consulta = usuarios_varios["consulta"]
    for usuario in ("consulta.c", "decididor.d", "operador.c"):
        cliente_auth_real.cookies.clear()
        _ingresar(cliente_auth_real, usuario, CONTRASENA)
        assert (
            cliente_auth_real.post("/api/admin/usuarios", json=CUERPO_NUEVO).status_code
            == 403
        )
        assert (
            cliente_auth_real.put(
                f"/api/admin/usuarios/{consulta.id}",
                json={"nombre": "X", "usuario": "consulta.c", "rol": "consulta"},
            ).status_code
            == 403
        )
        assert (
            cliente_auth_real.post(
                f"/api/admin/usuarios/{consulta.id}/restablecer",
                json={"contrasena_temporal": "Temporal2026x"},
            ).status_code
            == 403
        )
        assert (
            cliente_auth_real.post(
                f"/api/admin/usuarios/{consulta.id}/desactivar"
            ).status_code
            == 403
        )
        assert (
            cliente_auth_real.post(
                f"/api/admin/usuarios/{consulta.id}/reactivar"
            ).status_code
            == 403
        )
