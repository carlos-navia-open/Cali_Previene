"""Autenticación y autorización transversal (Fase 5, ROLE-01/ROLE-03, D-07..D-09).

Módulo de infraestructura al estilo de `app/db.py`: constantes, primitivas de
hash y las DOS dependencias FastAPI que hacen cumplir la seguridad:

- `usuario_actual`: resuelve el Usuario desde la cookie de sesión y aplica la
  expiración DESLIZANTE por inactividad (D-07 — la ventana se mide desde el
  ÚLTIMO uso, Pitfall 3 de 05-RESEARCH).
- `require_rol(*roles)`: fábrica de dependencias de autorización — 401 sin
  sesión, 403 con sesión pero rol insuficiente (Pitfall 2).

El hash es argon2id con `pwdlib` (`PasswordHash.recommended()`) — la librería
de los documentos oficiales de FastAPI; nunca MD5/SHA caseros. El patrón
DUMMY_HASH (verificar contra un hash de una contraseña falsa cuando el
usuario no existe) evita la enumeración de usuarios por tiempo de respuesta
(Pitfall 4, D-09).
"""
from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import Depends, HTTPException, Request
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Sesion, Usuario

# D-07: expiración por inactividad ~30 min — ventana DESLIZANTE desde el
# último uso (el reloj que manda es el del servidor; el front reacciona al 401).
MINUTOS_INACTIVIDAD = 30

# Cookie httpOnly SameSite=Lax (secure=True queda como nota de despliegue, D-09).
NOMBRE_COOKIE = "sesion_cali_previene"

# D-08: los 4 roles de acceso del sistema — espacio de valores PROPIO,
# independiente de Persona.rol ("decision" | "ejecucion" del catálogo).
ROLES_USUARIO = ("consulta", "decision", "operacion", "administracion")

_hasher = PasswordHash.recommended()

# Hash de una contraseña falsa calculado AL IMPORTAR: el login de un usuario
# inexistente verifica contra él para gastar un tiempo comparable al de una
# verificación real (anti-enumeración — patrón de los docs oficiales de FastAPI).
DUMMY_HASH = _hasher.hash("contrasena-falsa-de-relleno")


def hashear_contrasena(contrasena: str) -> str:
    """Hash argon2id de la contraseña (D-09)."""
    return _hasher.hash(contrasena)


def verificar_contrasena(contrasena: str, hash: str) -> bool:
    """Verificación en tiempo constante del algoritmo (nunca comparar strings)."""
    return _hasher.verify(contrasena, hash)


class CredencialesInvalidas(Exception):
    """Credenciales incorrectas o cuenta inactiva (→ 401 con mensaje único)."""


def _sin_sesion() -> HTTPException:
    return HTTPException(status_code=401, detail="Debe iniciar sesión.")


def usuario_actual(
    request: Request,
    session: Session = Depends(get_session),
) -> Usuario:
    """Dependencia de autenticación: cookie → Sesion → Usuario vigente.

    - Sin cookie o con sesión inexistente → 401 "Debe iniciar sesión."
    - Sesión vencida por inactividad (ultima_actividad + 30 min < ahora) →
      borra la fila y 401 "Su sesión finalizó por inactividad." (D-07).
    - Usuario ausente o inactivo → 401 borrando la sesión (revocación).
    - Sesión válida → actualiza `ultima_actividad` y devuelve el Usuario —
      expiración DESLIZANTE desde el último uso (Pitfall 3).
    """
    token = request.cookies.get(NOMBRE_COOKIE)
    if not token:
        raise _sin_sesion()

    sesion = session.get(Sesion, token)
    if sesion is None:
        raise _sin_sesion()

    ahora = datetime.now()
    if sesion.ultima_actividad + timedelta(minutes=MINUTOS_INACTIVIDAD) < ahora:
        session.delete(sesion)
        session.commit()
        raise HTTPException(
            status_code=401,
            detail="Su sesión finalizó por inactividad.",
        )

    usuario = session.get(Usuario, sesion.usuario_id)
    if usuario is None or not usuario.activo:
        # Revocación: una cuenta desactivada mata sus sesiones (sketch 012).
        session.delete(sesion)
        session.commit()
        raise _sin_sesion()

    # Ventana deslizante: cada request autenticado renueva la ventana.
    # Amortización (WR-4 de 05-REVIEW): la escritura solo ocurre si pasaron
    # ≥60 s desde la marca previa — evita un commit por request en SQLite.
    # La ventana de 30 min sigue correcta con un margen de ±1 minuto.
    if ahora - sesion.ultima_actividad > timedelta(seconds=60):
        sesion.ultima_actividad = ahora
        session.commit()
    return usuario


def require_rol(*roles: str):
    """Fábrica de dependencias de autorización (D-01..D-04).

    Envuelve a `usuario_actual`: 401 sin sesión válida; 403 con sesión pero
    rol fuera de los permitidos — el backend es quien hace cumplir la matriz
    (ocultar botones en el front es cosmético). Administración NO hereda
    automáticamente: cada endpoint declara explícitamente los roles que lo
    ejercen (la matriz de 05-RESEARCH Pattern 3).
    """

    def _dependencia(usuario: Usuario = Depends(usuario_actual)) -> Usuario:
        if usuario.rol not in roles:
            raise HTTPException(
                status_code=403,
                detail="No tiene permisos para esta acción.",
            )
        return usuario

    return _dependencia


def sesion_por_token(session: Session, token: str | None) -> Sesion | None:
    """Búsqueda auxiliar de sesión por token (logout)."""
    if not token:
        return None
    return session.scalar(select(Sesion).where(Sesion.token == token))
