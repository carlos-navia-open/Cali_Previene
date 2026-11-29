"""API de sesión: login, logout, usuario actual y cambio de contraseña
(Fase 5, ROLE-01, D-06/D-07/D-09).

Patrón delgado de admin_ingesta.py: router → primitivas de app/auth.py →
HTTPException con detail en español operable. Mensajes de login SIEMPRE
genéricos ("Usuario o contraseña incorrectos.") — anti-enumeración con
DUMMY_HASH (Pitfall 4): un usuario inexistente verifica contra el hash falso
para gastar un tiempo comparable y responder exactamente lo mismo.
"""
from __future__ import annotations

import secrets
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import (
    DUMMY_HASH,
    NOMBRE_COOKIE,
    hashear_contrasena,
    usuario_actual,
    verificar_contrasena,
)
from app.config import get_settings
from app.db import get_session
from app.models import Persona, Sesion, Usuario
from app.schemas.usuarios import CambioContrasenaDTO, CredencialesDTO, UsuarioSesionDTO

# Mensaje ÚNICO para credenciales malas, usuario inexistente o cuenta
# inactiva — jamás se revela si el usuario existe (D-09, Pitfall 4).
MENSAJE_CREDENCIALES = "Usuario o contraseña incorrectos."

router = APIRouter(prefix="/auth", tags=["autenticación"])


def _dto_sesion(usuario: Usuario, session: Session) -> UsuarioSesionDTO:
    """Identidad visible (nombre resuelto del catálogo de personas, C-2)."""
    persona = session.get(Persona, usuario.persona_id)
    return UsuarioSesionDTO(
        nombre=persona.nombre if persona else usuario.usuario,
        usuario=usuario.usuario,
        rol=usuario.rol,  # type: ignore[arg-type]  # rol validado en el alta
    )


@router.post("/login", response_model=UsuarioSesionDTO)
def iniciar_sesion(
    cuerpo: CredencialesDTO,
    respuesta: Response,
    session: Session = Depends(get_session),
) -> UsuarioSesionDTO:
    """Ingreso al sistema: emite cookie httpOnly con token NUEVO (rotación
    anti-fijación) y devuelve la identidad visible (nombre + rol).

    Credenciales malas, usuario inexistente (verificación DUMMY_HASH igual) o
    cuenta inactiva → 401 con el MISMO mensaje genérico.
    """
    usuario = session.scalar(
        select(Usuario).where(Usuario.usuario == cuerpo.usuario.strip())
    )
    if usuario is None:
        # Anti-enumeración: verificar contra DUMMY_HASH igualmente (Pitfall 4).
        verificar_contrasena(cuerpo.contrasena, DUMMY_HASH)
        raise HTTPException(status_code=401, detail=MENSAJE_CREDENCIALES)

    if not verificar_contrasena(cuerpo.contrasena, usuario.password_hash):
        raise HTTPException(status_code=401, detail=MENSAJE_CREDENCIALES)

    if not usuario.activo:
        raise HTTPException(status_code=401, detail=MENSAJE_CREDENCIALES)

    # Token NUEVO en cada login — jamás reutilizar el anterior (Pitfall 9).
    token = secrets.token_urlsafe(32)
    session.add(
        Sesion(token=token, usuario_id=usuario.id, ultima_actividad=datetime.now())
    )
    usuario.ultimo_ingreso = datetime.now()
    session.commit()

    respuesta.set_cookie(
        NOMBRE_COOKIE,
        token,
        httponly=True,
        samesite="lax",
        # D-09/IN-1 de 05-REVIEW: secure solo cuando se sirve por HTTPS
        # (Settings.cookies_seguras — activar en despliegue).
        secure=get_settings().cookies_seguras,
    )
    return _dto_sesion(usuario, session)


@router.post("/logout", response_model=UsuarioSesionDTO)
def cerrar_sesion(
    request: Request,
    response: Response,
    usuario: Usuario = Depends(usuario_actual),
    session: Session = Depends(get_session),
) -> UsuarioSesionDTO:
    """Cierre de sesión (D-07): borra la fila Sesion del token y la cookie.

    Requiere sesión válida (401 sin ella); la segunda llamada consecutiva
    responde 401 porque la sesión ya no existe.
    """
    token = request.cookies.get(NOMBRE_COOKIE)
    sesion = session.get(Sesion, token) if token else None
    if sesion is not None:
        session.delete(sesion)
        session.commit()
    response.delete_cookie(NOMBRE_COOKIE)
    return _dto_sesion(usuario, session)


@router.get("/me", response_model=UsuarioSesionDTO)
def usuario_en_sesion(
    usuario: Usuario = Depends(usuario_actual),
    session: Session = Depends(get_session),
) -> UsuarioSesionDTO:
    """Usuario de la sesión activa (alimenta el chip y el menú por rol)."""
    return _dto_sesion(usuario, session)


@router.post("/cambiar-contrasena", response_model=UsuarioSesionDTO)
def cambiar_contrasena(
    cuerpo: CambioContrasenaDTO,
    usuario: Usuario = Depends(usuario_actual),
    session: Session = Depends(get_session),
) -> UsuarioSesionDTO:
    """Cambia la contraseña del usuario en sesión (D-06/Pitfall 6).

    Verifica la contraseña actual (422 si no corresponde — dato inválido, NO
    401: un error aquí no debe expulsar la sesión del front) y guarda el hash
    argon2id de la nueva (mínimo 8 caracteres, validado en el DTO).
    """
    if not verificar_contrasena(cuerpo.contrasena_actual, usuario.password_hash):
        raise HTTPException(
            status_code=422,
            detail="La contraseña actual no es correcta.",
        )
    usuario.password_hash = hashear_contrasena(cuerpo.contrasena_nueva)
    session.commit()
    return _dto_sesion(usuario, session)
