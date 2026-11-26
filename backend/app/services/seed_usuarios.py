"""Seed idempotente del primer usuario Administración (Pitfall 10 de 05-RESEARCH).

Sin este seed, una BD nueva no tendría forma de entrar al sistema: el alta de
usuarios vive en la UI que exige sesión (D-05). La contraseña inicial viene de
`Settings.admin_contrasena_inicial` y se guarda SOLO como hash argon2id
(D-09) — el manual de administración exige cambiarla en el primer ingreso.
"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import hashear_contrasena
from app.config import get_settings
from app.models import Persona, Usuario


def sembrar_admin_inicial(session: Session) -> None:
    """Crea el usuario "admin" (rol administración) si la tabla está vacía.

    Idempotente (get-or-create): llamado en cada arranque del lifespan junto
    a sembrar_catalogos y sembrar_parametros. La Persona del catálogo se crea
    con rol "decision" — el administrador retiene acciones de decisión según
    la UI-SPEC; el rol de ACCESO ("administracion") es el propio de Usuario
    y no comparte espacio de valores con Persona.rol (Pitfall 5).
    """
    ya_hay_usuarios = session.scalar(select(Usuario.id).limit(1)) is not None
    if ya_hay_usuarios:
        return

    persona = session.scalar(
        select(Persona).where(Persona.nombre == "Administrador del sistema")
    )
    if persona is None:
        persona = Persona(nombre="Administrador del sistema", rol="decision")
        session.add(persona)
        session.flush()

    session.add(
        Usuario(
            persona_id=persona.id,
            usuario="admin",
            password_hash=hashear_contrasena(get_settings().admin_contrasena_inicial),
            rol="administracion",
            activo=True,
        )
    )
    session.commit()
