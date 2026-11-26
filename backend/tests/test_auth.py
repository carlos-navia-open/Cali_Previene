"""Pruebas de autenticación de la Fase 5 (ROLE-01, D-06/D-07/D-09).

Cubren la ruta viva del tracer: login → cookie httpOnly → me → logout, la
expiración DESLIZANTE por inactividad (D-07, Pitfall 3), el mensaje único
anti-enumeración con DUMMY_HASH (Pitfall 4), el cambio de contraseña (D-06,
Pitfall 6) y la ausencia garantizada de password_hash en las respuestas
(T-5-08). Usan `cliente_auth_real` — login REAL por cookie (sin override de
usuario_actual).
"""
from __future__ import annotations

from datetime import datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import (
    DUMMY_HASH,
    MINUTOS_INACTIVIDAD,
    NOMBRE_COOKIE,
    hashear_contrasena,
    verificar_contrasena,
)
from app.models import Persona, Sesion, Usuario

CONTRASENA_INICIAL = "CaliPreviene2026"  # Settings.admin_contrasena_inicial


def _ingresar(cliente: TestClient, usuario: str = "admin", contrasena: str = CONTRASENA_INICIAL):
    return cliente.post(
        "/api/auth/login",
        json={"usuario": usuario, "contrasena": contrasena},
    )


def _crear_usuario(
    sesion: Session,
    nombre: str,
    usuario: str,
    contrasena: str,
    rol: str = "consulta",
    activo: bool = True,
) -> Usuario:
    """Persona + Usuario con hash real de pwdlib (patrón get-or-create)."""
    persona = Persona(nombre=nombre, rol="decision" if rol != "operacion" else "ejecucion")
    sesion.add(persona)
    sesion.flush()
    fila = Usuario(
        persona_id=persona.id,
        usuario=usuario,
        password_hash=hashear_contrasena(contrasena),
        rol=rol,
        activo=activo,
    )
    sesion.add(fila)
    sesion.commit()
    return fila


# ---------------------------------------------------------------- primitivas de hash
def test_hash_argon2id_y_verificacion() -> None:
    """D-09: el hash no es la contraseña y verifica (o niega) en tiempo constante."""
    h = hashear_contrasena("MiContraseñaSegura8")
    assert h != "MiContraseñaSegura8"
    assert h.startswith("$argon2")  # argon2id de pwdlib
    assert verificar_contrasena("MiContraseñaSegura8", h) is True
    assert verificar_contrasena("otra", h) is False


def test_dummy_hash_verifica_contra_su_contrasena_falsa() -> None:
    """Pitfall 4: DUMMY_HASH existe para gastar el tiempo de una verificación
    real cuando el usuario no existe (anti-enumeración)."""
    assert verificar_contrasena("contrasena-falsa-de-relleno", DUMMY_HASH) is True
    assert verificar_contrasena("cualquier-otra", DUMMY_HASH) is False


# ---------------------------------------------------------------- login
def test_login_valido_emite_cookie_httponly_y_datos_sin_hash(
    cliente_auth_real: TestClient,
) -> None:
    respuesta = _ingresar(cliente_auth_real)
    assert respuesta.status_code == 200, respuesta.text
    cuerpo = respuesta.json()
    # Identidad visible para el chip: nombre del catálogo + rol (NUNCA el hash).
    assert cuerpo["nombre"] == "Administrador del sistema"
    assert cuerpo["usuario"] == "admin"
    assert cuerpo["rol"] == "administracion"
    assert "password_hash" not in cuerpo

    # Cookie httpOnly SameSite=Lax con token opaco (T-5-03).
    encabezado = respuesta.headers["set-cookie"]
    assert f"{NOMBRE_COOKIE}=" in encabezado
    assert "httponly" in encabezado.lower()
    assert "samesite=lax" in encabezado.lower()


def test_login_contrasena_mala_401_mensaje_generico(cliente_auth_real: TestClient) -> None:
    respuesta = _ingresar(cliente_auth_real, contrasena="equivocada")
    assert respuesta.status_code == 401
    assert respuesta.json()["detail"] == "Usuario o contraseña incorrectos."


def test_login_usuario_inexistente_mismo_mensaje(cliente_auth_real: TestClient) -> None:
    """Pitfall 4: usuario inexistente responde EXACTAMENTE lo mismo que una
    contraseña mala — jamás se revela si la cuenta existe."""
    respuesta = _ingresar(cliente_auth_real, usuario="no.existe")
    assert respuesta.status_code == 401
    assert respuesta.json()["detail"] == "Usuario o contraseña incorrectos."


def test_login_usuario_inactivo_mismo_mensaje(
    cliente_auth_real: TestClient, sesion_prueba: Session
) -> None:
    """Cuenta desactivada → 401 genérico (revocación, sketch 012)."""
    _crear_usuario(
        sesion_prueba,
        nombre="Funcionaria Desactivada",
        usuario="funcionaria.d",
        contrasena="SuClaveTemporal1",
        rol="consulta",
        activo=False,
    )
    respuesta = _ingresar(cliente_auth_real, usuario="funcionaria.d", contrasena="SuClaveTemporal1")
    assert respuesta.status_code == 401
    assert respuesta.json()["detail"] == "Usuario o contraseña incorrectos."


def test_login_rota_el_token_en_cada_ingreso(
    cliente_auth_real: TestClient, sesion_prueba: Session
) -> None:
    """Pitfall 9: cada login crea una fila Sesion NUEVA (anti-fijación)."""
    primera = _ingresar(cliente_auth_real)
    segunda = _ingresar(cliente_auth_real)
    assert primera.status_code == 200 and segunda.status_code == 200
    tokens = sesion_prueba.query(Sesion).all()
    assert len(tokens) == 2
    assert len({s.token for s in tokens}) == 2


# ---------------------------------------------------------------- me / logout
def test_me_devuelve_identidad_y_sin_sesion_401(cliente_auth_real: TestClient) -> None:
    sin_sesion = cliente_auth_real.get("/api/auth/me")
    assert sin_sesion.status_code == 401
    assert sin_sesion.json()["detail"] == "Debe iniciar sesión."

    assert _ingresar(cliente_auth_real).status_code == 200
    con_sesion = cliente_auth_real.get("/api/auth/me")
    assert con_sesion.status_code == 200
    cuerpo = con_sesion.json()
    assert cuerpo["usuario"] == "admin"
    assert cuerpo["rol"] == "administracion"
    assert "password_hash" not in cuerpo


def test_logout_borra_la_sesion_y_la_segunda_llamada_es_401(
    cliente_auth_real: TestClient,
) -> None:
    assert _ingresar(cliente_auth_real).status_code == 200
    salida = cliente_auth_real.post("/api/auth/logout")
    assert salida.status_code == 200
    assert salida.json()["usuario"] == "admin"

    despues = cliente_auth_real.get("/api/auth/me")
    assert despues.status_code == 401  # la sesión ya no existe
    segunda_salida = cliente_auth_real.post("/api/auth/logout")
    assert segunda_salida.status_code == 401


# ---------------------------------------------------------------- cambio de contraseña
def test_cambiar_contrasena_cierra_el_ciclo_de_la_temporal(
    cliente_auth_real: TestClient,
) -> None:
    """D-06/Pitfall 6: el usuario cambia su contraseña temporal y entra con
    la nueva; la vieja deja de servir."""
    assert _ingresar(cliente_auth_real).status_code == 200
    cambio = cliente_auth_real.post(
        "/api/auth/cambiar-contrasena",
        json={"contrasena_actual": CONTRASENA_INICIAL, "contrasena_nueva": "ClaveNueva2026"},
    )
    assert cambio.status_code == 200, cambio.text
    assert cambio.json()["usuario"] == "admin"

    cliente_auth_real.post("/api/auth/logout")
    vieja = _ingresar(cliente_auth_real, contrasena=CONTRASENA_INICIAL)
    assert vieja.status_code == 401
    nueva = _ingresar(cliente_auth_real, contrasena="ClaveNueva2026")
    assert nueva.status_code == 200


def test_cambiar_contrasena_actual_incorrecta_422(cliente_auth_real: TestClient) -> None:
    """Un error en la contraseña ACTUAL no expulsa la sesión (422, no 401)."""
    assert _ingresar(cliente_auth_real).status_code == 200
    cambio = cliente_auth_real.post(
        "/api/auth/cambiar-contrasena",
        json={"contrasena_actual": "NoEsLaMia", "contrasena_nueva": "ClaveNueva2026"},
    )
    assert cambio.status_code == 422
    assert "actual no es correcta" in cambio.json()["detail"]


def test_cambiar_contrasena_minimo_ocho_caracteres(cliente_auth_real: TestClient) -> None:
    """Política A6: 422 operable con el copy bloqueado del UI-SPEC."""
    assert _ingresar(cliente_auth_real).status_code == 200
    cambio = cliente_auth_real.post(
        "/api/auth/cambiar-contrasena",
        json={"contrasena_actual": CONTRASENA_INICIAL, "contrasena_nueva": "corta"},
    )
    assert cambio.status_code == 422
    detalle = cambio.json()["detail"]
    assert any("al menos 8 caracteres" in str(item) for item in detalle)


# ---------------------------------------------------------------- expiración deslizante
def test_sesion_vencida_por_inactividad_se_borra_y_avisa(
    cliente_auth_real: TestClient, sesion_prueba: Session
) -> None:
    """D-07/Pitfall 3: 31 min SIN usar → 401 con mensaje propio y fila borrada."""
    assert _ingresar(cliente_auth_real).status_code == 200
    fila = sesion_prueba.query(Sesion).one()
    fila.ultima_actividad = datetime.now() - timedelta(minutes=MINUTOS_INACTIVIDAD + 1)
    sesion_prueba.commit()

    respuesta = cliente_auth_real.get("/api/auth/me")
    assert respuesta.status_code == 401
    assert respuesta.json()["detail"] == "Su sesión finalizó por inactividad."
    assert sesion_prueba.query(Sesion).count() == 0  # la fila se borró


def test_sesion_activa_renueva_la_ventana_deslizante(
    cliente_auth_real: TestClient, sesion_prueba: Session
) -> None:
    """D-07: un uso a los 20 min de inactividad renueva la ventana — la
    expiración es desde el ÚLTIMO uso, no desde el login."""
    assert _ingresar(cliente_auth_real).status_code == 200
    fila = sesion_prueba.query(Sesion).one()
    fila.ultima_actividad = datetime.now() - timedelta(minutes=20)
    sesion_prueba.commit()

    respuesta = cliente_auth_real.get("/api/auth/me")
    assert respuesta.status_code == 200

    sesion_prueba.expire_all()
    renovada = sesion_prueba.query(Sesion).one()
    assert datetime.now() - renovada.ultima_actividad < timedelta(minutes=1)


def test_usuario_desactivado_revoca_la_sesion_existente(
    cliente_auth_real: TestClient, sesion_prueba: Session
) -> None:
    """Sketch 012: desactivar una cuenta mata sus sesiones (revocación)."""
    _crear_usuario(
        sesion_prueba,
        nombre="Agente Operativo",
        usuario="agente.o",
        contrasena="ClaveDelAgente1",
        rol="operacion",
    )
    assert _ingresar(cliente_auth_real, usuario="agente.o", contrasena="ClaveDelAgente1").status_code == 200
    assert cliente_auth_real.get("/api/auth/me").status_code == 200

    fila = sesion_prueba.query(Usuario).filter(Usuario.usuario == "agente.o").one()
    fila.activo = False
    sesion_prueba.commit()

    respuesta = cliente_auth_real.get("/api/auth/me")
    assert respuesta.status_code == 401
    assert respuesta.json()["detail"] == "Debe iniciar sesión."


# ---------------------------------------------------------------- frontera 401/403
def test_sin_sesion_los_endpoints_de_sesion_responden_401(cliente_auth_real: TestClient) -> None:
    """La frontera real es la dependencia: sin cookie, la API no abre.

    Alcance de Task 1 (endpoints de sesión); la matriz 401/403 de TODOS los
    routers se verifica parametrizada en test_roles_matriz.py (Task 2).
    """
    assert cliente_auth_real.get("/api/auth/me").status_code == 401
    assert cliente_auth_real.post("/api/auth/logout").status_code == 401
    assert (
        cliente_auth_real.post(
            "/api/auth/cambiar-contrasena",
            json={"contrasena_actual": "x", "contrasena_nueva": "xxxxxxxx"},
        ).status_code
        == 401
    )
