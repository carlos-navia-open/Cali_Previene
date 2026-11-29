"""Punto de entrada FastAPI de Cali Previene.

- `lifespan` para create_all y el seed de catálogos (sin eventos de ciclo de
  vida deprecados — Pitfall 2).
- Routers con prefijo /api y montaje /media ANTES del catch-all del SPA
  (Pitfall 6: el catch-all excluye /api y /media).
- Sirve frontend/dist si existe: demo de un solo proceso sin Node (A6).
"""
from contextlib import asynccontextmanager
from datetime import datetime, timedelta

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import db as db_module
from app.auth import MINUTOS_INACTIVIDAD
from app.config import BACKEND_ROOT
from app.db import Base, asegurar_directorios_runtime
from app.models import Sesion
from app.routers import (
    admin_bitacora,
    admin_catalogos,
    admin_ingesta,
    admin_usuarios,
    auth,
    catalogos,
    comparativos,
    decisiones,
    detalle_evento,
    eventos,
    ejecucion,
    exportaciones,
    media,
    parametros,
    prioridades,
    seguimiento,
)
from app.services.parametros import sembrar_parametros
from app.services.seed_catalogos import sembrar_catalogos
from app.services.seed_usuarios import sembrar_admin_inicial


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Fase 1: create_all; Alembic llega cuando lleguen datos reales (D-03/D-11).
    asegurar_directorios_runtime()
    Base.metadata.create_all(db_module.engine)
    # D-12: catálogo semilla aprobado por la usuaria — dato de referencia del
    # producto, FUERA del ciclo purgar/recargar de la ingesta. Con su propia
    # sesión y commit; idempotente (get-or-create por nombre).
    with db_module.SessionLocal() as sesion:
        sembrar_catalogos(sesion)
        # D-16/D-17 (Fase 4): umbrales globales de bandas — misma sesión,
        # idempotente (get-or-create), fuera del ciclo purgar/recargar.
        sembrar_parametros(sesion)
        # Fase 5 (Pitfall 10): primer usuario Administración para que una BD
        # nueva pueda entrar al sistema — idempotente, hash argon2id (D-09).
        sembrar_admin_inicial(sesion)
        # Hallazgo IN-3 de 05-REVIEW: limpieza oportunista de sesiones
        # vencidas al arrancar — las filas de sesiones abandonadas (el
        # usuario nunca vuelve) se poden con la misma ventana de 30 min.
        sesion.query(Sesion).filter(
            Sesion.ultima_actividad
            < datetime.now() - timedelta(minutes=MINUTOS_INACTIVIDAD)
        ).delete(synchronize_session=False)
        sesion.commit()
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


app.include_router(admin_bitacora.router, prefix="/api")
app.include_router(admin_catalogos.router, prefix="/api")
app.include_router(admin_ingesta.router, prefix="/api")
app.include_router(admin_usuarios.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(catalogos.router, prefix="/api")
app.include_router(comparativos.router, prefix="/api")
app.include_router(decisiones.router, prefix="/api")
app.include_router(detalle_evento.router, prefix="/api")
app.include_router(eventos.router, prefix="/api")
app.include_router(ejecucion.router, prefix="/api")
app.include_router(exportaciones.router, prefix="/api")
app.include_router(media.router)
app.include_router(parametros.router, prefix="/api")
app.include_router(prioridades.router, prefix="/api")
app.include_router(seguimiento.router, prefix="/api")

# D-22/D-23, cierre de G-01-13: contrato ÚNICO de URL de clips — el árbol de
# URLs espeja el árbol de disco: /media/clips/{slug}{extensión} se sirve desde
# backend/static/clips/{slug}{extensión}. Fase 5 (ROLE-03/T-5-09): el mount
# estático anónimo se RETIRA — el router app/routers/media.py sirve el mismo
# árbol CON sesión (401 sin cookie) y bitácora de evidencias (D-10). El
# contrato de URL no cambia: los elementos video/img siguen apuntando a
# /media/... y el navegador envía la cookie same-origin sola.
# El guard del catch-all del SPA sigue excluyendo media/ (Pitfall 6).
raiz_static = BACKEND_ROOT / "static"
(raiz_static / "clips").mkdir(parents=True, exist_ok=True)
# D-03 (Fase 4): la carpeta de evidencias vive junto a la de clips — el
# router de media sirve todo el árbol estático, así que
# /media/evidencias/{archivo} corresponde con backend/static/evidencias/{archivo}
# (patrón G-01-13).
(raiz_static / "evidencias").mkdir(parents=True, exist_ok=True)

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
        # CR-01: resolver y validar que el candidato quede DENTRO de _DIST.
        # Uvicorn hace unquote del path: una ruta tipo /%2e%2e/%2e%2e produce
        # "../../..." y serviría archivos fuera del SPA (lectura arbitraria).
        candidato = (_DIST / ruta).resolve()
        if ruta and candidato.is_file() and candidato.is_relative_to(_DIST.resolve()):
            return FileResponse(candidato)
        return FileResponse(_DIST / "index.html")
