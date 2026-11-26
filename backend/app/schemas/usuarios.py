"""DTOs de usuarios y sesión (Pydantic v2) — Fase 5, ROLE-01, D-05/D-06/D-08/D-09.

Regla dura (D-09, T-5-08): NINGÚN DTO incluye `password_hash` — la contraseña
jamás sale de la API. La política de longitud mínima (8 caracteres) responde
con 422 operable desde el validador (patrón de schemas/parametros.py).
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, field_validator

# Espejo de ROLES_USUARIO (app/auth.py) — la validación del valor vive en el
# schema, no en la BD (patrón D-08 de Persona).
RolUsuario = Literal["consulta", "decision", "operacion", "administracion"]


class CredencialesDTO(BaseModel):
    """Cuerpo del POST /api/auth/login (usuario institucional + contraseña)."""

    usuario: str
    contrasena: str


class UsuarioSesionDTO(BaseModel):
    """Identidad visible en la interfaz (chip del Layout) — SIN password_hash."""

    nombre: str
    usuario: str
    rol: RolUsuario


class CambioContrasenaDTO(BaseModel):
    """Cuerpo del POST /api/auth/cambiar-contrasena (D-06/Pitfall 6).

    Cierra el ciclo de la contraseña temporal: el usuario autenticado cambia
    la suya verificando la actual. Política mínima: 8 caracteres (A6).
    """

    contrasena_actual: str
    contrasena_nueva: str

    @field_validator("contrasena_nueva")
    @classmethod
    def _longitud_minima(cls, valor: str) -> str:
        if len(valor) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres.")
        return valor
