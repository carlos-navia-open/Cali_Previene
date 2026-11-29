"""Gestión de usuarios por el rol administración (Fase 5, D-04/D-05/D-06/D-08).

- dependencies=[require_rol("administracion")] a NIVEL DE ROUTER: los otros 3
  roles reciben 403 en toda la familia (T-5-12).
- Opera sobre Usuario + Persona (nombre en el catálogo, usuario/rol/activo en
  la tabla de acceso — Pitfall 5: dos espacios de rol distintos).
- NUNCA DELETE (prohibición D-05): solo desactivar/reactivar conservando el
  historial. Restablecer la contraseña y desactivar BORRAN las sesiones
  activas (Pitfall 6 — revocación inmediata).
- El admin no puede desactivar su propia cuenta (409 — T-5-14).
- Las respuestas JAMÁS exponen password_hash (D-09, T-5-13).
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import hashear_contrasena, require_rol, usuario_actual
from app.db import get_session
from app.models import Persona, Sesion, Usuario
from app.schemas.usuarios import (
    UsuarioEditaDTO,
    UsuarioListaDTO,
    UsuarioNuevoDTO,
    RestablecerContrasenaDTO,
)
from app.services.cerradura import cerradura_ingesta

router = APIRouter(
    prefix="/admin/usuarios",
    tags=["administración"],
    dependencies=[Depends(require_rol("administracion"))],
)


def _dto(session: Session, fila: Usuario) -> UsuarioListaDTO:
    """Arma el DTO con el nombre de la Persona resuelto server-side (C-2)."""
    persona = session.get(Persona, fila.persona_id)
    return UsuarioListaDTO(
        id=fila.id,
        persona_id=fila.persona_id,
        nombre=persona.nombre if persona else "",
        usuario=fila.usuario,
        rol=fila.rol,
        activo=fila.activo,
        ultimo_ingreso=fila.ultimo_ingreso,
    )


def _borrar_sesiones(session: Session, usuario_id: int) -> None:
    """Revocación inmediata: borra TODAS las sesiones activas del usuario
    (restablecer/desactivar fuerzan reingreso — Pitfall 6)."""
    for sesion in session.scalars(
        select(Sesion).where(Sesion.usuario_id == usuario_id)
    ).all():
        session.delete(sesion)


@router.get("", response_model=list[UsuarioListaDTO])
def listar_usuarios(session: Session = Depends(get_session)) -> list[UsuarioListaDTO]:
    """Listado completo de usuarios con su nombre del catálogo (D-04)."""
    filas = session.scalars(select(Usuario).order_by(Usuario.usuario)).all()
    return [_dto(session, fila) for fila in filas]


@router.post("", status_code=201, response_model=UsuarioListaDTO)
def crear_usuario(
    cuerpo: UsuarioNuevoDTO,
    session: Session = Depends(get_session),
) -> UsuarioListaDTO:
    """Alta de acceso (D-04): crea la Persona si no existe o vincula una
    existente por nombre; Usuario con hash argon2id y UN rol (D-08).

    Nota (IN-7 de 05-REVIEW): la búsqueda de Persona es por nombre EXACTO
    (sensible a mayúsculas y tildes) — «ana perez» y «Ana Perez» crean dos
    filas de Persona. El rol del catálogo se deriva del rol de acceso
    (operacion → ejecucion; los demás → decision)."""
    with cerradura_ingesta:
        # usuario institucional UNIQUE → 409 operable.
        if (
            session.scalars(
                select(Usuario).where(Usuario.usuario == cuerpo.usuario)
            ).first()
            is not None
        ):
            raise HTTPException(
                status_code=409,
                detail="Ese usuario institucional ya existe. Elija otro.",
            )
        # Get-or-create de la Persona por nombre (UNIQUE): si ya existe y
        # tiene usuario vinculado (persona_id UNIQUE) → 409.
        persona = (
            session.scalars(select(Persona).where(Persona.nombre == cuerpo.nombre)).first()
        )
        if persona is None:
            # Pitfall 5: Persona.rol es el espacio del catálogo
            # ("decision"|"ejecucion") — el rol de ACCESO no se copia aquí.
            persona = Persona(
                nombre=cuerpo.nombre,
                rol="ejecucion" if cuerpo.rol == "operacion" else "decision",
            )
            session.add(persona)
            session.flush()
        elif (
            session.scalars(
                select(Usuario).where(Usuario.persona_id == persona.id)
            ).first()
            is not None
        ):
            raise HTTPException(
                status_code=409,
                detail="Esa persona ya tiene un usuario vinculado.",
            )
        fila = Usuario(
            persona_id=persona.id,
            usuario=cuerpo.usuario,
            password_hash=hashear_contrasena(cuerpo.contrasena),
            rol=cuerpo.rol,
            activo=True,
        )
        session.add(fila)
        session.commit()
    return _dto(session, fila)


@router.put("/{usuario_id}", response_model=UsuarioListaDTO)
def editar_usuario(
    usuario_id: int,
    cuerpo: UsuarioEditaDTO,
    session: Session = Depends(get_session),
    admin: Usuario = Depends(usuario_actual),
) -> UsuarioListaDTO:
    """Edita nombre de la Persona, usuario institucional y rol (D-08: un rol
    por usuario, puede cambiarse). Sin borrado ni cambio de contraseña aquí.

    WR-2 de 05-REVIEW: el admin no puede quitarse a SÍ MISMO el rol de
    administración (409) — con un solo administrador el sistema quedaría sin
    nadie que gestione usuarios/catálogo/parámetros (mismo riesgo que T-5-14
    ya previene por la vía del desactivo)."""
    with cerradura_ingesta:
        fila = session.get(Usuario, usuario_id)
        if fila is None:
            raise HTTPException(status_code=404, detail="Usuario no encontrado.")
        if fila.id == admin.id and cuerpo.rol != "administracion":
            raise HTTPException(
                status_code=409,
                detail="No puede quitarse a sí mismo el rol de administración.",
            )
        duplicado = session.scalars(
            select(Usuario).where(
                Usuario.usuario == cuerpo.usuario, Usuario.id != usuario_id
            )
        ).first()
        if duplicado is not None:
            raise HTTPException(
                status_code=409,
                detail="Ese usuario institucional ya existe. Elija otro.",
            )
        persona = session.get(Persona, fila.persona_id)
        if persona is None:
            raise HTTPException(status_code=404, detail="Persona no encontrada.")
        persona.nombre = cuerpo.nombre
        fila.usuario = cuerpo.usuario
        fila.rol = cuerpo.rol
        session.commit()
    return _dto(session, fila)


@router.post("/{usuario_id}/restablecer", response_model=UsuarioListaDTO)
def restablecer_contrasena(
    usuario_id: int,
    cuerpo: RestablecerContrasenaDTO,
    session: Session = Depends(get_session),
) -> UsuarioListaDTO:
    """Asigna la contraseña temporal (D-06): re-hashea y BORRA las sesiones
    activas — el usuario reingresa con la temporal y la cambia después."""
    with cerradura_ingesta:
        fila = session.get(Usuario, usuario_id)
        if fila is None:
            raise HTTPException(status_code=404, detail="Usuario no encontrado.")
        fila.password_hash = hashear_contrasena(cuerpo.contrasena_temporal)
        _borrar_sesiones(session, fila.id)
        session.commit()
    return _dto(session, fila)


@router.post("/{usuario_id}/desactivar", response_model=UsuarioListaDTO)
def desactivar_usuario(
    usuario_id: int,
    session: Session = Depends(get_session),
    admin: Usuario = Depends(usuario_actual),
) -> UsuarioListaDTO:
    """Desactiva la cuenta (D-05): sin borrado físico — el historial de
    decisiones y ejecuciones se conserva. Mata sus sesiones activas
    (revocación inmediata, Pitfall 6). El admin no se desactiva a sí mismo
    (409 — T-5-14)."""
    with cerradura_ingesta:
        fila = session.get(Usuario, usuario_id)
        if fila is None:
            raise HTTPException(status_code=404, detail="Usuario no encontrado.")
        if fila.id == admin.id:
            raise HTTPException(
                status_code=409,
                detail="No puede desactivar su propia cuenta.",
            )
        fila.activo = False
        _borrar_sesiones(session, fila.id)
        session.commit()
    return _dto(session, fila)


@router.post("/{usuario_id}/reactivar", response_model=UsuarioListaDTO)
def reactivar_usuario(
    usuario_id: int,
    session: Session = Depends(get_session),
) -> UsuarioListaDTO:
    """Reactiva la cuenta (D-05): vuelve a activo=True con la misma
    contraseña (si el administrador no le asignó una temporal mientras)."""
    with cerradura_ingesta:
        fila = session.get(Usuario, usuario_id)
        if fila is None:
            raise HTTPException(status_code=404, detail="Usuario no encontrado.")
        fila.activo = True
        session.commit()
    return _dto(session, fila)
