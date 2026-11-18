---
phase: 01-base-t-cnica-y-modelo-de-datos-por-evento
plan: 01
subsystem: monorepo-base
tags: [fastapi, sqlite, sqlalchemy-2, react, vite, typescript, bootstrap, walking-skeleton]
requires: []
provides:
  - Monorepo backend/ + frontend/ con ruta viva de ingesta end-to-end
  - Frontera ProveedorEventos (ABC) + factory por FUENTE_EVENTOS
  - Modelo de datos por evento (evento_nearness + catálogos + agregados + registro_ingesta)
  - Generador calibrado (lognormal PET, horas pico, expansión feb–oct)
affects: [01-02, 01-03, 01-04]
tech-stack:
  added:
    - fastapi 0.163 + fastapi-cli
    - uvicorn[standard]
    - sqlalchemy 2.x (estilo tipado)
    - pydantic / pydantic-settings
    - react 19 + vite 8 + typescript 7 + bootstrap 5.3.9 + react-bootstrap
    - vitest 5 + jsdom + @testing-library
  patterns:
    - sesión por request con yield + check_same_thread=False
    - create_all en lifespan (sin Alembic en Fase 1)
    - catch-all SPA condicional que excluye /api y /media
    - rutas de recursos resueltas contra BACKEND_ROOT (nunca CWD)
key-files:
  created:
    - backend/pyproject.toml
    - backend/app/main.py
    - backend/app/config.py
    - backend/app/db.py
    - backend/app/models/evento.py
    - backend/app/models/interseccion.py
    - backend/app/models/actor_vial.py
    - backend/app/models/agregados.py
    - backend/app/models/registro_ingesta.py
    - backend/app/schemas/proveedor.py
    - backend/app/schemas/api.py
    - backend/app/providers/base.py
    - backend/app/providers/factory.py
    - backend/app/providers/simulado_cgm.py
    - backend/app/services/generador.py
    - backend/app/services/ingesta.py
    - backend/app/routers/admin_ingesta.py
    - backend/tests/conftest.py
    - backend/tests/test_tracer.py
    - frontend/vite.config.ts
    - frontend/vitest.config.ts
    - frontend/src/main.tsx
    - frontend/src/App.tsx
    - frontend/src/components/Layout.tsx
    - frontend/src/pages/Inicio.tsx
    - frontend/src/pages/Admin.tsx
    - frontend/src/api/cliente.ts
    - frontend/src/test/setup.ts
    - frontend/src/App.test.tsx
    - .gitignore
    - package.json
    - README.md
  modified: []
key-decisions:
  - slug_interseccion elimina espacios y colapsa no-alfanuméricos en un guion ("Carrera 56 - Calle 9" → "carrera56-calle9") — fija el nombre de archivo de los clips de 01-04 (D-22/D-23)
  - Muestra proporcional a total_near_misses entre intersecciones con EVENTOS_POR_INTERSECCION_MES = 600 calibrando el promedio (Supuesto A1; hallazgo HIGH de revisión)
  - El ruido ±10% de la expansión aplica al número de eventos por mes, no a la mezcla de actores del patrón (protege la calibración por proporciones)
  - fastapi-cli añadido a dependencias para que `fastapi dev` funcione (el paquete fastapi base no incluye el CLI)
  - Purga recarga catálogos y agregados junto con los eventos simulados (D-11)
requirements-completed: [DATA-01, DATA-02, DATA-03]
duration: 45 min
completed: 2026-11-18
coverage:
  - deliverable: Ruta viva /admin → ingesta → SQLite → estado (tracer)
    verification:
      - kind: test
        ref: backend/tests/test_tracer.py#test_ingesta_y_estado_de_extremo_a_extremo
        status: pass
      - kind: test
        ref: backend/tests/test_tracer.py#test_ingesta_persiste_catalogos_eventos_y_registro
        status: pass
      - kind: command
        ref: uv run --directory backend pytest tests/test_tracer.py -q
        status: pass
    human_judgment: false
  - deliverable: Proveedor simulado lee solo el JSON CGM (5 intersecciones, 6 actores, 90 celdas)
    verification:
      - kind: test
        ref: backend/tests/test_tracer.py#test_proveedor_produce_5_intersecciones_y_6_actores
        status: pass
      - kind: test
        ref: backend/tests/test_tracer.py#test_proveedor_carga_agregados_incluido_promedio
        status: pass
    human_judgment: false
  - deliverable: Generador calibrado con es_simulado=true y video_url bajo /media/
    verification:
      - kind: test
        ref: backend/tests/test_tracer.py#test_eventos_generados_simulados_con_video_bajo_media
        status: pass
    human_judgment: false
  - deliverable: slug_interseccion determinista (contrato de nombres de clips 01-04)
    verification:
      - kind: test
        ref: backend/tests/test_tracer.py#test_slug_interseccion_es_determinista
        status: pass
    human_judgment: false
  - deliverable: Build de producción del frontend (tsc strict + vite) y smoke tests de rutas
    verification:
      - kind: command
        ref: npm --prefix frontend run build
        status: pass
      - kind: test
        ref: frontend/src/App.test.tsx
        status: pass
    human_judgment: false
  - deliverable: Comando único npm run test (Vitest + pytest) y README de ejecución local
    verification:
      - kind: command
        ref: npm run test
        status: pass
    human_judgment: false
  - deliverable: Experiencia visual del cascarón (marca, nav, responsive, foco visible) ante un usuario real
    human_judgment: true
    rationale: El cascarón pasa smoke tests y build, pero la impresión visual/flujo del funcionario se verifica en el UAT de fin de fase
---

# Phase 1 Plan 01: Walking Skeleton — Summary

**Monorepo FastAPI + SQLite + React/Vite con la ruta viva "cargar datos simulados desde /admin y ver el resumen de estado" funcionando de extremo a extremo.**

## Accomplishments

- Backend FastAPI completo (`backend/app/`): config con conmutador `FUENTE_EVENTOS` (D-12), SQLite con sesión por request y `create_all` en lifespan, 5 modelos ORM estilo 2.0 tipado (evento_nearness con índice compuesto actor+PET para la Fase 2, D-17), frontera `ProveedorEventos` + factory + proveedor simulado que lee el JSON CGM con ruta resuelta desde `__file__`, generador calibrado solo-stdlib y servicio de ingesta todo-o-nada (D-11) con registro D-20.
- Routers de ingesta: `POST /api/admin/ingesta` (201; 409 con sugerencia de recargar si ya hay eventos de la fuente) y `GET /api/admin/ingesta/estado` (total, periodo, fuente, es_simulado, última ingesta); `GET /api/health`; montaje `/media` y catch-all condicional que sirve `frontend/dist` excluyendo `/api` y `/media`.
- Frontend cascarón (`frontend/src/`): marca "Cali Previene", nav Bootstrap (Inicio / Administración), rutas `/` y `/admin`, página Admin con botón "Cargar datos de demostración" y panel de estado, cliente fetch tipado sin axios, proxy de Vite para `/api` y `/media`, `lang="es"`, Vitest + Testing Library con smoke tests.
- Herramientas raíz: `.gitignore` (excluye clips/data/node_modules SIN ignorar `Idea/`, D-24), `package.json` con `npm run test` único (D-25) y scripts de dev, `README.md` de ejecución local con prerrequisitos portables (D-02).

## Tasks Completed

| Task | Name | Result |
|---|---|---|
| 1 | Ruta viva de extremo a extremo (tracer) | 7/7 tests pytest pasando + build Vite/tsc OK |
| 2 | Herramientas raíz, .gitignore y README | `npm run test` corre ambas suites desde la raíz |

## Verification Results

- `uv run --directory backend pytest tests/test_tracer.py -q` → **7 passed** (ingesta 201, estado con total>0 y fuente "simulado", catálogos 5×6, health 200, slug determinista, eventos simulados con video bajo /media/, agregados 90 celdas con promedio incluido).
- `npm --prefix frontend run build` → **OK** (tsc strict + vite build, 1.09s).
- `npx vitest run` (frontend) → **2 passed** (smoke de rutas / y /admin).
- `npm run test` (raíz) → **Vitest 2 passed + pytest 7 passed**.

## Deviations from Plan

- **[Rule 2 - Missing dependency] `fastapi-cli` añadido a dependencias del backend** — Found during: Task 1 (verificación de `npm run dev:backend`) | Issue: el paquete `fastapi` base no incluye el CLI; `fastapi dev` fallaba con "install fastapi[standard]" | Fix: `uv add fastapi-cli` (paquete oficial del equipo de FastAPI, coherente con la Package Legitimacy Audit) | Files modified: `backend/pyproject.toml`, `backend/uv.lock` | Verification: `uv run --directory backend fastapi --version` → 0.0.34 | Commit: pendiente de revisión del usuario (sin commit por regla del usuario).
- **[Rule 3 - Unplanned dependency] `react-bootstrap` en el frontend** — Found during: Task 1 (primer build) | Issue: los componentes Bootstrap se usan vía `react-bootstrap` (mencionado como patrón natural de D-19 pero no listado en la tabla de paquetes de RESEARCH) | Fix: instalado `react-bootstrap@2.10.10` | Files modified: `frontend/package.json`, `frontend/package-lock.json` | Verification: build y smoke tests OK | Commit: pendiente de revisión del usuario.

**Total deviations:** 2 auto-fixed (dependencias faltantes del stack definido). **Impact:** ninguno sobre el contrato — habilitan exactamente los comandos que el plan y D-25 exigen.

## Issues Encountered

None - plan executed exactly as written (fuera de las 2 desviaciones de dependencias documentadas arriba).

## Self-Check: PASSED

- Archivos `key-files.created` verificados en disco ✓
- 7/7 criterios `done` de Task 1 verificados por tests automatizados ✓
- `npm run test` (verificación del plan) pasa completo ✓

## Notes for Next Plans

- 01-02 puede apoyar sus tests de calibración en `GeneradorCalibrado(semilla=...)` (ya determinístico) y en el contrato de códigos 201/200 ya fijado en `admin_ingesta.py`.
- 01-03 debe reutilizar `cliente.ts` (ya tipado para cargar/estado) y añadir purgar/recargar.
- 01-04: los slugs de los clips ya están fijados por `slug_interseccion` (5 verificados en test_tracer).
