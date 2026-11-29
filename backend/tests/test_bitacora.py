"""Bitácora de descargas y /media autenticado (Fase 5, ROLE-03, D-10).

- GET /media/{ruta} sin sesión → 401 ANTES de resolver la ruta (T-5-09).
- Con sesión → 200 y el archivo se sirve (contrato de URL intacto).
- Path traversal (../) → 404 — guard CR-01 is_relative_to (T-5-10).
- Descargar evidencia INSERTA fila en bitacora_descarga; ver un clip NO (D-10).
- GET /api/admin/bitacora: 200 administración / 403 otros roles, paginada y
  descendente (D-10).
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import BitacoraDescarga

PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"0" * 64


def _ingresar(cliente: TestClient, usuario: str = "admin", contrasena: str = "CaliPreviene2026"):
    respuesta = cliente.post(
        "/api/auth/login", json={"usuario": usuario, "contrasena": contrasena}
    )
    assert respuesta.status_code == 200, respuesta.text
    return respuesta


@pytest.fixture
def clip_demo(sesion_prueba: Session, tmp_path) -> str:
    """Crea un clip de demostración en el árbol estático real del backend
    (backend/static/clips) y borra los creados al terminar — NINGÚN binario
    nuevo permanente en el repo (D-03)."""
    from app.config import BACKEND_ROOT

    carpeta = BACKEND_ROOT / "static" / "clips"
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / "prueba-bitacora.mp4"
    ruta.write_bytes(b"clip-falso-para-pruebas")
    yield "clips/prueba-bitacora.mp4"
    ruta.unlink(missing_ok=True)


@pytest.fixture
def evidencia_servida(sesion_prueba: Session, evidencias_tmp) -> str:
    """Crea una evidencia en la carpeta redirigida por evidencias_tmp."""
    evidencias_tmp.mkdir(parents=True, exist_ok=True)
    destino = evidencias_tmp / "prueba-bitacora.png"
    destino.write_bytes(PNG_BYTES)
    return "evidencias/prueba-bitacora.png"


# ---------------------------------------------------------------- /media autenticado
def test_media_sin_sesion_401(cliente_auth_real: TestClient, clip_demo: str) -> None:
    """T-5-09: sin cookie el árbol estático NO abre — 401 antes de resolver."""
    respuesta = cliente_auth_real.get(f"/media/{clip_demo}")
    assert respuesta.status_code == 401, respuesta.text


def test_media_con_sesion_200(cliente_auth_real: TestClient, clip_demo: str) -> None:
    """Con sesión el archivo se sirve — el contrato de URL /media/... no cambia."""
    _ingresar(cliente_auth_real)
    respuesta = cliente_auth_real.get(f"/media/{clip_demo}")
    assert respuesta.status_code == 200
    assert respuesta.content == b"clip-falso-para-pruebas"


def test_media_path_traversal_404(cliente_auth_real: TestClient) -> None:
    """T-5-10: guard CR-01 — una ruta con ../ que resuelva fuera de la raíz
    estática JAMÁS se sirve (404, no 200 ni 500).

    httpx normaliza `../` en el cliente (la URL llega ya limpia), así que la
    variante real de ataque es la ENCODED: uvicorn hace unquote del path y el
    router recibe '../app/auth.py' — el guard la rechaza con 404. La variante
    plain, si algún proxy la dejara pasar, cae en el catch-all del SPA (200
    HTML, no el archivo) — jamás el contenido del .py."""
    _ingresar(cliente_auth_real)
    # Variante encoded: uvicorn unquotea %2e%2e → el router ve '../app/auth.py'.
    respuesta = cliente_auth_real.get("/media/%2e%2e/app/auth.py")
    assert respuesta.status_code == 404
    assert "python" not in respuesta.text[:200]
    # Variante profundizada: dos niveles arriba.
    respuesta_profunda = cliente_auth_real.get("/media/%2e%2e%2f%2e%2e%2fpyproject.toml")
    assert respuesta_profunda.status_code == 404
    # Variante plain: httpx la normaliza a /app/auth.py → cae fuera de /media
    # (catch-all del SPA o 404 en pruebas sin dist) — JAMÁS el archivo Python.
    respuesta_plain = cliente_auth_real.get("/media/../app/auth.py")
    cuerpo = respuesta_plain.text
    assert "from pwdlib import PasswordHash" not in cuerpo


def test_media_inexistente_con_sesion_404(cliente_auth_real: TestClient) -> None:
    """Con sesión pero ruta inexistente → 404 (no filtra existencia)."""
    _ingresar(cliente_auth_real)
    assert cliente_auth_real.get("/media/clips/no-existe.mp4").status_code == 404


# ---------------------------------------------------------------- bitácora (D-10)
def test_descargar_evidencia_registra_bitacora(
    cliente_auth_real: TestClient, evidencia_servida: str, sesion_prueba: Session
) -> None:
    """D-10: descargar evidencia INSERTA una fila (usuario, acción, ruta)."""
    _ingresar(cliente_auth_real)
    assert (
        sesion_prueba.query(BitacoraDescarga).count() == 0
    )  # estado inicial limpio
    respuesta = cliente_auth_real.get(f"/media/{evidencia_servida}")
    assert respuesta.status_code == 200
    sesion_prueba.expire_all()
    filas = sesion_prueba.query(BitacoraDescarga).all()
    assert len(filas) == 1
    assert filas[0].accion == "evidencia"
    assert filas[0].detalle == evidencia_servida
    assert filas[0].usuario_id is not None


def test_ver_clip_no_registra_bitacora(
    cliente_auth_real: TestClient, clip_demo: str, sesion_prueba: Session
) -> None:
    """D-10: la visualización del video en pantalla NUNCA se registra —
    mínimo dato necesario (Ley 1581 de 2012)."""
    _ingresar(cliente_auth_real)
    assert cliente_auth_real.get(f"/media/{clip_demo}").status_code == 200
    sesion_prueba.expire_all()
    assert sesion_prueba.query(BitacoraDescarga).count() == 0


# ---------------------------------------------------------------- consulta de bitácora
def test_bitacora_solo_administracion(cliente_auth_real: TestClient, evidencia_servida: str) -> None:
    """GET /api/admin/bitacora: 200 administración; otro rol → 403 (D-10)."""
    _ingresar(cliente_auth_real)
    assert cliente_auth_real.get(f"/media/{evidencia_servida}").status_code == 200

    # Otro rol (consulta) → 403.
    from tests.test_roles_matriz import _crear_usuario

    from app.models import Usuario
    from sqlalchemy import select

    consulta = cliente_auth_real.post(
        "/api/auth/login",
        json={"usuario": "consulta.b", "contrasena": "ContrasenaSegura8"},
    )
    if consulta.status_code == 401:
        # El usuario no existe en ESTA BD de prueba: crearlo y reintentar.
        # (test_bitacora usa su propia sesión; el seed trae solo admin.)
        from app.auth import hashear_contrasena
        from app.models import Persona

        persona = Persona(nombre="Consulta Bitácora", rol="decision")
        cliente_auth_real.app.dependency_overrides  # noqa: B018 — solo referencia
        from app import db as db_module

        with db_module.SessionLocal() as sesion:
            sesion.add(persona)
            sesion.flush()
            sesion.add(
                Usuario(
                    persona_id=persona.id,
                    usuario="consulta.b",
                    password_hash=hashear_contrasena("ContrasenaSegura8"),
                    rol="consulta",
                    activo=True,
                )
            )
            sesion.commit()
        consulta = cliente_auth_real.post(
            "/api/auth/login",
            json={"usuario": "consulta.b", "contrasena": "ContrasenaSegura8"},
        )
    assert consulta.status_code == 200
    assert cliente_auth_real.get("/api/admin/bitacora").status_code == 403


def test_bitacora_paginada_descendente(cliente_auth_real: TestClient, evidencias_tmp, sesion_prueba: Session) -> None:
    """La bitácora se consulta paginada (total/offset/limit) y en orden
    descendente por fecha (la más reciente primero)."""
    from datetime import datetime, timedelta

    from app.models import Usuario

    admin = sesion_prueba.query(Usuario).filter(Usuario.usuario == "admin").one()
    ahora = datetime.now()
    for i in range(5):
        sesion_prueba.add(
            BitacoraDescarga(
                usuario_id=admin.id,
                accion="evidencia",
                detalle=f"evidencias/fila-{i}.png",
                fecha_hora=ahora - timedelta(minutes=i),
            )
        )
    sesion_prueba.commit()

    _ingresar(cliente_auth_real)
    respuesta = cliente_auth_real.get("/api/admin/bitacora", params={"limit": 3})
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["total"] == 5
    assert len(cuerpo["filas"]) == 3
    # Descendente: la fila 0 (más reciente) primero.
    assert cuerpo["filas"][0]["detalle"] == "evidencias/fila-0.png"
    assert cuerpo["filas"][0]["usuario"] == "admin"
    assert cuerpo["filas"][0]["accion"] == "evidencia"
    # Página 2.
    pagina2 = cliente_auth_real.get(
        "/api/admin/bitacora", params={"offset": 3, "limit": 3}
    )
    assert len(pagina2.json()["filas"]) == 2
    assert pagina2.json()["filas"][0]["detalle"] == "evidencias/fila-3.png"


def test_bitacora_sin_sesion_401(cliente_auth_real: TestClient) -> None:
    """Sin sesión la bitácora no abre (401 — la frontera es la dependencia)."""
    assert cliente_auth_real.get("/api/admin/bitacora").status_code == 401
