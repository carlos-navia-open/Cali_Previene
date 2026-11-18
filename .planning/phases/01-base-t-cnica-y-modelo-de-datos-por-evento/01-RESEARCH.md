# Phase 1: Base técnica y modelo de datos por evento - Research

**Researched:** 2026-11-16
**Domain:** Backend FastAPI + SQLite + generador de eventos sintéticos calibrados + frontend React/Vite (cascarón y página de ingesta)
**Confidence:** HIGH (stack y patrones verificados contra docs oficiales y registro de paquetes; calibración estadística con decisiones de diseño marcadas)

## Summary

La Fase 1 es greenfield sobre un stack ya fijado (D-01): FastAPI + SQLite + SQLAlchemy en el backend, React + Vite + TypeScript + Bootstrap 5 en el frontend, uv y npm como gestores, sin Docker. El riesgo técnico real no es el CRUD sino tres piezas: (1) el **modelo de datos por evento** con tablas de referencia (5 intersecciones, 6 actores) y tablas de agregados (D-15, D-18); (2) el **generador de eventos sintéticos calibrado** contra los agregados del JSON CGM, defendible en la tesis (D-04..D-07); y (3) la **interfaz `ProveedorEventos`** con conmutación por configuración (DATA-03, D-12), que es la frontera que hace intercambiable la fuente.

La investigación verificó contra documentación oficial: el patrón de sesión por request y `create_all` de FastAPI/SQLAlchemy (`check_same_thread=False` para SQLite) [CITED: fastapi.tiangolo.com/tutorial/sql-databases/], el montaje de archivos estáticos con `StaticFiles` y el nuevo helper `app.frontend()` para SPAs [CITED: fastapi.tiangolo.com/tutorial/static-files/], y el proxy de desarrollo de Vite `server.proxy` [CITED: vite.dev/config/server-options.html]. Las versiones actuales de todos los paquetes se verificaron contra npm y PyPI (ver tablas abajo).

**Recomendación principal:** SQLAlchemy 2.0 ORM tipado (no SQLModel) con `create_all` en lifespan (sin Alembic en esta fase), `ProveedorEventos` como ABC con DTOs Pydantic donde la implementación simulada ejecuta internamente el generador calibrado, ingesta expuesta por CLI y por endpoints `/api/admin/ingesta`, y en desarrollo Vite con proxy `/api` + `/media` hacia FastAPI (sin CORS). El volumen de eventos generados debe ser una **muestra proporcional**, no el total del Excel (~1,5 M eventos sería inviable para una demo) — ver Supuestos A1.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- **D-01:** Stack: Python + FastAPI (backend), SQLite (BD archivo local), React + Vite + TypeScript + Bootstrap 5 (frontend), uv para backend y npm para frontend. Sin Docker.
- **D-02:** Equipo de Melissa es empresarial y **no permite instalar software** (ni Docker ni PostgreSQL como servicio). Toolchain verificado: Node v22.15.0, npm 10.9.2, uv 0.13.8, Python 3.11.9, git 2.54.0.
- **D-03:** SQLite suficiente para el piloto; migración a PostgreSQL trivial por la capa de datos desacoplada.
- **D-04:** Eventos individuales sintéticos **calibrados** contra los agregados del JSON CGM: promedios de TTC y volúmenes por intersección×periodo×actor coinciden con el ejemplo. PET distribuido alrededor del TTC del actor.
- **D-05:** Distribución temporal con horas pico (mañana/tarde/noche).
- **D-06:** Coherencia con el ranking de peligrosidad CGM: la intersección más peligrosa del Excel queda con los eventos más críticos.
- **D-07:** Expansión a más meses (ej. feb–oct 2026) y más eventos por periodo, manteniendo patrones. Solo las 5 intersecciones SAST.
- **D-08:** Clips de ~10 segundos ANTES del casi-accidente.
- **D-09:** Bandera `es_simulado` en cada evento (BD y API). Sin banner global ni etiqueta por evento en la UI.
- **D-10:** Rótulo "CLIP DE DEMOSTRACIÓN" dentro del reproductor se mantiene (VIDEO-02).
- **D-11:** Fuentes todo-o-nada: al llegar datos reales, los simulados se eliminan de la BD.
- **D-12:** `ProveedorEventos`: simulado = Excel/JSON CGM; real = futura API. Conmutador por configuración.
- **D-13:** Ingesta por comando CLI **y** ejecutable desde la interfaz.
- **D-14:** Página de ingesta permite cargar y purgar/recargar desde la UI, sin terminal.
- **D-15:** Seed carga eventos + catálogos de referencia (5 intersecciones y 6 actores como tablas propias).
- **D-16:** Evento con `actor_principal` y `actor_secundario` opcional.
- **D-17:** Priorización (Fase 2) usa solo el actor principal.
- **D-18:** Tablas de agregados con indicadores del JSON CGM (verificación de calibración + línea base Fase 4).
- **D-19:** Cascarón completo desde ya: marca "Cali Previene", navegación, Bootstrap 5; página de ingesta bajo `/admin`.
- **D-20:** Página de ingesta con resumen de estado (cuántos eventos, periodo, fuente).
- **D-21:** Clips de bancos libres de derechos (Pexels/Pixabay), acreditados en README.
- **D-22:** 3–5 clips, uno por intersección (asignación fija).
- **D-23:** Clips en carpeta estática del backend (`backend/static/clips/`); `video_url` por referencia.
- **D-24:** Clips NO versionados en git; script los descarga al montar el proyecto.
- **D-25:** pytest (backend) + Vitest/Testing Library (frontend), comando único desde la raíz.
- **D-26:** Documentación extensa en el repo (README operación, guía de datos, ADRs, OpenAPI, manuales).
- **D-27:** Manuales de usuario: estructura + esqueleto en `docs/` en Fase 1.

### the agent's Discretion
- Mecanismo concreto del conmutador de fuente (variable de entorno vs archivo de configuración).
- Estructura interna de carpetas dentro de `backend/` y `frontend/`.
- Detalles del algoritmo de calibración (distribución estadística del PET alrededor del TTC).
- Convenciones REST de la API (naming, paginación).

### Deferred Ideas (OUT OF SCOPE)
- Conector real vía API de la plataforma CGM.
- Ingesta automática programada (scheduler).
- Intersecciones adicionales fuera de las 5 SAST.
- Migración a PostgreSQL.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| DATA-01 | Ingesta de eventos nearness (intersección, fecha/hora, PET, actores) desde la Plataforma CGM | Proveedor simulado que lee `Idea/Context/Datos/datos-cgm-jun-ago-2026.json`, generador calibrado que expande agregados → eventos individuales, expuesto por CLI (D-13) y por endpoints `/api/admin/ingesta` (D-14) |
| DATA-02 | Modelo de datos nace del evento nearness: intersección, fecha/hora, PET, actores, video_url | Tabla `evento_nearness` con FKs a `interseccion` y `actor_vial`, índices para la priorización de Fase 2 (ver Modelo de datos) |
| DATA-03 | Datos simulados marcados con fuente intercambiable sin rehacer interfaz | Bandera `es_simulado` NOT NULL default TRUE (D-09/D-11), ABC `ProveedorEventos` con factory por variable de entorno (D-12), video_url por referencia (D-23) |
</phase_requirements>

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Generación de eventos sintéticos calibrados | API/Backend (Python) | — | D-04: las reglas de calibración deben ser auditables y reproducibles; nunca en el navegador |
| Contrato `ProveedorEventos` y conmutador | API/Backend (Python) | — | Única frontera de ingesta (DATA-03); el front no sabe qué fuente opera |
| Persistencia del evento nearness y agregados | Database/Storage (SQLite) | API/Backend (SQLAlchemy) | Modelo relacional simple, archivo local, sin servicio instalado (D-02) |
| Ingesta CLI | API/Backend (Python) | — | Comando `uv run` sobre el mismo servicio de ingesta que la UI (D-13) |
| Página de ingesta `/admin` + resumen de estado | Frontend (React) | API/Backend (endpoints) | D-14/D-19: UI llama a endpoints; la lógica vive en el backend |
| Cascarón (marca, navegación, Bootstrap) | Frontend (React) | — | D-19; se reutiliza en fases 2–5 |
| Servir clips demo | API/Backend (StaticFiles) | — | D-23: carpeta estática del backend; `video_url` es una referencia |
| Servir build de producción del SPA | API/Backend (StaticFiles / `app.frontend()`) | — | Un solo proceso para la demo sin Node en producción |

## Standard Stack

### Core (backend)
| Library | Versión verificada | Purpose | Why Standard |
|---------|---------|---------|--------------|
| fastapi | 0.163.1 [VERIFIED: PyPI] | API REST + OpenAPI/Swagger automático (D-26) | Estándar de facto Python; docs oficiales cubren todo lo que esta fase necesita |
| uvicorn | 0.54.0 [VERIFIED: PyPI] | Servidor ASGI | El recomendado por FastAPI; `fastapi dev` lo incluye |
| sqlalchemy | 2.1.8 [VERIFIED: PyPI] | ORM tipado (`DeclarativeBase`, `Mapped[...]`, `mapped_column`) | Decisión D-01; estilo 2.0 tipado elimina el desdoble de modelos |
| pydantic | 2.14.3 [VERIFIED: PyPI] | Validación y esquemas de API (DTOs) | Núcleo de FastAPI; valida query params y bodies |
| pydantic-settings | 2.16.3 [VERIFIED: PyPI] | Configuración por variables de entorno (conmutador de fuente D-12) | Extensión oficial de Pydantic para `Settings` con `.env` |
| pytest | 9.2.0 [VERIFIED: PyPI] | Framework de pruebas backend (D-25) | Estándar; fixtures para BD temporal |
| httpx | 0.28.1 [VERIFIED: PyPI] | Cliente de pruebas de la API (`TestClient`) | Requerido por `fastapi.testclient.TestClient` |
| alembic | 1.20.1 [VERIFIED: PyPI] | Migraciones | **NO en Fase 1** — ver decisión abajo |

### Core (frontend)
| Library | Versión verificada | Purpose | When to Use |
|---------|---------|---------|-------------|
| react / react-dom | 19.3.1 [VERIFIED: npm] | UI del cascarón | Base |
| vite | 8.3.8 [VERIFIED: npm] | Dev server + build | Base |
| @vitejs/plugin-react | 6.3.0 [VERIFIED: npm] | HMR de React | Base |
| typescript | 7.0.2 [VERIFIED: npm] | Contrato de código desde el día 1 (D-01) | `strict: true` |
| bootstrap | 5.3.9 [VERIFIED: npm] | Componentes accesibles listos (D-19) | Import de CSS + bundle JS |
| react-router-dom | 7.18.5 [VERIFIED: npm] | Navegación del cascarón (`/`, `/admin`) | Rutas base |
| vitest | 5.1.0 [VERIFIED: npm] | Runner de pruebas front (D-25) | Con `environment: 'jsdom'` |
| @testing-library/react | 16.3.3 [VERIFIED: npm] | Pruebas de componentes | Consulta por rol/accesibilidad |
| @testing-library/jest-dom | 16.3.3 → 31.0.1 jsdom [VERIFIED: npm] | Matchers + DOM simulado | Vitest config |

**Nota sobre majors muy nuevos:** Vite 8 y TypeScript 7 son releases recientes (TS 7 es la reescritura en Go). Para un MVP con tesis, el plan puede fijar (pin) una versión menor anterior si aparecen fricciones de ecosistema; la versión verificada hoy es la de arriba. → Supuestos A7.

**Instalación:**
```bash
# backend/
uv add fastapi "uvicorn[standard]" sqlalchemy pydantic pydantic-settings
uv add --dev pytest httpx
# frontend/
npm create vite@latest frontend -- --template react-ts
npm install bootstrap react-router-dom
npm install -D vitest jsdom @testing-library/react @testing-library/jest-dom
```

**Alembic vs `create_all` (decisión recomendada):** en Fase 1 usar `Base.metadata.create_all(engine)` al arrancar [CITED: fastapi.tiangolo.com/tutorial/sql-databases/ — el tutorial oficial hace exactamente esto y remite a Alembic "for production"]. Razones: (1) la BD es desechable por diseño — purgar/recargar es una función del producto (D-11, D-14), así que un cambio de esquema = borrar el `.db` y re-ingestar; (2) no hay datos reales que migrar todavía; (3) Alembic añade un flujo de revisiones que no paga nada en greenfield de un archivo. Introducir Alembic en la fase donde lleguen datos reales. **No construir migraciones a mano** (ver Don't Hand-Roll).

## Package Legitimacy Audit

> Verificado con `gsd-tools query package-legitimacy check` (npm y PyPI) + consulta directa de versión a npm registry y PyPI JSON API, 2026-11-16.

| Package | Registry | Downloads | Source Repo | Verdict | Disposition |
|---------|----------|-----------|-------------|---------|-------------|
| react / react-dom | npm | ~260M/~246M semanal | github.com/facebook/react | OK | Approved |
| vite | npm | ~277M semanal | github.com/vitejs/vite | SUS (solo "too-new") | Approved — flag es heurística de frescura, repo y adopción masiva |
| typescript | npm | ~427M semanal | github.com/microsoft/TypeScript | OK | Approved |
| bootstrap | npm | ~7,5M semanal | github.com/twbs/bootstrap | SUS (solo "too-new") | Approved |
| vitest | npm | ~185M semanal | github.com/vitest-dev/vitest | SUS (solo "too-new") | Approved |
| jsdom | npm | ~157M semanal | github.com/jsdom/jsdom | SUS (solo "too-new") | Approved |
| react-router-dom | npm | ~57M semanal | github.com/remix-run/react-router | SUS (solo "too-new") | Approved |
| @testing-library/react / jest-dom | npm | ~95M/~97M semanal | github.com/testing-library | OK | Approved |
| axios | npm | ~143M semanal | github.com/axios/axios | SUS (solo "too-new") | **REMOVED de la recomendación** — el `fetch` nativo basta; menos dependencia |
| fastapi | PyPI | n/d (PyPI no expone descargas) | github.com/fastapi/fastapi | SUS (too-new + unknown-downloads) | Approved — canónico, repo oficial |
| sqlalchemy | PyPI | n/d | www.sqlalchemy.org | SUS (too-new + unknown-downloads) | Approved — canónico |
| uvicorn, pydantic, pydantic-settings, pytest, httpx, alembic | PyPI | n/d | repos oficiales verificados | SUS (unknown-downloads) | Approved — todos canónicos con repos oficiales |

**Packages removed due to [SLOP] verdict:** ninguno.
**Packages flagged as suspicious [SUS]:** todos los flags son por frescura de release ("too-new") o por ausencia de estadísticas de descargas en PyPI (PyPI no publica descargas semanales vía API JSON); ningún paquete carece de repositorio oficial. No se requiere `checkpoint:human-verify` adicional, pero axios se retira de la recomendación (fetch nativo).
**Sin postinstall scripts sospechosos** en ningún paquete verificado.

## Architecture Patterns

### System Architecture Diagram

```mermaid
flowchart LR
    subgraph Fuente["Fuentes de datos"]
        JSON["JSON/CSV CGM<br/>(jun-ago 2026, agregados)"]
        APIF["Futura API CGM<br/>(eventos reales)"]
    end

    subgraph Backend["FastAPI (backend/)"]
        Prov["ProveedorEventos (ABC)<br/>+ factory por config"]
        Sim["ProveedorSimuladoCGM<br/>+ GeneradorCalibrado"]
        Ingesta["Servicio de Ingesta<br/>(cargar / purgar / recargar)"]
        ORM["SQLAlchemy ORM<br/>(modelos evento/agregados)"]
        APIr["Routers:<br/>/api/admin/ingesta, /api/catalogos, /api/eventos"]
        Est["StaticFiles<br/>/media/clips, / (SPA)"]
        DB[("SQLite<br/>cali_previene.db")]
    end

    subgraph Frontend["React + Vite (frontend/)"]
        Shell["Cascarón Cali Previene<br/>(marca, nav, Bootstrap)"]
        Admin["Página /admin<br/>(ingesta + resumen estado)"]
    end

    JSON --> Sim
    APIF -.-> Prov
    Sim --> Prov
    Prov --> Ingesta
    Ingesta --> ORM --> DB
    APIr --> DB
    Shell --> Admin
    Admin -- "fetch /api/..." --> APIr
    Shell -- "dev: proxy /api,/media<br/>prod: mismo origen" --> Est
    Est --> DB
```

Lectura del flujo principal: el JSON CGM alimenta al proveedor simulado → el generador calibrado expande agregados a eventos → el servicio de ingesta persiste todo en SQLite → la página `/admin` dispara y verifica la ingesta por API → las consultas `/api/eventos` y `/api/catalogos` quedan listas para el tablero de la Fase 2.

### Recommended Project Structure

```
backend/
├── pyproject.toml          # uv; deps y [tool.pytest.ini_options]
├── app/
│   ├── main.py             # FastAPI, lifespan (create_all), mounts estáticos, routers
│   ├── config.py           # Settings(pydantic-settings): FUENTE_EVENTOS, rutas, BD
│   ├── db.py               # engine, get_session (dependencia), create_all
│   ├── models/             # ORM: interseccion.py, actor_vial.py, evento.py, agregados.py
│   ├── schemas/            # Pydantic: DTOs de API y del proveedor
│   ├── providers/
│   │   ├── base.py         # ProveedorEventos (ABC)
│   │   ├── simulado_cgm.py # lee JSON + GeneradorCalibrado
│   │   └── factory.py      # get_proveedor() según Settings
│   ├── services/
│   │   ├── ingesta.py      # cargar/purgar/recargar + registro_ingesta
│   │   └── generador.py    # distribución PET, horas pico, expansión meses
│   └── routers/
│       ├── admin_ingesta.py
│       ├── catalogos.py
│       └── eventos.py
├── static/clips/           # D-23 (en .gitignore, D-24)
├── tests/                  # pytest: modelos, ingesta, API, calibración
└── data/                   # cali_previene.db (gitignore)
frontend/
├── src/
│   ├── pages/{Inicio,Admin}.tsx
│   ├── components/         # Layout, navegación, marca
│   ├── api/                # cliente fetch tipado + tipos compartidos
│   └── test/               # setup Vitest
├── vite.config.ts          # proxy /api y /media → :8000
└── package.json
scripts/
└── descargar_clips.py      # D-24: descarga clips Pexels/Pixabay a backend/static/clips
docs/
├── operacion/README.md     # D-26: montar, cargar datos, respaldar BD
├── datos/generador.md      # D-26: cómo funciona y cómo se calibra el simulador
├── adr/                    # ADRs breves (D-26)
└── manuales/               # D-27: esqueletos
```

### Pattern 1: `ProveedorEventos` — frontera única de ingesta (DATA-03, D-12)

**What:** ABC con DTOs Pydantic; la implementación simulada lee los agregados CGM y ejecuta internamente el generador. El conmutador es una variable de entorno leída por `pydantic-settings` (a discreción del agente, D-12).
**When to use:** toda escritura de eventos/agregados/catálogos a la BD pasa por aquí; ningún router ni script toca la fuente directamente.

```python
# backend/app/providers/base.py
from abc import ABC, abstractmethod
from app.schemas.proveedor import (
    InterseccionDTO, ActorVialDTO, AgregadoDTO, EventoDTO,
)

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

```python
# backend/app/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    fuente_eventos: str = "simulado"     # D-12: conmutador por configuración
    database_url: str = "sqlite:///./data/cali_previene.db"
    clips_dir: str = "static/clips"

def get_proveedor(settings: Settings) -> ProveedorEventos:
    if settings.fuente_eventos == "simulado":
        from app.providers.simulado_cgm import ProveedorSimuladoCGM
        return ProveedorSimuladoCGM()
    raise ValueError(f"Fuente no soportada: {settings.fuente_eventos}")
```

**Decisión de contrato:** `cargar_eventos()` devuelve eventos individuales ya generados — así el conector real (API CGM) implementa la misma interfaz sin que el generador exista en su camino. El generador es un detalle interno del proveedor simulado.

### Pattern 2: Modelo de datos por evento (DATA-02, D-15, D-16, D-18)

**What:** una tabla de hechos (`evento_nearness`) + dos catálogos (`interseccion`, `actor_vial`) + agregados (`periodo_agregado`, `agregado_actor`) + control de ingesta (`registro_ingesta`).
**When to use:** es el esquema completo de la Fase 1; los índices anticipan la regla de priorización de Fase 2 (actor principal → PET ascendente → recurrencia, D-17).

```python
# backend/app/models/evento.py  (SQLAlchemy 2.0 tipado) — diseño, verificado contra JSON CGM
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

Catálogos (D-15) — valores verificados textualmente de los datos fuente:

- **Intersecciones (5)** [VERIFIED: Idea/Context/Datos/datos-cgm-jun-ago-2026.json:72,231,390,549,708]: `"Carrera 56 - Calle 9"`, `"Calle 5 - Carrera 80"`, `"Calle 9 - Carrera 50"`, `"Calle 25 - Avenida 2N"`, `"Calle 6 - Carrera 29"`.
- **Actores viales (6)** con `peso_relativo` [VERIFIED: datos-cgm-jun-ago-2026.json, `pesos_severidad_actores`]: `Camión 2.2`, `Bus 2`, `Van 1.3`, `Automóvil 1`, `Motocicleta 0.8`, `Bicicleta 0.25`.
- **Periodos reales por intersección:** `2026-06-11 → 2026-07-10` y `2026-07-11 → 2026-08-10`, más un tercer periodo `es_promedio: true` [VERIFIED: datos-cgm-jun-ago-2026.json:708-878]. **El promedio NO genera eventos** — es derivado, no fuente.
- **Campos por actor en cada periodo:** `volumen`, `velocidad_kmh`, `ttc_segundos`, `peso_relativo` [VERIFIED: datos-cgm-jun-ago-2026.csv línea 1: `interseccion,periodo,fecha_inicio,fecha_fin,actor,volumen,velocidad_kmh,ttc_segundos,peso_relativo`].
- **Calidad de datos:** hay TTC faltantes (Bicicleta en Calle 5 jul-ago, Calle 25 jun-jul y Calle 25 jul-ago — 3 celdas null [VERIFIED: datos-cgm-jun-ago-2026.json:316,583,634]) y una TTC=0 (Calle 25, promedio Bicicleta) → `ttc_segundos` nullable en `agregado_actor`; el generador salta celdas faltantes y nunca produce PET ≤ 0.
- **`ranking_peligrosidad_intersecciones` viene VACÍO en el JSON** [VERIFIED: datos-cgm-jun-ago-2026.json, clave `ranking_peligrosidad_intersecciones`: `[]`] → el índice de peligrosidad para D-06 debe **derivarse** de las métricas (ver sección Calibración). → Supuesto A4.

`registro_ingesta` (para el resumen D-20): `id, fecha_ingesta, fuente, proveedor, total_eventos, periodo_inicio, periodo_fin, exito`.

### Pattern 3: Generador calibrado (D-04..D-07) — enfoque estadístico defendible

**What:** expandir agregados → eventos individuales en 4 pasos determinísticos-documentados, usando solo la librería estándar (`random`, `datetime`, `statistics`):

1. **Reparto de eventos por actor (D-04):** para cada intersección × periodo real, tomar `total_near_misses` del periodo y repartirlo entre los 6 actores **proporcionalmente a su `volumen`**. Así la mezcla de actores generada replica la mezcla vehicular real (Automóvil y Motocicleta dominan: volúmenes ~615k vs ~233k en Carrera 56 P1 [VERIFIED: JSON]).
2. **PET alrededor del TTC del actor (D-04):** muestrear PET de una **lognormal** con media = `ttc_segundos` del actor (PET es no negativa y con cola derecha; lognormal es la elección estándar para tiempos). Para media μ y forma σ: `mu_ln = ln(μ) - σ²/2`. Calibrar σ ≈ 0,5–0,7 para que quede una fracción razonable de eventos críticos (PET < 1 s) coherente con TTC ~2,1–3,9 s [VERIFIED rango: JSON]. Justificación por escrito en `docs/datos/generador.md` (tesis). → Supuesto A5.
3. **Distribución temporal con horas pico (D-05):** mezcla de tres gaussianas discretas sobre la hora del día — pico mañana ~7–9, mediodía ~12–14, tarde/noche ~17–19 (proporciones p. ej. 35/25/40) — más minuto/segundo uniformes, y fecha uniforme dentro del periodo. Pesos ajustables como constantes documentadas.
4. **Coherencia de ranking (D-06):** derivar el índice de peligrosidad por intersección con las fórmulas del glosario CGM [VERIFIED: JSON `glosario_calculo`]: `FACTOR VELOCIDAD = (velocidad_ponderada/30)²` y un índice que combine `total_near_misses` con severidad ponderada (pesos por volumen). Como cada intersección conserva sus propios TTC y volúmenes, la intersección con peores indicadores CGM produce naturalmente los PET más bajos y más eventos críticos; se **verifica con un test** que el orden de peligrosidad derivado coincide con el orden por eventos críticos generados.
5. **Expansión temporal (D-07):** repetir el patrón de los dos periodos reales sobre feb–oct 2026 (meses sintéticos), escalando volúmenes con ruido ±10% y manteniendo TTC de referencia. Sin intersecciones nuevas.

**⚠️ Decisión de volumen (Supuesto A1):** generar el total del Excel escalado a 9 meses produciría ~1,5 M de eventos (los totales reales son ~20k–42k near-misses por intersección × periodo [VERIFIED: JSON `total_near_misses`]). Para una demo SQLite esto es innecesario y lento. **Recomendación:** generar una **muestra proporcional** (p. ej. 400–800 eventos/intersección/mes, ~30–50k totales) y calibrar por **promedios y proporciones**, no por conteos absolutos: el test de calibración compara la media de PET por actor vs `ttc_segundos` (tolerancia ±3%) y la proporción de actores vs `volumen` (±2%), no el número bruto. Confirmar con el usuario en el plan.

### Pattern 4: Ingesta CLI + admin UI (D-13, D-14, D-20)

**What:** un único `ServicioIngesta` con tres operaciones (`cargar`, `purgar`, `recargar`) expuesto dos veces: como comando CLI (`uv run python -m app.ingesta cargar`) y como endpoints. Todo-o-nada dentro de una transacción (D-11): purgar borra solo eventos/ingesta con `es_simulado=TRUE` (los catálogos se recargan).

API sugerida (convención a discreción del agente):
| Método | Ruta | Propósito |
|--------|------|-----------|
| GET | `/api/admin/ingesta/estado` | Resumen D-20: total eventos, periodo, fuente, última ingesta |
| POST | `/api/admin/ingesta` | Cargar (idempotente: rechaza si ya hay datos de esa fuente, sugiere recargar) |
| DELETE | `/api/admin/ingesta` | Purgar simulados |
| POST | `/api/admin/ingesta/recargar` | Purgar + cargar en una llamada |
| GET | `/api/intersecciones`, `/api/actores` | Catálogos (Fase 2 los reutiliza, D-15) |
| GET | `/api/eventos?interseccion_id=&actor_id=&offset=&limit=` | Listado paginado (offset/limit [CITED: fastapi.tiangolo.com/tutorial/sql-databases/]) |
| GET | `/api/health` | Verificación simple |

### Pattern 5: Servir el SPA y los clips (D-23, D-24)

**Dev (recomendado): proxy de Vite, sin CORS.** En `vite.config.ts`, `server.proxy` enruta `/api` y `/media` al backend [CITED: vite.dev/config/server-options.html — "Any requests whose request path starts with that key will be proxied to the specified target"]:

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

**Prod (demo sin Node):** FastAPI sirve `frontend/dist` con `StaticFiles` + ruta catch-all para client-side routing; la documentación oficial de FastAPI documenta además el nuevo helper `app.frontend()` que envuelve `StaticFiles` "with several additional advantages for frontends, like handling client-side routing" [CITED: fastapi.tiangolo.com/tutorial/static-files/] — evaluarlo en implementación y usar el fallback si la versión instalada no lo expone. → Supuesto A6.

```python
# backend/app/main.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Cali Previene", lifespan=lifespan)
app.include_router(admin_ingesta.router, prefix="/api/admin")
app.include_router(catalogos.router, prefix="/api")
app.include_router(eventos.router, prefix="/api")
app.mount("/media", StaticFiles(directory="static/clips"), name="clips")  # D-23
# al final: catch-all que sirve frontend/dist/index.html (SPA fallback)
```

`video_url` se almacena como URL relativa (`/media/clips/carrera56-calle9.mp4`) — cuando la API CGM entregue URLs absolutas, la interfaz no cambia (D-23). El reproductor añade el rótulo "CLIP DE DEMOSTRACIÓN" (D-10, VIDEO-02) en Fase 3.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Migraciones de esquema (Fase 1) | Scripts SQL de ALTER TABLE a mano | `create_all` + BD desechable (Alembic en fase de datos reales) | La BD se purga/recarga por diseño; migraciones a mano son deuda |
| Validación de entrada | ifs manuales por campo | Pydantic v2 (schemas de API) y SQLAlchemy constraints | FastAPI valida query/body automáticamente |
| Generación de números aleatorios con distribución | inventar un muestreador PET | `random.lognormvariate` / `random.gauss` (stdlib) | Estándar, auditable, sin dependencia numpy |
| Cliente HTTP del frontend | wrapper propio de XHR | `fetch` nativo tipado en `src/api/` | Menos dependencias; axios retirado |
| Pruebas de la API | servidor real en tests | `fastapi.testclient.TestClient` (httpx) | Oficial, rápido, con overrides de dependencias |
| Fechas/horas | strings parseados a mano | `datetime` + `date.fromisoformat` (el CSV trae ISO `2026-06-11`) | El formato fuente ya es ISO |
| Proxy de dev | configurar CORS + orígenes | `server.proxy` de Vite | Un solo origen en el navegador, cero CORS |

**Key insight:** el proyecto corre en una máquina sin instalaciones (D-02) — cada dependencia que se evita con stdlib/nativo es un punto menos de fricción para ENRUTA al operar el proyecto.

## Common Pitfalls

### Pitfall 1: SQLite con hilos de FastAPI
**What goes wrong:** `sqlite3.OperationalError: SQLite objects created in a thread can only be used in that same thread`.
**Why it happens:** FastAPI puede atender una request en otro hilo distinto al que creó la conexión.
**How to avoid:** `create_engine(url, connect_args={"check_same_thread": False})` + una sesión por request vía dependencia con `yield` [CITED: fastapi.tiangolo.com/tutorial/sql-databases/ — "Using check_same_thread=False allows FastAPI to use the same SQLite database in different threads"].
**Warning signs:** errores intermitentes solo bajo carga o al combinar endpoints.

### Pitfall 2: usar `@app.on_event("startup")` (deprecado)
**What goes wrong:** código que sigue los ejemplos antiguos queda sobre una API deprecada y sin orden de apagado.
**Why it happens:** parte de la documentación y tutoriales antiguos aún lo muestran.
**How to avoid:** usar `lifespan` (context manager async) para `create_all` y semillas [ASSUMED: deprecación de on_event, conocimiento de entrenamiento estable].
**Warning signs:** warning `DeprecationWarning: on_event is deprecated` al arrancar.

### Pitfall 3: generar eventos desde el periodo "Promedio"
**What goes wrong:** eventos duplicados/ambiguos y calibración inflada.
**Why it happens:** el JSON trae 3 periodos por intersección y el tercero tiene `es_promedio: true` [VERIFIED: JSON].
**How to avoid:** el generador itera **solo** periodos con `es_promedio != true`; el promedio se carga en agregados (D-18) pero no genera eventos.
**Warning signs:** el total de eventos ≈ 1,5× lo esperado; tests de calibración que no cuadran.

### Pitfall 4: celdas TTC faltantes y TTC=0
**What goes wrong:** `TypeError` al muestrear con media None, o eventos con PET=0 (imposible físicamente).
**Why it happens:** el Excel CGM trae faltantes (Bicicleta en Calle 5 jul-ago, Calle 25 jun-jul y Calle 25 jul-ago — 3 celdas [VERIFIED: JSON:316,583,634]; el hallazgo 5 de Datos/README.md solo nombraba dos) y una TTC=0 en el promedio.
**How to avoid:** `ttc_segundos` nullable en `agregado_actor`; el generador omite actores sin TTC en ese periodo (o usa el TTC del otro periodo real, documentado); PET mínimo > 0 (clamp p. ej. 0,05 s).
**Warning signs:** crash en ingesta o histograma de PET con masa en 0.

### Pitfall 5: calibrar por conteos absolutos en lugar de promedios/proporciones
**What goes wrong:** si se genera el volumen completo (~1,5 M eventos) la demo se vuelve lenta; si se muestrea, un test que compare conteos absolutos contra `total_near_misses` falla.
**Why it happens:** confundir calibración de patrones con réplica de volúmenes (Supuesto A1).
**How to avoid:** tests comparan media de PET vs TTC (±3%) y proporción de actores vs volumen (±2%); documentar la decisión de muestreo en `docs/datos/generador.md`.
**Warning signs:** ingesta de minutos, archivo .db de cientos de MB, tests frágiles.

### Pitfall 6: la ruta catch-all del SPA tapa la API
**What goes wrong:** `/api/eventos` devuelve `index.html` en producción.
**Why it happens:** el fallback de client-side routing montado antes de los routers o sin excluir prefijos.
**How to avoid:** montar routers y `/media` **antes** del catch-all; excluir `/api` y `/media` en el handler; en dev, el proxy de Vite evita el problema.
**Warning signs:** la página de admin "funciona" pero las llamadas devuelven HTML.

### Pitfall 7: clips faltantes rompen la demo o el repo
**What goes wrong:** `video_url` apunta a archivos que no existen (no se versionan, D-24), o el repo pesa cientos de MB porque alguien los versionó.
**Why it happens:** olvidar el paso de descarga o el `.gitignore`.
**How to avoid:** `scripts/descargar_clips.py` en el README de operación (D-21/D-24); `backend/static/clips/` y `backend/data/` en `.gitignore`; la API y los tests no dependen de que el archivo exista (`video_url` es un string).
**Warning signs:** 404 en `/media/...` tras clonar; `git status` con binarios.

### Pitfall 8: fechas inconsistentes entre JSON/CSV y BD
**What goes wrong:** comparaciones de periodo que fallan silenciosamente.
**Why it happens:** el CSV usa fechas ISO (`2026-06-11`) [VERIFIED: CSV línea 1] y SQLite guarda datetimes como texto.
**How to avoid:** `DateTime` de SQLAlchemy con datetimes naive de hora local Colombia (sin DST — trivial); límites de periodo como `date` en `periodo_agregado`.
**Warning signs:** filtros por franja que devuelven vacío.

## Code Examples

### Sesión por request y create_all en lifespan [CITED: fastapi.tiangolo.com/tutorial/sql-databases/]

```python
# backend/app/db.py
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from collections.abc import Iterator

engine = create_engine(
    "sqlite:///./data/cali_previene.db",
    connect_args={"check_same_thread": False},  # requerido con SQLite + FastAPI
)
SessionLocal = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session
```

```python
# backend/app/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db import Base, engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)  # suficiente en Fase 1; Alembic cuando lleguen datos reales
    yield

app = FastAPI(title="Cali Previene", lifespan=lifespan)
```

### Test de calibración del generador (D-04, D-25)

```python
# backend/tests/test_calibracion.py
def test_media_pet_por_actor_coincide_con_ttc(proveedor_simulado):
    eventos = proveedor_simulado.cargar_eventos()
    por_actor = agrupar(eventos, clave=lambda e: e.actor_principal)
    for actor, evs in por_actor.items():
        ttc_objetivo = ttc_de(actor, proveedor_simulado.agregados)
        assert media(e.pet_segundos for e in evs) == pytest.approx(ttc_objetivo, rel=0.03)

def test_proporcion_actores_sigue_volumen(proveedor_simulado):
    ...  # ±2% contra volumen por intersección×periodo

def test_interseccion_mas_peligrosa_tiene_mas_criticos(proveedor_simulado):
    ...  # D-06: orden por PET<1s coincide con orden de peligrosidad derivado
```

### Test de la API con override de dependencias (D-25)

```python
# backend/tests/conftest.py
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db import get_session

@pytest.fixture
def cliente(tmp_path):
    # engine apuntando a SQLite temporal; override de get_session
    ...
    with TestClient(app) as c:
        yield c

def test_ingesta_y_estado(cliente):
    r = cliente.post("/api/admin/ingesta")
    assert r.status_code == 201
    estado = cliente.get("/api/admin/ingesta/estado").json()
    assert estado["total_eventos"] > 0
    assert estado["fuente"] == "simulado"
    assert estado["es_simulado"] is True   # D-09: marcación visible en API
```

### Comando único de pruebas desde la raíz (D-25)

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

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| `@app.on_event("startup")` en FastAPI | `lifespan` async context manager | FastAPI 0.93+ | `create_all` y seeds van en lifespan |
| Tutoriales FastAPI con SQLAlchemy clásico | Tutorial oficial usa SQLModel; SQLAlchemy 2.0 trae ORM tipado (`Mapped`, `mapped_column`) | 2023+ | Se recomienda SQLAlchemy 2.0 tipado (decisión D-01 nombra SQLAlchemy); SQLModel queda como alternativa conocida |
| `StaticFiles` + catch-all manual para SPA | `app.frontend()` oficial "handling client-side routing" | Docs actuales (2026) | Evaluar en implementación; fallback con StaticFiles si la versión no lo trae [CITED: fastapi.tiangolo.com/tutorial/static-files/] |
| Proxy dev con `http-proxy-middleware` manual | `server.proxy` nativo de Vite | Estable desde Vite 2 | Config de 5 líneas, cero CORS en dev |
| `pip install` + requirements.txt | `uv add` + `pyproject.toml` + `uv.lock` | 2024+ | Decisión D-01 ya lo fija; `uv run fastapi dev` arranca el servidor |

**Deprecated/outdated:**
- `on_event`: usar lifespan [ASSUMED].
- SQLAlchemy 1.x style (`declarative_base()`, `Column`): usar estilo 2.0 tipado.
- axios en front pequeño: `fetch` nativo basta (axios retirado de la recomendación).

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Generar **muestra proporcional** (~400–800 eventos/intersección/mes) en vez del volumen total del Excel; calibrar por promedios/proporciones | Generador calibrado | Si Melissa/asesor esperan réplica de conteos absolutos, cambiar parámetro y regenerar (barato, pero toca tests y docs) |
| A2 | `on_event` está deprecado y `lifespan` es el patrón vigente | Pitfall 2 | Bajo — solo estilo; los dos funcionan hoy |
| A3 | Detalles del estilo SQLAlchemy 2.0 tipado (`Mapped`/`mapped_column`) tomados de conocimiento de entrenamiento, no de la doc oficial en esta sesión | Modelo de datos | Bajo — sintaxis estable desde 2.0 |
| A4 | El índice de peligrosidad CGM se **deriva** de las métricas (el JSON trae `ranking_peligrosidad_intersecciones: []`); la fórmula exacta se aproxima con el glosario (FACTOR VELOCIDAD al cuadrado vs 30 km/h + totales) | Generador / D-06 | Medio — si la tesis exige la fórmula exacta del Excel, habrá que pedir el Excel completo a ENRUTA; la coherencia del ranking se mantiene igual |
| A5 | PET ~ lognormal con media = TTC del actor, σ≈0,5–0,7 | Generador | Bajo técnico — es una decisión defendible documentable; cambiar σ solo mueve la fracción de críticos |
| A6 | `app.frontend()` puede no existir en la versión instalada de FastAPI; el plan debe usar StaticFiles + catch-all como base | Servir SPA | Bajo — el fallback es el patrón clásico |
| A7 | Vite 8 / TypeScript 7 (majors muy nuevos) no traen fricciones con el plugin React y Vitest actuales | Standard Stack | Medio — si aparece fricción, hacer pin a un major anterior (plan decide versiones exactas) |
| A8 | Hora local Colombia naive sin timezone es suficiente para la tesis (sin DST) | Modelo de datos | Bajo — datos simulados; la API real podría traer UTC |

## Open Questions (RESOLVED)

> Resueltas al planear la fase (2026-11-16): se registra la **disposición adoptada por los planes**, no una respuesta definitiva del CGM.

1. **Volumen de la muestra generada (A1) — RESOLVED**
   - What we know: el Excel trae ~20k–42k near-misses por intersección×periodo [VERIFIED: JSON]; a 9 meses serían ~1,5 M eventos.
   - Disposición adoptada: muestra proporcional de ~600 eventos/intersección/mes como constante documentada `EVENTOS_POR_INTERSECCION_MES` en `generador.py`; la calibración se demuestra por promedios y proporciones, no por conteos absolutos (plan 01-01 Task 1; verificada por los tests de calibración del plan 01-02 Task 1; documentada en `docs/datos/generador.md` del plan 01-04).

2. **Fórmula exacta del ÍNDICE DE PELIGROSIDAD CGM (A4) — RESOLVED**
   - What we know: el glosario del JSON define los componentes; el ranking viene vacío.
   - Disposición adoptada: índice derivado con las fórmulas del glosario CGM, documentado como aproximación; la coherencia se verifica con test de orden (el orden derivado coincide con el orden por eventos críticos, PET < 1 s), no de valor exacto (plan 01-01 Task 1; test 3 de calibración en plan 01-02 Task 1). Si la tesis exigiera la fórmula exacta, pedir el Excel completo a ENRUTA.

3. **¿La futura API CGM entregará eventos individuales o agregados? — RESOLVED**
   - What we know: es pregunta abierta documentada (Datos/README.md); el contrato `ProveedorEventos` ya soporta ambos (agregados opcionales + eventos).
   - Disposición adoptada: no bloquea Fase 1; el contrato `ProveedorEventos` absorbe ambas formas, así que la respuesta del CGM no exigirá cambios de arquitectura ni de interfaz (plan 01-01 Task 1).

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Node.js | Frontend (Vite, npm) | ✓ | v22.15.0 [VERIFIED: D-02, verificado por usuario] | — |
| npm | Frontend | ✓ | 10.9.2 [VERIFIED: D-02] | — |
| uv | Backend (deps, run) | ✓ | 0.13.8 [VERIFIED: D-02] | — |
| Python | Backend | ✓ | 3.11.9 [VERIFIED: probe local esta sesión] | — |
| SQLite | Base de datos | ✓ | Incluido en stdlib de Python (sin instalación) | — |
| git | Repo | ✓ | 2.54.0 [VERIFIED: D-02] | — |
| Docker | — | ✗ (prohibido por D-01/D-02) | — | No se necesita |
| Conexión a internet | Solo descarga inicial de clips (D-21) | n/d | — | Descarga única; demo offline después |

**Missing dependencies with no fallback:** ninguno.
**Missing dependencies with fallback:** ninguno relevante (todo el toolchain requerido está instalado y es portable — sin instalaciones de sistema, D-02).

## Security Domain

> `security_enforcement: true`, `security_asvs_level: 1` (.planning/config.json). Roles/autenticación completos son Fase 5 (ROLE-01..03) — aquí solo la base.

### Applicable ASVS Categories (L1)

| ASVS Category | Applies | Standard Control |
|---------------|---------|------------------|
| V2 Authentication | No en Fase 1 | Fase 5 (ROLE-01). Mitigación de fase: `/admin` solo local, sin exposición de red |
| V3 Session Management | No en Fase 1 | Fase 5. Sin sesiones: API local de lectura/ingesta |
| V4 Access Control | Parcial | Sin roles aún; documentar como brecha conocida de la fase (D-19 llama a `/admin` "punto temporal") |
| V5 Input Validation | Sí | Pydantic v2 en todo endpoint (query params, bodies); SQLAlchemy parametriza consultas |
| V6 Cryptography | No aplica | Sin secretos ni contraseñas en Fase 1 |

### Known Threat Patterns for FastAPI + SQLite + SPA

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| SQL injection | Tampering | ORM SQLAlchemy (consultas parametrizadas); nunca f-string SQL |
| Path traversal al servir estáticos | Information Disclosure | `StaticFiles` de Starlette ya resuelve/normaliza rutas; no construir rutas de archivo desde input del usuario |
| `video_url` malicioso (URL externa/arbitraria) | Tampering / SSRF | Almacenar solo ruta relativa bajo `/media/` o URL de dominio conocido; el front solo la usa en `<video src>` |
| CORS abierto | Information Disclosure | No habilitar CORS en FastAPI (el proxy de Vite lo hace innecesario); si se habilita, lista explícita de orígenes localhost |
| Datos personales en clips (Ley 1581 de 2012) | Compliance | Clips de banco libre de derechos + rótulo "CLIP DE DEMOSTRACIÓN" (D-10, VIDEO-02); acreditación en README (D-21) |
| Datos simulados presentados como reales | Integridad institucional | `es_simulado` NOT NULL default TRUE en BD y expuesto en API (D-09); fuentes todo-o-nada (D-11) |

**Nota para el planner:** la página `/admin` sin autenticación es aceptable en Fase 1 (demo local en el equipo de Melissa) pero debe quedar documentada como brecha transitoria en el ADR correspondiente, con cierre explícito en Fase 5.

## Sources

### Primary (HIGH confidence)
- [FastAPI — SQL (Relational) Databases](https://fastapi.tiangolo.com/tutorial/sql-databases/) — engine SQLite con `check_same_thread=False`, sesión por request con `yield`, `create_all` en startup, patrón multi-modelo, paginación offset/limit, `uv run fastapi dev`
- [FastAPI — Static Files](https://fastapi.tiangolo.com/tutorial/static-files/) — `app.mount("/static", StaticFiles(directory=...))`, mounting, `app.frontend()` para SPA con client-side routing
- [Vite — Server Options](https://vite.dev/config/server-options.html) — `server.proxy` con target/changeOrigin/rewrite, CORS por defecto solo localhost
- [npm registry](https://registry.npmjs.org/) — versiones de react 19.3.1, vite 8.3.8, typescript 7.0.2, bootstrap 5.3.9, vitest 5.1.0, react-router-dom 7.18.5, @vitejs/plugin-react 6.3.0, @testing-library/react 16.3.3, jsdom 31.0.1
- [PyPI JSON API](https://pypi.org/pypi/<pkg>/json) — fastapi 0.163.1, uvicorn 0.54.0, sqlalchemy 2.1.8, alembic 1.20.1, pydantic 2.14.3, pydantic-settings 2.16.3, pytest 9.2.0, httpx 0.28.1

### Project (VERIFIED esta sesión, archivos fuente)
- `Idea/Context/Datos/datos-cgm-jun-ago-2026.json` — estructura completa: pesos de severidad, glosario, 5 intersecciones × 3 periodos × 6 actores, `ranking_peligrosidad_intersecciones: []`, `es_promedio: true`
- `Idea/Context/Datos/datos-cgm-jun-ago-2026.csv` — formato largo, 60 filas, encabezado verificado
- `Idea/Context/Datos/README.md` — hallazgos: sin peatones, datos agregados, TTC faltantes y TTC=0
- `Idea/Context/como calcular nearmiss.md` — definición PET, evento 0,74 s como umbral de alto riesgo
- `.planning/config.json` — nyquist_validation false, security_enforcement true (ASVS L1)

### Tertiary (LOW confidence — validación en implementación)
- `app.frontend()`: leído en docs oficiales pero versión de introducción sin verificar
- Deprecación de `on_event` a favor de `lifespan`: conocimiento de entrenamiento estable

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — versiones verificadas en npm/PyPI hoy; patrones core citados de docs oficiales de FastAPI y Vite
- Arquitectura y modelo de datos: HIGH — derivado de los archivos de datos fuente leídos textualmente + decisiones D-01..D-27
- Generador de calibración: MEDIUM — enfoque estadístico defendible pero con decisiones de diseño (A1, A4, A5) que el plan debe confirmar con el usuario
- Pitfalls: HIGH — cada pitfall amarra a un hecho verificado del entorno (SQLite+FastAPI, datos CGM, Windows sin instalaciones)

**Research date:** 2026-11-16
**Valid until:** 2026-12-16 (stack estable; versiones npm/PyPI se mueven rápido — re-verificar si el plan se ejecuta después de 30 días)
