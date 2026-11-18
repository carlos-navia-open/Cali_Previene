---
phase: 01-base-t-cnica-y-modelo-de-datos-por-evento
plan: 02
subsystem: backend-ingesta-consulta
tags: [calibracion, tdd, cli, fastapi, paginacion, sqlalchemy-2]
requires: [01-01]
provides:
  - Tests de calibración n-aware (7 comportamientos D-04..D-07) en verde
  - Ciclo completo de ingesta por API (POST/DELETE/POST recargar) y CLI (cargar/purgar/recargar)
  - API de consulta paginada (/api/intersecciones, /api/actores, /api/eventos con filtros)
affects: [01-03, 01-04]
tech-stack:
  added: []
  patterns:
    - tolerancias n-aware (max(0.03, 3·σ/√n) y max(0.02, 3·SE)) para calibración
    - método de restos mayores para reparto exacto de eventos
    - engine reconstruido desde settings vigentes en el CLI (cache_clear + _crear_engine)
key-files:
  created:
    - backend/tests/test_calibracion.py
    - backend/tests/test_ingesta.py
    - backend/tests/test_api.py
    - backend/app/cli_ingesta.py
    - backend/app/routers/catalogos.py
    - backend/app/routers/eventos.py
  modified:
    - backend/app/services/ingesta.py
    - backend/app/routers/admin_ingesta.py
    - backend/app/db.py
    - backend/app/main.py
key-decisions:
  - "Tolerancias de calibración n-aware con expectativa ponderada por peso de celda (peso_i × share de volumen elegible) — no contra un TTC único por actor"
  - "Las celdas con TTC null no generan eventos y las participaciones se renormalizan entre los actores elegibles"
  - "es_simulado del estado refleja la fuente de la ÚLTIMA ingesta (fuente activa), no una mezcla"
  - "El listado /api/eventos expone IDs (nombres se resuelven con /api/intersecciones y /api/actores)"
  - "El CLI reconstruye el engine desde la settings vigente tras cache_clear — DATABASE_URL del entorno manda"
requirements-completed: [DATA-01, DATA-02, DATA-03]
duration: 55 min
completed: 2026-11-18
coverage:
  - deliverable: Calibración demostrada con pruebas (D-04..D-07)
    verification:
      - kind: test
        ref: backend/tests/test_calibracion.py (8 tests: media ponderada, proporciones 3·SE, coherencia top-1, franjas pico, expansión, PET>0/promedio/null, reproducibilidad, A1)
        status: pass
      - kind: command
        ref: uv run --directory backend pytest tests/test_calibracion.py -q
        status: pass
    human_judgment: false
  - deliverable: Ciclo completo de ingesta por API y CLI con todo-o-nada (D-11/D-13/D-14)
    verification:
      - kind: test
        ref: backend/tests/test_ingesta.py (5 tests: purga solo simulados, recarga = carga desde cero, 409 doble carga, registro de operaciones, CLI 3 operaciones + código 2)
        status: pass
      - kind: command
        ref: uv run --directory backend python -m app.cli_ingesta purgar (smoke real)
        status: pass
    human_judgment: false
  - deliverable: API de consulta paginada con filtros y es_simulado (DATA-02/DATA-03)
    verification:
      - kind: test
        ref: backend/tests/test_api.py (4 tests: catálogos 5×6 con pesos, paginación estable con total, filtro intersección, filtro actor principal + rango fechas)
        status: pass
      - kind: command
        ref: uv run --directory backend pytest -q (24 passed)
        status: pass
    human_judgment: false
---

# Phase 1 Plan 02: Ingesta operable y defendible — Summary

**Calibración demostrada por pruebas (tolerancias n-aware), ciclo completo de ingesta por CLI y API, y consulta paginada lista para el tablero de la Fase 2.**

## Accomplishments

- `backend/tests/test_calibracion.py` (TDD): 8 pruebas que demuestran la calibración — media PET vs promedio ponderado de TTC con tolerancia n-aware `max(0.03, 3·σ/√n)`, proporciones por actor vs volumen elegible con banda `max(0.02, 3·SE)`, coherencia top-1 del ranking derivado (Calle 25 - Avenida 2N: 696 críticos vs 170–345 del resto), franjas pico 35/25/40, expansión feb–oct sin intersecciones nuevas, PET > 0 con omisión estructural de celdas null (3 verificadas), reproducibilidad con semilla y calibración del promedio A1 (600/intersección-mes).
- Ciclo de ingesta completo: `DELETE /api/admin/ingesta` (purga, 200) y `POST /api/admin/ingesta/recargar` (200) añadidos al router; `ServicioIngesta.purgar()` borra SOLO filas `es_simulado=TRUE` + registros + agregados (los catálogos se recargan); CLI `backend/app/cli_ingesta.py` (`cargar|purgar|recargar`, código 0/2) que llama al MISMO servicio (D-13).
- API de consulta: `GET /api/intersecciones` y `GET /api/actores` (con `peso_relativo`, D-15); `GET /api/eventos` con filtros `interseccion_id`, `actor_id` (principal o secundario), `solo_actor_principal` (D-17), `fecha_desde`/`fecha_hasta` y paginación offset/limit con total; `es_simulado` y `video_url` expuestos en cada fila (DATA-03/D-09/D-23).
- Corrección menor en `db.py`: `_resolver_ruta_sqlite` ahora devuelve `Path` también para rutas absolutas (antes devolvía `str` y `mkdir` fallaba).

## Tasks Completed

| Task | Name | Result |
|---|---|---|
| 1 | Calibración demostrada con pruebas (TDD) | RED 3 failed (expectativas mal codificadas, corregidas) → GREEN 8 passed sin cambios de constantes |
| 2 | Purgar/recargar todo-o-nada, registro y CLI | 5 passed + smoke real del CLI |
| 3 | API de consulta: catálogos y eventos paginados | 4 passed |

## TDD Evidence (Task 1)

- **RED:** 3 de 8 pruebas fallaron en su primera corrida — todas por aserción del test objetivo. Dos expectativas eran exactamente los anti-patrones señalados por la revisión del plan (TTC único por actor; shares sin ponderar). Evidencia validada por el clasificador: `RED_EVIDENCE_OK` (`.planning/tdd-red-01-02.json`).
- **GREEN:** tras corregir la codificación del comportamiento (esperado ponderado por peso de celda = peso_tnm × share de volumen elegible; shares de dataset ponderados por tamaño de ventana; verificación del periodo promedio por construcción), las 8 pruebas pasan SIN tocar las constantes del generador — la calibración de 01-01 queda demostrada.
- **REFACTOR:** no requerido (sin cambios de implementación en el generador).
- **Commits:** omitidos por regla global del usuario (revisión y commit manual).

## Verification Results

- `uv run --directory backend pytest tests/test_calibracion.py -q` → 8 passed
- `uv run --directory backend pytest tests/test_ingesta.py -q` → 5 passed
- `uv run --directory backend pytest tests/test_api.py -q` → 4 passed
- `uv run --directory backend pytest -q` (suite completa) → **24 passed**
- `npm run test` (raíz: Vitest + pytest) → 2 + 24 passed
- Smoke real del CLI: `uv run --directory backend python -m app.cli_ingesta purgar` → "Eventos en la base: 0"

## Deviations from Plan

- **[Rule 1 - Bug] `_resolver_ruta_sqlite` devolvía `str` para rutas absolutas** — Found during: Task 2 (tests del CLI) | Issue: `mkdir` fallaba con `'str' object has no attribute 'parent'` cuando `DATABASE_URL` apuntaba a una ruta absoluta | Fix: devolver `Path(ruta)` siempre | Files modified: `backend/app/db.py` | Verification: suite completa verde.
- **[Test contract] El listado de eventos expone IDs, no nombres de actor** — Found during: Task 3 | Issue: el test pedía `actor_principal` (nombre) pero el DTO expone `actor_principal_id` | Fix: contrato fijado a IDs (el front resuelve nombres con los catálogos); el plan no lo especificaba | Files modified: `backend/tests/test_api.py` | Verification: 4 passed.
- **[Semantics] `es_simulado` del estado refleja la última fuente cargada** — Found during: Task 2 | Issue: con un evento real residual, `es_simulado=False` confundía a /admin tras una recarga simulada | Fix: el estado usa la fuente de la última ingesta | Files modified: `backend/app/services/ingesta.py` | Verification: tests de purga/recarga verdes.

**Total deviations:** 3 auto-fixed (1 bug + 2 contratos no especificados). **Impact:** bajo — no cambian la interfaz planeada de 01-03.

## Issues Encountered

None

## Self-Check: PASSED

- Archivos `key-files.created/modified` verificados en disco ✓
- Los 3 `<verify>` de las tareas pasan ✓
- `npm run test` (verificación del plan) pasa completo ✓

## Notes for Next Plans

- 01-03: el cliente tipado ya puede sumar `purgarDatos()` y `recargarDatos()` con los códigos 200 fijados; el estado expone `ultima_ingesta` para el resumen.
- 01-04: `docs/datos/generador.md` debe documentar las tolerancias n-aware y el peso de celda (peso_tnm × share de volumen elegible) tal como los verifican los tests.
