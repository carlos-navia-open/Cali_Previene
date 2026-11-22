---
phase: 02-motor-de-priorizaci-n-y-tablero
plan: 01
subsystem: api, ui
tags: [fastapi, sqlalchemy, pydantic-v2, react, vitest, priorizacion]

# Dependency graph
requires:
  - phase: 01-base-t-cnica-y-modelo-de-datos-por-evento
    provides: Modelo EventoNearness (índice ix_evento_actor_principal_pet), catálogos ActorVial/Interseccion, cliente fetch tipado, cascarón Layout/App
provides:
  - GET /api/prioridades con la cascada PRIOR-01 calculada en backend (router nuevo, /api/eventos intacto)
  - ServicioPriorizacion con _recurrencia_critica correlacionada y excepción ActorPrioritarioAusente (fallo ruidoso)
  - PrioridadDTO/PaginaPrioridadesDTO con explicación auditable (fuente, periodo, criterio, limitaciones, banda)
  - Pantalla Tablero.tsx en la ruta / (migrada desde Inicio.tsx, D-03) con estados de carga/vacío/error
  - Guardia de contrato cronológico de /api/eventos en test_api.py
affects: 02-02 (filtros/indicadores extienden este endpoint), 02-03 (tabla densa y panel reemplazan la lista provisional)

# Actuals (#2632)
actuals:
  tokens: 38000
  tasks: 3
  commits: 0

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Cascada PRIOR-01 como ORDER BY SQL: CASE actor prioritario → PET asc → recurrencia crítica desc → id asc (orden total paginable)"
    - "Excepciones de dominio nombradas con fallo ruidoso (ActorPrioritarioAusente) — sin fallback silencioso"

key-files:
  created:
    - backend/app/services/priorizacion.py
    - backend/app/routers/prioridades.py
    - backend/tests/test_priorizacion.py
    - frontend/src/pages/Tablero.tsx
    - frontend/src/pages/Tablero.test.tsx
  modified:
    - backend/app/schemas/api.py
    - backend/app/main.py
    - backend/tests/test_api.py
    - frontend/src/api/cliente.ts
    - frontend/src/App.tsx
    - frontend/src/App.test.tsx
  deleted:
    - frontend/src/pages/Inicio.tsx

key-decisions:
  - "Actor prioritario resuelto por nombre EXACTO 'Motocicleta' del catálogo real (no 'Motociclista'): hallazgo HIGH de revisión; ausencia → ActorPrioritarioAusente sin captura en el router (500 ruidoso intencional)"
  - "Router NUEVO /api/prioridades; /api/eventos y EventoAPIDTO intactos con guardia de contrato (hallazgo HIGH cross-plan)"
  - "Banda moderado con límite superior abierto (>=3 s): PET 6,2 s también es moderado, ninguna fila sin clase"
  - "anio+mes van juntos (422 si llega uno solo); sin periodo la ventana de recurrencia cubre todos los eventos (Round 2)"
  - "Tests deterministas con filas artesanales en noviembre 2026 (mes fuera del dataset del generador), patrón _ids de test_api.py"

patterns-established:
  - "Servicio de consulta con subconsulta correlacionada scalar_subquery para datos explicativos por fila"
  - "DTO de prioridad con campos de explicación server-side (criterio en español llano, D-14); el frontend nunca calcula priorización"

requirements-completed: [PRIOR-01, PRIOR-02]

coverage:
  - id: D1
    description: GET /api/prioridades ordena por la cascada (motocicleta primero, PET asc, recurrencia desc, id asc) con paginación estable
    requirement: PRIOR-01
    verification:
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_actor_prioritario_va_primero_aun_con_pet_mayor"
        status: pass
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_orden_total_pet_ascendente_y_desempates"
        status: pass
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_rank_1_based_y_paginacion_estable_sin_solapamiento"
        status: pass
    human_judgment: false
  - id: D2
    description: Explicación auditable por prioridad (fuente institucional, periodo, criterio llano, marca simulada, limitaciones) sin confianza calculada
    requirement: PRIOR-02
    verification:
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_prioridad_simulada_expone_fuente_periodo_y_criterio"
        status: pass
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_evento_no_simulado_expone_fuente_de_bd_sin_marca"
        status: pass
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_bandas_cubren_todos_los_pet_sin_huecos"
        status: pass
    human_judgment: false
  - id: D3
    description: La ruta / renderiza la prioridad recibida de la API con su criterio; estados de carga, vacío (D-08) y error con reintento
    requirement: PRIOR-01
    verification:
      - kind: automated_ui
        ref: "frontend/src/App.test.tsx > la ruta / renderiza el tablero con la prioridad recibida (D-03)"
        status: pass
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx (3 pruebas)"
        status: pass
    human_judgment: false
  - id: D4
    description: /api/eventos conserva intacto su contrato cronológico (shape, orden, paginación) tras la llegada del motor
    requirement: PRIOR-01
    verification:
      - kind: integration
        ref: "backend/tests/test_api.py::test_eventos_contrato_cronologico_intacto_tras_motor_prioridades"
        status: pass
    human_judgment: false
  - id: D5
    description: El tablero se ve y se comporta bien en el navegador real (jerarquía visual provisional hasta la tabla densa de 02-03)
    verification: []
    human_judgment: true
    rationale: "La vista actual es el camino vertical provisional; el acabado visual se verifica a humano en 02-03 (UI-SPEC)."

# Metrics
duration: 55min
completed: 2026-11-20
status: complete
---

# Phase 02 Plan 01 Summary: Camino vertical de prioridades con cascada explicada

**GET /api/prioridades implementa la cascada PRIOR-01 en el backend con explicación auditable por fila, y la ruta `/` del SPA la consume como tablero — con `/api/eventos` intacto y guardiado por contrato.**

## Performance

- **Duration:** ~55 min
- **Tasks:** 3 (Task 1 tracer TDD, Tasks 2-3 auto TDD)
- **Files modified:** 11 creados/modificados + 1 eliminado

## Accomplishments
- Motor de priorización en `backend/app/services/priorizacion.py`: CASE actor prioritario → PET ascendente → recurrencia crítica (subconsulta correlacionada PET < 1 s de la misma intersección/periodo) descendente → id ascendente (orden total para paginar sin repetir/saltar filas).
- Router nuevo `routers/prioridades.py` con validación de periodo (anio+mes juntos, 422 si incompleto; mes 1-12) y contrato de paginación total/offset/limit.
- `PrioridadDTO` con explicación auditable: banda (crítico <1, alto <3, moderado >=3 abierto), fuente institucional con marca "(simulada)", periodo es-CO, criterio en español llano con PET de coma decimal, limitaciones del piloto y cero confianza calculada (D-12).
- Pantalla `Tablero.tsx` en la ruta `/` (D-03) con estados de carga ("Cargando eventos…"), vacío (D-08 con enlace a /admin) y error con "Reintentar"; `Inicio.tsx` eliminado.
- Guardia de contrato cronológico en `test_api.py`: shape exacto de `EventoAPIDTO`, orden por fecha y paginación estable de `/api/eventos` quedan blindados.

## Task Commits

Sin commits — el usuario ha establecido la regla de NO ejecutar `git commit`/`git add` (los cambios quedan en el árbol de trabajo para su revisión). Los hashes de commit se omiten del registro.

1. **Task 1: Camino vertical de prioridad** — RED (11 tests) → GREEN (service + router + DTOs + registro)
2. **Task 2: Contrato DTO y explicación auditable** — RED (3 tests) → GREEN (fuente/banda/criterio/periodo/limitaciones)
3. **Task 3: Guardia de contrato + migración a Tablero** — guardia en test_api.py, Tablero.tsx/test, App.tsx, eliminación de Inicio.tsx

## Files Created/Modified
- `backend/app/services/priorizacion.py` (NUEVO) — ServicioPriorizacion, ActorPrioritarioAusente, banda_de, rango_mes
- `backend/app/routers/prioridades.py` (NUEVO) — GET /api/prioridades
- `backend/app/schemas/api.py` — PrioridadDTO + PaginaPrioridadesDTO
- `backend/app/main.py` — registro del router (antes de /media y catch-all)
- `backend/tests/test_priorizacion.py` (NUEVO) — 14 pruebas de cascada, bandas, periodo y fallo ruidoso
- `backend/tests/test_api.py` — guardia de contrato cronológico
- `frontend/src/api/cliente.ts` — Prioridad/PaginaPrioridades + obtenerPrioridades
- `frontend/src/pages/Tablero.tsx` (NUEVO) + `Tablero.test.tsx` (NUEVO)
- `frontend/src/App.tsx` / `App.test.tsx` — ruta / → Tablero, aserciones actualizadas
- `frontend/src/pages/Inicio.tsx` — eliminado (D-03)

## Decisions Made
- "Motocicleta" (nombre EXACTO del catálogo real) como constante documentada `ACTOR_PRIORITARIO`; sin él, `ActorPrioritarioAusente` sin captura — el 500 ruidoso es intencional para integridad de catálogo.
- Banda moderado con límite superior abierto (PET 6,2 s → moderado); el tooltip de UI se ajusta en 02-03 según la enmienda del UI-SPEC.
- La lista provisional renderiza la página completa recibida (sin recorte a 10) — el "top" es el inicio de la MISMA lista (D-02); la tabla densa paginada llega en 02-03.
- Tests deterministas en noviembre 2026 (mes sin dataset del generador) con filas artesanales — aislamiento total de la calibración lognormal.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixture del test de ActorPrioritarioAusente sin tablas**
- **Found during:** Task 1
- **Issue:** el test usaba `sesion_prueba` sin el fixture `cliente` (quien crea las tablas) → `no such table: actor_vial`
- **Fix:** el test depende ahora de `cliente` (BD creada, catálogo vacío → excepción de dominio)
- **Files modified:** backend/tests/test_priorizacion.py
- **Verification:** pytest 14/14 pasan

**2. [Rule 1 - Bug] Mojibake al anexar tests vía PowerShell (latin-1 vs UTF-8)**
- **Found during:** Task 2
- **Issue:** `Add-Content` corrompió "Automóvil"/"tráfico"/"también" → KeyError en fixtures
- **Fix:** caracteres reparados con edición de archivo (herramienta de reemplazo, UTF-8)
- **Files modified:** backend/tests/test_priorizacion.py
- **Verification:** pytest 14/14 pasan

**3. [Rule 1 - Bug] Fixtures TS sin el campo `banda` tras extender `Prioridad`**
- **Found during:** Task 3 (build de verificación)
- **Issue:** `tsc` fallaba: `Property 'banda' is missing` en App.test.tsx y Tablero.test.tsx
- **Fix:** campo `banda` añadido a los 4 fixtures de prueba
- **Files modified:** frontend/src/App.test.tsx, frontend/src/pages/Tablero.test.tsx
- **Verification:** `npm run build` y vitest 15/15 pasan

**Total deviations:** 3 auto-corregidos (todos Rule 1 - bugs de ejecución). **Impact:** nulo sobre el alcance del plan; la suite completa quedó verde.

## Self-Check: PASSED

- Verificación del plan: `uv run --directory backend pytest tests/test_priorizacion.py -q` → 14 passed; `pytest tests/test_api.py -q` → 5 passed; suite completa backend → 43 passed; `npm --prefix frontend test -- --run` → 15 passed (4 archivos); `npm --prefix frontend run build` → OK (typecheck limpio).
- Criterios de aceptación por tarea: todos PASS (verificados individualmente en ejecución).
- Prohibiciones: sin nivel de confianza ("confianza" ausente de la respuesta — test), sin "Vialyzer", sin Top 10 separado ni pestañas, sin configuración de umbrales, cifras simuladas marcadas (fuente + es_simulado + limitaciones).
