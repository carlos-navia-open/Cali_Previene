# Walking Skeleton — Cali Previene

**Phase:** 1
**Generated:** 2026-11-16

## Capability Proven End-to-End

> Desde la página `/admin`, un funcionario carga la fuente simulada (catálogos, agregados y eventos nearness calibrados contra el JSON CGM) y el sistema la persiste en SQLite y muestra el resumen de estado — todo servido por el backend FastAPI con el cascarón React.

## Architectural Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Framework backend | FastAPI + uvicorn (gestionado con uv) | D-01/D-02: toolchain portable sin instalaciones de sistema; OpenAPI automático para D-26 |
| Data layer | SQLite (archivo local) + SQLAlchemy 2.0 tipado; `create_all` en lifespan, sin Alembic en Fase 1 | D-03: BD desechable por diseño (purgar/recargar D-11/D-14); sin servicio instalado |
| Auth | Ninguna en Fase 1 — `/admin` solo local | Brecha transitoria aceptada con cierre en Fase 5 (ADR 0002, plan 01-04) |
| Frontend | React 19 + Vite + TypeScript strict + Bootstrap 5 + react-router-dom | D-01/D-19: cascarón reutilizable en fases 2–5; proxy dev `/api` y `/media`, sin CORS |
| Fuente de datos | `ProveedorEventos` (ABC) + factory por `FUENTE_EVENTOS` (pydantic-settings) | DATA-03/D-12: el simulado lee el JSON CGM; el conector real (API CGM) entra sin tocar interfaz |
| Deployment target | Ejecución local documentada (`npm run dev:backend` / `dev:frontend`); para demo sin Node, FastAPI sirve `frontend/dist` | D-02: sin Docker; un solo proceso para la demo |
| Directory layout | Monorepo: `backend/` + `frontend/` + `scripts/` + `docs/` + `package.json` raíz | Convención que nace en esta fase (01-PATTERNS.md) |

## Stack Touched in Phase 1

- [x] Project scaffold — uv (backend), Vite react-ts (frontend), pytest + Vitest, comando único `npm run test`
- [x] Routing — `/` (Inicio) y `/admin` (ingesta) con react-router
- [x] Database — escritura real (ingesta todo-o-nada) y lectura real (estado, catálogos, eventos) en SQLite
- [x] UI — botón "Cargar datos de demostración" y resumen de estado conectados a la API
- [x] Deployment — comando local documentado de la pila completa (README raíz); build servible por el backend

## Out of Scope (Deferred to Later Slices)

- Autenticación y 4 roles (Fase 5, ROLE-01..03)
- Tablero priorizado con regla cascada y filtros (Fase 2, PRIOR-01..04)
- Reproductor de video con rótulo "CLIP DE DEMOSTRACIÓN", recomendaciones y decisión (Fase 3)
- Registro de ejecución con evidencia y comparativo antes/después (Fase 4)
- Exportación PDF/Excel (Fase 5, EXPORT-01..04)
- Migraciones Alembic (solo cuando lleguen datos reales)
- Conector real vía API CGM, ingesta programada (scheduler) y PostgreSQL (deferred en CONTEXT.md)

## Subsequent Slice Plan

- Phase 2: Tablero de prioridades (regla cascada sobre `/api/eventos` y catálogos ya expuestos)
- Phase 3: Detalle del evento con video embebido, recomendaciones del catálogo y registro de decisión
- Phase 4: Ejecución con evidencia, seguimiento y comparativo por bandas de PET
- Phase 5: Login con 4 roles, salvaguardas Ley 1581 y documentos de exportación
