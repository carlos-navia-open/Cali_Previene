# Phase 1: Base técnica y modelo de datos por evento — Mapa de patrones

**Mapped:** 2026-11-16
**Archivos analizados:** 32 (todos de creación — greenfield)
**Análogos encontrados:** 5 archivos de referencia (datos + visual); 0 análogos de código de aplicación

## Aviso greenfield

**No existe código fuente de aplicación.** Las convenciones NACEN en esta fase y quedarán registradas en `.planning/CONVENTIONS.md` conforme emerjan (CONTEXT.md, "Established Patterns"). Cada archivo nuevo de este mapa declara explícitamente la **convención que establece**. Los únicos activos existentes citables son datos de ejemplo y un sketch visual — se listan abajo con sus extractos concretos.

**Estado git de las referencias:** el repo tiene 1 commit (solo `01-RESEARCH.md` trackeado). `Idea/` está **sin trackear pero NO ignorada** (no existe `.gitignore`; `git check-ignore` no matchea ninguno de estos archivos). Son material fuente del proyecto, no espejos de instalación — el plan debe incluir el commit inicial de `Idea/` y un `.gitignore` que excluya **solo** `backend/static/clips/`, `backend/data/` y `node_modules`/`.venv` (D-24).

## Referencias existentes (únicos activos citables)

| Archivo | Qué aporta | Calidad como análogo |
|---|---|---|
| `Idea/Context/Datos/_extraer_cgm.py` | Convenciones Python del repo: rutas con `Path(__file__)`, parsing None-safe, normalización de catálogos, escritura UTF-8, guard `__main__` | parcial (script de datos, no app) |
| `Idea/Context/Datos/datos-cgm-jun-ago-2026.json` | **Contrato de datos del proveedor simulado**: estructura intersección×periodo×actor, `es_promedio`, TTC nullable, metadatos de advertencia | exacta (es el archivo que lee el provider) |
| `Idea/Context/Datos/datos-cgm-jun-ago-2026.csv` | Formato largo de ingesta (encabezado verificado, fechas ISO) | exacta |
| `Idea/Context/Datos/README.md` | Calidad de datos: TTC faltantes, TTC=0, sin peatones (tolerancias del generador) | contexto |
| `Idea/Context/Panel de Decision - PMV interactivo.html` | **Solo referencia visual/lingüística**: paleta, foco visible, español, tono institucional | visual (NO reusar su código JS/CSS) |

## File Classification

| # | Archivo nuevo | Rol | Data Flow | Análogo más cercano | Calidad |
|---|---|---|---|---|---|
| 1 | `backend/pyproject.toml` | config | — | ninguno | greenfield |
| 2 | `backend/app/main.py` | controller (entry FastAPI) | request-response | RESEARCH.md Pattern 5 + Code Example | doc-oficial |
| 3 | `backend/app/config.py` | config (Settings) | — | RESEARCH.md Pattern 1 | doc-oficial |
| 4 | `backend/app/db.py` | infra (engine/sesión) | CRUD | RESEARCH.md Code Example | doc-oficial |
| 5 | `backend/app/models/interseccion.py` | model | CRUD | `_extraer_cgm.py` (nombres catálogo) | parcial |
| 6 | `backend/app/models/actor_vial.py` | model | CRUD | `_extraer_cgm.py` (normalización) | parcial |
| 7 | `backend/app/models/evento.py` | model | CRUD | RESEARCH.md Pattern 2 | doc-oficial |
| 8 | `backend/app/models/agregados.py` | model | batch | JSON CGM (estructura) | exacta-fuente |
| 9 | `backend/app/models/registro_ingesta.py` | model | batch | ninguno | greenfield |
| 10 | `backend/app/schemas/proveedor.py` | schema (DTO proveedor) | transform | JSON CGM | exacta-fuente |
| 11 | `backend/app/schemas/api.py` | schema (DTO API) | request-response | ninguno | greenfield |
| 12 | `backend/app/providers/base.py` | provider (ABC) | transform | RESEARCH.md Pattern 1 | doc-oficial |
| 13 | `backend/app/providers/simulado_cgm.py` | provider | file-I/O + transform | `_extraer_cgm.py` + JSON CGM | parcial |
| 14 | `backend/app/providers/factory.py` | provider (factory) | — | RESEARCH.md Pattern 1 | doc-oficial |
| 15 | `backend/app/services/generador.py` | service | batch/transform | `_extraer_cgm.py` (estilo, no lógica) | parcial |
| 16 | `backend/app/services/ingesta.py` | service | batch | ninguno | greenfield |
| 17 | `backend/app/routers/admin_ingesta.py` | router | request-response | RESEARCH.md Pattern 4 | doc-oficial |
| 18 | `backend/app/routers/catalogos.py` | router | CRUD (lectura) | RESEARCH.md Pattern 4 | doc-oficial |
| 19 | `backend/app/routers/eventos.py` | router | CRUD (lectura paginada) | RESEARCH.md Pattern 4 | doc-oficial |
| 20 | `backend/tests/conftest.py` | test (fixtures) | — | RESEARCH.md Code Example | doc-oficial |
| 21 | `backend/tests/test_calibracion.py` | test | batch | RESEARCH.md Code Example | doc-oficial |
| 22 | `backend/tests/test_api.py` (+`test_ingesta.py`) | test | request-response | RESEARCH.md Code Example | doc-oficial |
| 23 | `scripts/descargar_clips.py` | utility script | file-I/O | `_extraer_cgm.py` (estructura de script) | parcial |
| 24 | `frontend/vite.config.ts` | config | — | RESEARCH.md Pattern 5 | doc-oficial |
| 25 | `frontend/src/main.tsx` | entry | — | ninguno | greenfield |
| 26 | `frontend/src/components/Layout.tsx` | component | — | HTML PMV (visual) | visual |
| 27 | `frontend/src/pages/Inicio.tsx` | component | — | HTML PMV (visual) | visual |
| 28 | `frontend/src/pages/Admin.tsx` | component | request-response | HTML PMV (visual/lingüístico) | visual |
| 29 | `frontend/src/api/cliente.ts` | api client | request-response | ninguno | greenfield |
| 30 | `package.json` (raíz) | config (scripts) | — | RESEARCH.md Code Example | doc-oficial |
| 31 | `.gitignore` (raíz) | config | — | ninguno | greenfield (D-24) |
| 32 | `docs/**` (operacion, datos, adr, manuales) | docs | — | `Idea/Context/Datos/README.md` | parcial (estilo) |

## Pattern Assignments

### Backend — base (config, db, entry)

#### `backend/app/config.py` (config) y `backend/app/db.py` (infra)

**Análogo:** ninguno en el repo — copiar los patrones verificados de RESEARCH.md (docs oficiales FastAPI). **Convención que establece:** configuración centralizada en una clase `Settings` (pydantic-settings, `.env`); una sola sesión de BD por request vía dependencia con `yield`.

**Config del conmutador de fuente** (RESEARCH.md Pattern 1, D-12 — a discreción del agente el mecanismo):

```python
# backend/app/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    fuente_eventos: str = "simulado"     # D-12: conmutador por configuración
    database_url: str = "sqlite:///./data/cali_previene.db"
    clips_dir: str = "static/clips"
```

**Sesión por request** (RESEARCH.md Code Example, citado de fastapi.tiangolo.com/tutorial/sql-databases/):

```python
# backend/app/db.py
engine = create_engine(
    "sqlite:///./data/cali_previene.db",
    connect_args={"check_same_thread": False},  # requerido con SQLite + FastAPI (Pitfall 1)
)
SessionLocal = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session
```

#### `backend/app/main.py` (controller, request-response)

**Análogo:** ninguno — RESEARCH.md Patterns 4–5. **Convención que establece:** un solo objeto `app` con `lifespan` (NUNCA `@app.on_event`, Pitfall 2), routers con prefijo `/api`, montaje de estáticos **antes** del catch-all del SPA (Pitfall 6).

```python
# backend/app/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.db import Base, engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)  # suficiente en Fase 1; Alembic cuando lleguen datos reales
    yield

app = FastAPI(title="Cali Previene", lifespan=lifespan)
app.include_router(admin_ingesta.router, prefix="/api/admin")
app.include_router(catalogos.router, prefix="/api")
app.include_router(eventos.router, prefix="/api")
app.mount("/media", StaticFiles(directory="static/clips"), name="clips")  # D-23
# al final: catch-all que sirve frontend/dist/index.html (excluyendo /api y /media)
```

### Backend — modelos y esquemas

#### `backend/app/models/{interseccion,actor_vial,evento,agregados,registro_ingesta}.py` (model, CRUD/batch)

**Análogo:** ninguno como ORM; el **contrato de datos** viene textual del JSON CGM. **Convención que establece:** SQLAlchemy 2.0 estilo tipado (`DeclarativeBase` + `Mapped[...]` + `mapped_column`), un módulo por tabla, catálogos como tablas propias (D-15).

**Modelo del evento** (RESEARCH.md Pattern 2 — diseño completo ya verificado contra el JSON):

```python
# backend/app/models/evento.py
class EventoNearness(Base):
    __tablename__ = "evento_nearness"
    id: Mapped[int] = mapped_column(primary_key=True)
    interseccion_id: Mapped[int] = mapped_column(ForeignKey("interseccion.id"), index=True)
    fecha_hora: Mapped[datetime] = mapped_column(DateTime, index=True)  # hora local Colombia, naive
    pet_segundos: Mapped[float] = mapped_column(Float, index=True)      # > 0; < 1 s = crítico
    actor_principal_id: Mapped[int] = mapped_column(ForeignKey("actor_vial.id"), index=True)  # D-16/D-17
    actor_secundario_id: Mapped[int | None] = mapped_column(ForeignKey("actor_vial.id"), nullable=True)
    es_simulado: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)  # D-09/D-11
    video_url: Mapped[str | None] = mapped_column(String(500))          # D-23: por referencia
    fuente: Mapped[str] = mapped_column(String(100))                    # nombre del proveedor
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
```

**Contrato fuente (JSON CGM)** — `datos-cgm-jun-ago-2026.json` líneas 41–67 (estructura que `agregados.py` y `schemas/proveedor.py` deben reflejar campo a campo):

```json
"intersecciones": [
    {
      "interseccion": "Carrera 56 - Calle 9",
      "periodos": [
        {
          "etiqueta": "2026-06-11 → 2026-07-10",
          "fecha_inicio": "2026-06-11",
          "fecha_fin": "2026-07-10",
          "orden": 1,
          "total_near_misses": 21779,
          "actores": [
            { "actor": "Automóvil", "volumen": 615154, "velocidad_kmh": 38.68,
              "ttc_segundos": 3.175, "peso_relativo": 1 },
```

**Tolerancias de calidad de datos** (`Datos/README.md` hallazgo 5 + Pitfalls 3–4): `ttc_segundos` **nullable** en `agregado_actor` (faltantes en Bicicleta Calle 5 jul-ago, Calle 25 jun-jul y Calle 25 jul-ago — 3 celdas [VERIFIED: JSON:316,583,634]; TTC=0 en el promedio); el generador itera **solo** periodos con `es_promedio != true`; PET nunca ≤ 0.

#### `backend/app/schemas/proveedor.py` y `backend/app/schemas/api.py` (schema)

**Análogo:** ninguno; los DTO del proveedor espejan el JSON CGM. **Convención que establece:** Pydantic v2 para TODO lo que entra/sale por API y para los DTO de la frontera `ProveedorEventos` (ASVS V5: nunca validar a mano).

### Backend — frontera de fuente y generación

#### `backend/app/providers/base.py` (ABC) + `factory.py`

**Análogo:** ninguno — RESEARCH.md Pattern 1. **Convención que establece:** toda escritura de eventos/agregados/catálogos pasa por la interfaz; ningún router ni script toca la fuente directamente (DATA-03).

```python
# backend/app/providers/base.py
from abc import ABC, abstractmethod
from app.schemas.proveedor import InterseccionDTO, ActorVialDTO, AgregadoDTO, EventoDTO

class ProveedorEventos(ABC):
    """Frontera única de ingesta. DATA-03: cambiar de fuente no toca interfaz ni API."""

    @abstractmethod
    def nombre(self) -> str: ...

    @abstractmethod
    def cargar_intersecciones(self) -> list[InterseccionDTO]: ...

    @abstractmethod
    def cargar_actores(self) -> list[ActorVialDTO]: ...

    @abstractmethod
    def cargar_agregados(self) -> list[AgregadoDTO]:
        """Agregados intersección×periodo×actor. Un proveedor real puede devolver []."""

    @abstractmethod
    def cargar_eventos(self) -> list[EventoDTO]:
        """Eventos individuales. El simulado los genera a partir de los agregados."""
```

**Decisión de contrato:** `cargar_eventos()` devuelve eventos ya generados — el generador es detalle interno del proveedor simulado y el futuro conector API CGM implementa la misma interfaz sin tocarlo.

#### `backend/app/providers/simulado_cgm.py` (provider, file-I/O + transform)

**Análogo parcial:** `Idea/Context/Datos/_extraer_cgm.py` — es el precedente del repo para leer/escribir estos datos. **Convención que establece:** lectura de JSON con `Path(__file__)`/rutas relativas al proyecto, UTF-8 explícito, parsing tolerante a faltantes.

**Extracto — imports y rutas** (`_extraer_cgm.py` líneas 9–15):

```python
import csv
import json
from pathlib import Path

import openpyxl

RUTA = Path(__file__).parent / "20260820VyalizeJunAgo 1.xlsx"
SALIDA_DIR = RUTA.parent
```

**Extracto — parsing None-safe** (`_extraer_cgm.py` líneas 42–50): el proveedor simulado debe reproducir esta tolerancia al leer el JSON (celdas TTC `None`/`0`):

```python
def num(valor):
    """None-safe: conserva números, convierte strings numéricos, marca faltantes."""
    if valor is None:
        return None
    if isinstance(valor, (int, float)):
        return valor
    try:
        return float(str(valor).replace(",", "."))
    except (ValueError, TypeError):
        return None
```

**Extracto — normalización de catálogo** (`_extraer_cgm.py` líneas 20–40): los 6 actores y sus nombres canónicos (con tilde) ya están normalizados en la fuente — `proveedor.py` NO re-normaliza, solo mapea a IDs:

```python
ACTOR_NORMALIZADO = {
    "automovil": "Automóvil",
    "automóvil": "Automóvil",
    "motocicleta": "Motocicleta",
    "camion": "Camión",
    "camión": "Camión",
    "bicicleta": "Bicicleta",
    "bus": "Bus",
    "van": "Van",
}
```

**Metadatos de advertencia** (JSON líneas 2–3, patrón a conservar en logs/documentación de ingesta): `"_advertencia": "DATOS DE EJEMPLO / SIMULADOS — no presentar como cifras oficiales..."` — el proveedor simulado expone esta advertencia en su `nombre()`/metadatos (coherente con D-09).

#### `backend/app/services/generador.py` (service, batch/transform)

**Análogo:** ninguno (la lógica es nueva) — el estilo Python copia de `_extraer_cgm.py` (funciones puras, diccionarios como estructuras intermedias, constantes con nombre en mayúsculas). **Convención que establece:** solo stdlib (`random`, `datetime`, `statistics`) — sin numpy (D-02, "Don't Hand-Roll"); constantes de calibración documentadas en el propio módulo y explicadas en `docs/datos/generador.md`.

Algoritmo en 5 pasos (RESEARCH.md Pattern 3): (1) reparto de eventos por actor proporcional a `volumen`; (2) PET ~ lognormal con media = `ttc_segundos` del actor, σ≈0,5–0,7; (3) horas pico como mezcla de 3 gaussianas discretas (mañana/mediodía/tarde ~35/25/40); (4) coherencia con ranking de peligrosidad **derivado** (el JSON trae `ranking_peligrosidad_intersecciones: []`); (5) expansión feb–oct 2026 con ruido ±10%. **Muestra proporcional** (~400–800 eventos/intersección/mes), NO el volumen total (~1,5 M sería inviable) — Supuesto A1, confirmar en el plan.

#### `backend/app/services/ingesta.py` (service, batch)

**Análogo:** ninguno — RESEARCH.md Pattern 4. **Convención que establece:** un único servicio con `cargar`/`purgar`/`recargar`, expuesto DOS veces (CLI `uv run python -m app.ingesta cargar` y endpoints); todo-o-nada dentro de una transacción (D-11); purgar borra solo filas con `es_simulado=TRUE` (los catálogos se recargan); registra en `registro_ingesta` (alimenta el resumen D-20).

### Backend — routers y pruebas

#### `backend/app/routers/{admin_ingesta,catalogos,eventos}.py` (router, request-response)

**Análogo:** ninguno — RESEARCH.md Pattern 4. **Convención que establece:** routers por dominio con prefijos `/api/admin`, `/api`; validación por Pydantic en query/body; paginación `offset`/`limit` (patrón del tutorial oficial); respuestas JSON planas en español.

| Método | Ruta | Propósito |
|--------|------|-----------|
| GET | `/api/admin/ingesta/estado` | Resumen D-20: total eventos, periodo, fuente, última ingesta |
| POST | `/api/admin/ingesta` | Cargar (idempotente: rechaza si ya hay datos de esa fuente) |
| DELETE | `/api/admin/ingesta` | Purgar simulados |
| POST | `/api/admin/ingesta/recargar` | Purgar + cargar en una llamada |
| GET | `/api/intersecciones`, `/api/actores` | Catálogos (D-15, reutilizados en Fase 2) |
| GET | `/api/eventos?interseccion_id=&actor_id=&offset=&limit=` | Listado paginado |
| GET | `/api/health` | Verificación simple |

**Marcación simulado visible en API** (D-09; RESEARCH.md Code Example de test):

```python
def test_ingesta_y_estado(cliente):
    r = cliente.post("/api/admin/ingesta")
    assert r.status_code == 201
    estado = cliente.get("/api/admin/ingesta/estado").json()
    assert estado["total_eventos"] > 0
    assert estado["fuente"] == "simulado"
    assert estado["es_simulado"] is True   # D-09: marcación visible en API
```

#### `backend/tests/{conftest,test_calibracion,test_api}.py` (test)

**Análogo:** ninguno — RESEARCH.md Code Examples. **Convención que establece:** fixtures con SQLite temporal en `tmp_path` + override de `get_session`; `TestClient` de httpx; la calibración se verifica por **promedios y proporciones**, no por conteos absolutos (Pitfall 5):

```python
def test_media_pet_por_actor_coincide_con_ttc(proveedor_simulado):
    eventos = proveedor_simulado.cargar_eventos()
    por_actor = agrupar(eventos, clave=lambda e: e.actor_principal)
    for actor, evs in por_actor.items():
        ttc_objetivo = ttc_de(actor, proveedor_simulado.agregados)
        assert media(e.pet_segundos for e in evs) == pytest.approx(ttc_objetivo, rel=0.03)
# + test_proporcion_actores_sigue_volumen (±2%) y test_interseccion_mas_peligrosa_tiene_mas_criticos (D-06)
```

### Scripts, frontend y raíz

#### `scripts/descargar_clips.py` (utility, file-I/O)

**Análogo parcial:** `_extraer_cgm.py` (estructura de script re-ejecutable: docstring con uso, constantes de ruta arriba, `if __name__ == "__main__": main()`). **Convención que establece:** script con `uv run`, destino `backend/static/clips/` (D-23), idempotente, NO versiona los clips (D-24); acredita las fuentes en `docs/operacion/README.md` (D-21).

#### `frontend/vite.config.ts` (config)

**Análogo:** ninguno — RESEARCH.md Pattern 5 (vite.dev/config/server-options.html). **Convención que establece:** proxy de dev para `/api` y `/media` (cero CORS en dev):

```typescript
// frontend/vite.config.ts
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': 'http://localhost:8000',
      '/media': 'http://localhost:8000',
    },
  },
})
```

#### `frontend/src/main.tsx`, `components/Layout.tsx`, `pages/{Inicio,Admin}.tsx` (component)

**Análogo:** ninguno en código — el HTML del PMV es **referencia visual/lingüística únicamente** (no copiar su JS/CSS; el front usa Bootstrap 5, D-19). **Convención que establece:** TypeScript `strict: true` desde el día 1 (D-01); React Router con rutas `/` y `/admin`; textos en español de Colombia.

**Extractos visuales del PMV** (`Idea/Context/Panel de Decision - PMV interactivo.html`):

- Idioma y tono (líneas 2, 6): `<html lang="es">`, título institucional "… ENRUTA / Secretaría de Movilidad de Cali". El nombre de la fuente en la app es "Plataforma central CGM Cali y analítica de tráfico" — jamás "Vialyzer" (restricción de marca).
- Foco visible (líneas 29–31) — requisito de accesibilidad que Bootstrap cubre pero conviene verificar:

```css
button:focus-visible, a:focus-visible, select:focus-visible, textarea:focus-visible, input:focus-visible{
  outline:3px solid var(--focus); outline-offset:2px;
}
```

- Paleta institucional (líneas 10–22): `--ink:#0F2340`, `--cloud:#F3F6FA`, semáforo `--red:#C7402F / --amber:#B9791A / --teal:#146356` con fondos suaves — traducir a variables CSS propias junto a Bootstrap.
- Navegación por pestañas (líneas 282–284): `Resumen` / `Seguimiento` — el cascarón reserva esa estructura de nav para fases 2–4.
- Descargo de simulación (línea 291): "⚠ Prototipo de validación. Los corredores, cifras y nombres son **simulados**…" — antecedente lingüístico del criterio D-09 (interfaz limpia; Melissa lo explica verbalmente). El rótulo "CLIP DE DEMOSTRACIÓN" del reproductor se implementa en Fase 3 (D-10).
- Aviso de fuente de video (línea 479): `"Video analítica / fuente disponible para el piloto (a confirmar…)"` — coherente con `video_url` por referencia (D-23).

#### `frontend/src/api/cliente.ts` (api client, request-response)

**Análogo:** ninguno. **Convención que establece:** `fetch` nativo tipado (sin axios — retirado por RESEARCH.md), funciones por endpoint, tipos compartidos con `schemas/api.py`.

#### `package.json` (raíz) y `.gitignore`

**Análogo:** ninguno — RESEARCH.md Code Example. **Convención que establece:** comando único de pruebas y de dev desde la raíz:

```jsonc
// package.json (raíz)
{
  "scripts": {
    "test": "npm --prefix frontend test -- --run && uv run --directory backend pytest",
    "dev:backend": "uv run --directory backend fastapi dev",
    "dev:frontend": "npm --prefix frontend run dev"
  }
}
```

`.gitignore` (D-24): `backend/static/clips/`, `backend/data/`, `node_modules/`, `.venv/`, `frontend/dist/`. **NO ignorar** `Idea/` (material fuente que debe quedar versionado).

#### `docs/**` (operacion, datos/generador, adr, manuales)

**Análogo parcial:** `Idea/Context/Datos/README.md` — estilo documental del proyecto: español, tablas de campos, hallazgos numerados, advertencias con "⚠". **Convención que establece:** documentación extensa en el repo (D-26); manuales solo esqueleto (D-27); ADR breve por decisión técnica — el primero debe documentar `/admin` sin autenticación como brecha transitoria con cierre en Fase 5 (seguridad ASVS L1).

## Shared Patterns (aplican a varios archivos)

### Validación de entrada — Pydantic v2 en toda la frontera
**Fuente:** RESEARCH.md "Don't Hand-Roll" + ASVS V5. **Aplicar a:** todos los routers y `schemas/`.
Nunca validar campos a mano; Pydantic valida query/body y SQLAlchemy parametriza consultas (nunca f-string SQL).

### Tolerancia a faltantes en datos CGM
**Fuente:** `_extraer_cgm.py` (`num()`, líneas 42–50) + `Datos/README.md` hallazgo 5 + Pitfalls 3–4. **Aplicar a:** `providers/simulado_cgm.py`, `services/generador.py`, `models/agregados.py`.
`ttc_segundos` nullable; iterar solo periodos con `es_promedio != true`; PET mínimo > 0 (clamp ~0,05 s); nunca `TypeError` por `None`.

### Marcación "simulado" end-to-end
**Fuente:** D-09/D-11 + JSON `_advertencia` (líneas 2–3). **Aplicar a:** `models/evento.py`, `services/ingesta.py`, routers de admin.
`es_simulado` NOT NULL default TRUE en BD y expuesto en API; fuentes todo-o-nada (purgar solo borra simulados); sin banner global ni etiqueta por evento en la UI.

### `video_url` por referencia
**Fuente:** D-23 + seguridad (SSRF). **Aplicar a:** `models/evento.py`, proveedor, front.
Almacenar solo ruta relativa bajo `/media/` (ej. `/media/clips/carrera56-calle9.mp4`) o URL de dominio conocido; el front solo la usa en `<video src>`.

### Español de Colombia + accesibilidad básica
**Fuente:** HTML PMV (líneas 2, 29–31, 291) + restricciones del proyecto. **Aplicar a:** todo el frontend y documentación exportada.
`lang="es"`, foco visible, contraste, responsive; nombre de la fuente = "Plataforma central CGM Cali y analítica de tráfico" (nunca "Vialyzer").

### Sin instalaciones de sistema
**Fuente:** D-02 + "Don't Hand-Roll". **Aplicar a:** todas las dependencias nuevas.
uv/npm portables, SQLite de stdlib, stdlib de Python antes que dependencias nuevas (sin numpy, sin axios, sin CORS middleware en dev).

## No Analog Found

Archivos sin análogo en el codebase (el planner debe apoyarse en RESEARCH.md — Patterns 1–5, Code Examples y Pitfalls — y en los patrones de librería que la research citó de docs oficiales):

| Archivo | Rol | Data Flow | Razón |
|------|------|-----------|--------|
| `backend/app/main.py`, `config.py`, `db.py` | controller/config/infra | request-response | Greenfield total; RESEARCH.md trae el código oficial completo |
| `backend/app/models/*.py` | model | CRUD/batch | Primeros modelos ORM del proyecto; diseño ya dado en RESEARCH.md Pattern 2 |
| `backend/app/schemas/api.py` | schema | request-response | Primeros DTO de API |
| `backend/app/services/{generador,ingesta}.py` | service | batch | Lógica nueva (calibración y orquestación); estilo Python copiar de `_extraer_cgm.py` |
| `backend/tests/*` | test | — | Primera suite del proyecto |
| `frontend/src/**` (entry, Layout, pages, api) | component/api client | request-response | Primer código React; referencia visual = HTML PMV (no código) |
| `.gitignore`, `package.json` raíz | config | — | Primeros archivos de toolchain raíz |

## Metadata

**Alcance de búsqueda de análogos:** todo el workspace (`Idea/**`, `.planning/**`, raíz). Confirmado con `list_dir` + `grep_search` + `git ls-files`: no existe código de aplicación.
**Archivos escaneados:** 8 (2 planning, 4 datos/referencia, 1 HTML, 1 estado git).
**Estado git:** solo `01-RESEARCH.md` trackeado; `Idea/` sin trackear pero no ignorada (sin `.gitignore` aún) — el plan debe commitear el material fuente y crear el `.gitignore` (D-24).
**Fecha de extracción de patrones:** 2026-11-16




