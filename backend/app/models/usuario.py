"""Usuarios de acceso, sesiones y bitácora de descargas (Fase 5, ROLE-01..03).

- `Usuario` es la identidad de ACCESO con un solo rol (D-08) de los 4 valores
  propios del sistema (ROLES_USUARIO en app/auth.py). JAMÁS reutiliza el
  espacio de valores de `Persona.rol` ("decision" | "ejecucion" del catálogo)
  — Pitfall 5 de 05-RESEARCH: la FK `persona_id` (única) es el puente entre
  identidad de acceso y catálogo de personas ("Mis casos", guard de propiedad).
- `Sesion` es la sesión server-side revocable (D-07): token opaco en cookie
  httpOnly + `ultima_actividad` evaluada en cada request — expiración
  DESLIZANTE desde el último uso, nunca duración total (Pitfall 3).
- `BitacoraDescarga` registra SOLO descargas/exportaciones de evidencia
  (D-10 — mínimo dato necesario, Ley 1581 de 2012), nunca la visualización
  del video en pantalla.
- NUNCA se borra un usuario: solo se desactiva (`activo=False`) conservando
  su historial de decisiones y ejecuciones — trazabilidad institucional
  (D-05, sketch 012).
"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Usuario(Base):
    """Cuenta de acceso con un rol del sistema (D-05/D-08).

    - `usuario` es el nombre de ingreso institucional (p. ej. "nombre.apellido").
    - `password_hash` guarda SOLO el hash argon2id (pwdlib) — jamás la
      contraseña en claro y jamás expuesta por un DTO (D-09, Pitfall 8).
    - `activo=False` impide el ingreso sin borrar la fila (sketch 012).
    """

    __tablename__ = "usuario"
    __table_args__ = (Index("ix_usuario_rol", "rol"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    # Puente único con el catálogo de personas (D-01: "Mis casos" y el guard
    # de propiedad filtran por este id).
    persona_id: Mapped[int] = mapped_column(ForeignKey("persona.id"), unique=True)
    usuario: Mapped[str] = mapped_column(String(60), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    # 4 valores propios (ROLES_USUARIO en app/auth.py) — NO los de Persona.rol.
    rol: Mapped[str] = mapped_column(String(20))
    activo: Mapped[bool] = mapped_column(default=True)
    ultimo_ingreso: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class Sesion(Base):
    """Sesión server-side con expiración deslizante (D-07).

    - `token` opaco (`secrets.token_urlsafe(32)`) — NUEVO en cada login
      (rotación anti-fijación de sesión).
    - `ultima_actividad` se actualiza en CADA request autenticado: la ventana
      de inactividad se mide desde el último uso, no desde el login (Pitfall 3).
    """

    __tablename__ = "sesion"

    token: Mapped[str] = mapped_column(String(64), primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"), index=True)
    ultima_actividad: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class BitacoraDescarga(Base):
    """Registro de descargas de evidencia y exportación de documentos (D-10).

    Mínimo dato necesario (Ley 1581 de 2012): usuario, acción y fecha-hora —
    NUNCA la visualización del video en pantalla (solo descargas).
    """

    __tablename__ = "bitacora_descarga"
    __table_args__ = (
        # Consulta de auditoría: la bitácora se lee por fecha descendente.
        Index("ix_bitacora_fecha", "fecha_hora"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"))
    # p. ej. "ficha_pdf", "evidencia", "excel_crudo" — texto corto auditable.
    accion: Mapped[str] = mapped_column(String(60))
    detalle: Mapped[str | None] = mapped_column(String(300), nullable=True)
    # Fecha de registro naive local (mismo Supuesto A8 del resto de modelos).
    fecha_hora: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
