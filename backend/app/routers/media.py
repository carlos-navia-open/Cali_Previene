"""Servicio de /media con sesión y bitácora de evidencias (Fase 5, ROLE-03).

REEMPLAZA el mount estático anónimo de main.py: el contrato de URL no cambia
(los elementos video/img siguen apuntando a /media/... y el navegador envía
la cookie same-origin sola — el proxy de Vite ya cubre /media), pero ahora:

- `usuario_actual` ANTES de resolver la ruta: sin sesión → 401 (T-5-09).
- Guard CR-01 (mismo patrón del catch-all del SPA): resolver + is_relative_to
  contra la raíz estática — el path traversal JAMÁS se sirve (404, T-5-10).
- Bitácora de descargas (D-10, mínimo dato necesario — Ley 1581 de 2012):
  SOLO las rutas bajo evidencias/ se registran; la visualización del video en
  pantalla (clips/) NUNCA se registra.
"""
from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.auth import usuario_actual
from app.config import BACKEND_ROOT, get_settings
from app.db import get_session
from app.models import BitacoraDescarga, Usuario

router = APIRouter(tags=["media"])

# La raíz estática del backend (misma que usaba el mount: backend/static).
RAIZ_ESTATICA = BACKEND_ROOT / "static"


def _directorio_evidencias() -> Path:
    """Carpeta de evidencias resuelta contra BACKEND_ROOT (patrón de
    services/ejecucion.py): se lee get_settings() en CADA llamada porque las
    pruebas redirigen la carpeta con EVIDENCIAS_DIR + cache_clear."""
    ruta = Path(get_settings().evidencias_dir)
    return ruta if ruta.is_absolute() else BACKEND_ROOT / ruta


@router.get("/media/{ruta:path}")
def servir_media(
    ruta: str,
    session: Session = Depends(get_session),
    usuario: Usuario = Depends(usuario_actual),
) -> FileResponse:
    """Sirve un archivo del árbol estático con sesión y auditoría (ROLE-03).

    - Sin sesión → 401 (la dependencia usuario_actual resuelve primero).
    - Ruta que resuelva FUERA de la raíz estática o inexistente → 404
      (guard CR-01: el path traversal jamás se sirve).
    - Ruta bajo evidencias/ → registra BitacoraDescarga (usuario, acción,
      ruta, fecha-hora) ANTES de responder — D-10; clips/ no se registra.
    """
    token = ruta.replace("\\", "/")
    # D-10: bitácora SOLO de evidencias — la visualización del video no
    # se registra (mínimo dato necesario, Ley 1581 de 2012).
    if token.startswith("evidencias/"):
        # Las evidencias resuelven contra SU carpeta configurada (puede
        # diferir de la raíz estática en pruebas — EVIDENCIAS_DIR).
        candidato = (_directorio_evidencias() / token[len("evidencias/"):]).resolve()
        raiz_evidencias = _directorio_evidencias().resolve()
        if not (candidato.is_file() and candidato.is_relative_to(raiz_evidencias)):
            raise HTTPException(status_code=404, detail="Recurso no encontrado")
        session.add(
            BitacoraDescarga(
                usuario_id=usuario.id,
                accion="evidencia",
                detalle=token,
            )
        )
        session.commit()
        return FileResponse(candidato)

    candidato = (RAIZ_ESTATICA / ruta).resolve()
    if not (candidato.is_file() and candidato.is_relative_to(RAIZ_ESTATICA.resolve())):
        raise HTTPException(status_code=404, detail="Recurso no encontrado")

    return FileResponse(candidato)
