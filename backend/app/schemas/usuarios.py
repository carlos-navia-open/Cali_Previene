"""DTOs de usuarios y sesión (Pydantic v2) — Fase 5, ROLE-01, D-05/D-06/D-08/D-09.

Regla dura (D-09, T-5-08): NINGÚN DTO incluye `password_hash` — la contraseña
jamás sale de la API. La política de longitud mínima (8 caracteres) responde
con 422 operable desde el validador (patrón de schemas/parametros.py).
"""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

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


class UsuarioListaDTO(BaseModel):
    """Fila del listado de usuarios (GET /api/admin/usuarios).

    Regla dura (D-09/T-5-13): SIN password_hash — nombre de la Persona
    resuelto server-side (C-2).
    """

    id: int
    persona_id: int
    nombre: str
    usuario: str
    rol: RolUsuario
    activo: bool
    ultimo_ingreso: datetime | None = None


class UsuarioNuevoDTO(BaseModel):
    """Cuerpo del POST /api/admin/usuarios (alta de acceso, D-04/D-08).

    El rol vive como Literal de los 4 valores propios — la validación en el
    schema, nunca en la BD (Pitfall 5: espacio de valores distinto de
    Persona.rol). Política de contraseña ≥8 (A6).
    """

    nombre: str = Field(min_length=1, max_length=120)
    usuario: str = Field(min_length=1, max_length=60)
    contrasena: str
    rol: RolUsuario

    @field_validator("contrasena")
    @classmethod
    def _longitud_minima(cls, valor: str) -> str:
        if len(valor) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres.")
        return valor


class UsuarioEditaDTO(BaseModel):
    """Cuerpo del PUT /api/admin/usuarios/{id} — nombre, usuario y rol
    editables (D-08: un rol por usuario, puede cambiarse). SIN contraseña
    (la temporal va por su endpoint dedicado, D-06)."""

    nombre: str = Field(min_length=1, max_length=120)
    usuario: str = Field(min_length=1, max_length=60)
    rol: RolUsuario


class RestablecerContrasenaDTO(BaseModel):
    """Cuerpo del POST /api/admin/usuarios/{id}/restablecer (D-06).

    La temporal la entrega el administrador personalmente; el usuario la
    cambia después con su contraseña actual (Pitfall 6).
    """

    contrasena_temporal: str

    @field_validator("contrasena_temporal")
    @classmethod
    def _longitud_minima(cls, valor: str) -> str:
        if len(valor) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres.")
        return valor
