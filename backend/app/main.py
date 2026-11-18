"""Punto de entrada FastAPI de Cali Previene.

- `lifespan` para create_all (NUNCA @app.on_event — Pitfall 2).
- Routers con prefijo /api y montaje /media ANTES del catch-all del SPA
  (Pitfall 6: el catch-all excluye /api y /media).
- Sirve frontend/dist si existe: demo de un solo proceso sin Node (A6).
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import db as db_module
from app.config import BACKEND_ROOT, get_settings
from app.db import Base, asegurar_directorios_runtime
from app.routers import admin_ingesta, catalogos, eventos

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Fase 1: create_all; Alembic llega cuando lleguen datos reales (D-03/D-11).
    asegurar_directorios_runtime()
    Base.metadata.create_all(db_module.engine)
    yield


app = FastAPI(
    title="Cali Previene",
    description=(
        "Prioridades explicadas, recomendaciones y decisiones registradas a partir "
        "de eventos nearness de la Plataforma central CGM Cali y analítica de tráfico."
    ),
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/api/health", tags=["verificación"])
def salud() -> dict:
    return {"status": "ok"}


app.include_router(admin_ingesta.router, prefix="/api")
app.include_router(catalogos.router, prefix="/api")
app.include_router(eventos.router, prefix="/api")

# D-23: clips servidos desde la carpeta estática del backend por referencia.
_clips = Path(settings.clips_dir)
if not _clips.is_absolute():
    _clips = BACKEND_ROOT / settings.clips_dir
_clips.mkdir(parents=True, exist_ok=True)
app.mount("/media", StaticFiles(directory=_clips), name="clips")

# SPA de producción (demo sin Node): montaje condicional para que dev y los
# tests de pytest no revienten al importar main.py antes del primer build
# (hallazgo de revisión).
_DIST = BACKEND_ROOT.parent / "frontend" / "dist"
if _DIST.exists():
    _assets = _DIST / "assets"
    if _assets.exists():
        app.mount("/assets", StaticFiles(directory=_assets), name="assets")

    @app.get("/{ruta:path}", include_in_schema=False)
    def spa(ruta: str) -> FileResponse:
        # Pitfall 6: cinturón y tirantes — /api y /media jamás caen aquí.
        if ruta.startswith(("api/", "media/")) or ruta in ("api", "media"):
            from fastapi import HTTPException

            raise HTTPException(status_code=404, detail="Recurso no encontrado")
        candidato = _DIST / ruta
        if ruta and candidato.is_file():
            return FileResponse(candidato)
        return FileResponse(_DIST / "index.html")
