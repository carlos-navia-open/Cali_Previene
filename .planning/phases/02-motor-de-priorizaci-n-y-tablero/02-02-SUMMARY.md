---
phase: 02-motor-de-priorizaci-n-y-tablero
plan: 02
subsystem: api, ui
tags: [fastapi, sqlalchemy, pydantic-v2, react, vitest, filtros, indicadores]

# Dependency graph
requires:
  - phase: 02-01
    provides: GET /api/prioridades con cascada, ServicioPriorizacion, Tablero.tsx en la ruta /
provides:
  - GET /api/periodos (meses con eventos, DESC) para inicializar el selector en el más reciente con datos
  - Filtros de intersección/actor (principal|secundario)/franja (mañana-tarde-noche cruzando medianoche) en /api/prioridades
  - GET /api/indicadores con los MISMOS filtros que la lista: 4 medidas nullable + franja_critica { franja, rango }
  - Componentes FiltrosTablero e IndicadoresMes MONTADOS en Tablero.tsx con estado de filtros cableado a ambos endpoints
affects: 02-03 (tabla densa, panel de explicación y fijar consumen este estado de filtros)

# Actuals (#2632)
actuals:
  tokens: 34000
  tasks: 2
  commits: 0

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Filtros compartidos (_aplicar_filtros) reutilizados por lista, conteo e indicadores — coherencia por construcción, no por convención"
    - "func.extract('hour'/'year'/'month') portable SQLite/PostgreSQL (ADR 0001) — nunca strftime"

key-files:
  created:
    - frontend/src/components/FiltrosTablero.tsx
    - frontend/src/components/IndicadoresMes.tsx
  modified:
    - backend/app/services/priorizacion.py
    - backend/app/routers/prioridades.py
    - backend/app/schemas/api.py
    - backend/tests/test_priorizacion.py
    - frontend/src/api/cliente.ts
    - frontend/src/pages/Tablero.tsx
    - frontend/src/pages/Tablero.test.tsx
    - frontend/src/App.test.tsx

key-decisions:
  - "Indicadores nullable: periodo/filtro sin datos devuelve null, nunca un cero engañoso (D-12)"
  - "franja_critica servida como objeto { franja, rango } — el frontend arma el chip sin formateo libre (hallazgo MEDIUM de revisión)"
  - "Franja crítica con desempate determinista: críticos desc → volumen total desc → orden fijo mañana/tarde/noche; con filtro de franja activo se calcula sobre el resto del día"
  - "Selector de mes montado en el ENCABEZADO del tablero (UI-SPEC paso 2); la fila de filtros solo lleva intersección/actor/franja (Round 2)"
  - "catalogos.py y main.py SIN cambios: los endpoints de catálogos ya existen y solo se consumen desde el frontend (hallazgo LOW de revisión)"

patterns-established:
  - "Promise.all de lista + indicadores con los mismos query params en cada cambio de filtro"
  - "Mes inicial = primero de /api/periodos (nunca el reloj del navegador — Pitfall 11)"

requirements-completed: [PRIOR-01, PRIOR-03, PRIOR-04]

coverage:
  - id: D1
    description: /api/periodos devuelve solo meses con datos en orden descendente; el tablero inicializa el más reciente
    requirement: PRIOR-04
    verification:
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_periodos_devuelve_meses_con_datos_orden_descendente"
        status: pass
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > inicializa el selector de mes en el más reciente con datos (D-09)"
        status: pass
    human_judgment: false
  - id: D2
    description: Intersección, actor y franja filtran la lista manteniendo la cascada; mes semiabierto y noche cruzando medianoche probados por ambos lados del límite
    requirement: PRIOR-03
    verification:
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_filtros_interseccion_y_actor_preservan_cascada"
        status: pass
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_franja_noche_cruza_medianoche_con_limites_excluidos"
        status: pass
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_franja_manana_y_tarde_limites_semiabiertos"
        status: pass
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_rango_mensual_incluye_inicio_y_excluye_mes_siguiente"
        status: pass
    human_judgment: false
  - id: D3
    description: Los 4 indicadores + franja crítica se calculan server-side con los mismos filtros; sin datos → null
    requirement: PRIOR-04
    verification:
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_indicadores_cuentran_criticos_minimo_interseccion_y_moto"
        status: pass
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_indicadores_sin_datos_devuelven_null_no_cero"
        status: pass
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_indicadores_respetan_los_mismos_filtros_de_la_lista"
        status: pass
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_franja_critica_desempata_por_criticos_volumen_y_orden"
        status: pass
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > lista e indicadores se piden con los MISMOS filtros (Pitfall 8)"
        status: pass
    human_judgment: false
  - id: D4
    description: IndicadoresMes muestra los títulos contractuales y el chip de franja como texto (sin gráficas)
    requirement: PRIOR-04
    verification:
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > muestra los cuatro indicadores y el chip de franja crítica (D-11/D-16)"
        status: pass
    human_judgment: false
  - id: D5
    description: Verificación visual del layout (encabezado con selector teal, grid 4/2×2 de tarjetas, chip) en navegador real
    verification: []
    human_judgment: true
    rationale: "El acabado visual con tokens del tema llega en 02-03; la verificación a humano se hace al cierre de la fase."

# Metrics
duration: 50min
completed: 2026-11-20
status: complete
---

# Phase 02 Plan 02 Summary: Filtros operativos e indicadores del mes coherentes

**El tablero filtra por mes, intersección, actor y franja con la cascada intacta, y los cuatro indicadores del mes se recalculan en el backend sobre el MISMO conjunto filtrado que la lista.**

## Performance

- **Duration:** ~50 min
- **Tasks:** 2 (TDD)
- **Files modified:** 8 (2 creados, 6 modificados)

## Accomplishments
- `GET /api/periodos`: meses con eventos en orden descendente (DISTINCT año-mes con `func.extract` portable); el frontend inicializa el selector en el más reciente con datos (Pitfall 11).
- Filtros compartidos `_aplicar_filtros` en el servicio: mes semiabierto, intersección, actor principal|secundario y franja horaria con `func.extract('hour')` — noche `(h >= 18) | (h < 6)` cruza medianoche (Pitfall 3), límites probados por ambos lados (18:00 incluida, 17:59 excluida, 06:00 excluida, 05:59 incluida).
- `GET /api/indicadores` con los MISMOS filtros que la lista (Pitfall 8): críticos PET < 1 s, PET mínimo, intersección más crítica (cantidad desc → nombre asc, nombre resuelto), eventos con motociclista (principal|secundario, id resuelto sin fallback silencioso) y `franja_critica { franja, rango }` con desempate críticos → volumen → mañana/tarde/noche.
- Medidas nullable: sin datos → `null`/"—", nunca un cero engañoso (D-12).
- Frontend: `FiltrosTablero` (intersección/actor/franja, UI-SPEC paso 5) y `IndicadoresMes` (4 tarjetas con títulos contractuales + chip textual de franja, pasos 3-4) MONTADOS en `Tablero.tsx`; selector de mes en el encabezado (paso 2); `Promise.all` de lista+indicadores con parámetros idénticos en cada cambio.

## Task Commits

Sin commits — regla del usuario de NO ejecutar `git commit`/`git add` (cambios en el árbol de trabajo para revisión).

1. **Task 1: Filtros de periodo y criterios operativos** — RED (5 tests) → GREEN (filtros compartidos + /api/periodos + FiltrosTablero)
2. **Task 2: Indicadores y franja crítica con filtros activos** — RED (5 tests) → GREEN (indicadores() + IndicadoresMes + montaje cableado)

## Files Created/Modified
- `frontend/src/components/FiltrosTablero.tsx` (NUEVO) — fila de filtros intersección/actor/franja
- `frontend/src/components/IndicadoresMes.tsx` (NUEVO) — 4 tarjetas + chip de franja crítica
- `backend/app/services/priorizacion.py` — `_aplicar_filtros`, `periodos()`, `indicadores()`, `_franja_critica()`
- `backend/app/routers/prioridades.py` — filtros en GET /prioridades + GET /periodos + GET /indicadores
- `backend/app/schemas/api.py` — PeriodoDTO, InterseccionCriticaDTO, FranjaCriticaDTO, IndicadoresDTO
- `backend/tests/test_priorizacion.py` — 10 pruebas nuevas (filtros, límites temporales, indicadores, desempates)
- `frontend/src/api/cliente.ts` — Periodo/Indicadores/catálogos + obtenerPeriodos/obtenerIndicadores/obtenerIntersecciones/obtenerActores
- `frontend/src/pages/Tablero.tsx` + `Tablero.test.tsx` — montaje con estado de filtros cableado (6 pruebas)
- `frontend/src/App.test.tsx` — mock por ruta para todos los endpoints del tablero

## Decisions Made
- La franja crítica con filtro de franja activo se calcula sobre el RESTO del día (sin auto-referenciarse); si no hay datos fuera de la franja filtrada, el chip no se muestra.
- `periodos.length === 0` discrimina el estado vacío global (D-08) del vacío por filtros — la distinción fina de copy llega en 02-03.
- IndicadoresDTO usa objetos anidados (interseccion_mas_critica, franja_critica) para que el backend sirva los datos ya resueltos y etiquetados.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Mock de App.test.tsx sin rutas del tablero**
- **Found during:** Task 2
- **Issue:** el mock devolvía el objeto de estado para `/api/periodos` → `periodos.find is not a function` (TypeError no controlado)
- **Fix:** mock por ruta con catálogos, periodos e indicadores vacíos
- **Files modified:** frontend/src/App.test.tsx
- **Verification:** vitest 18/18 pasan

**2. [Rule 1 - Bug] Estado `total` sin uso tras reorganizar el vacío (TS6133)**
- **Found during:** Task 2 (build)
- **Issue:** `tsc` fallaba por variable declarada y no leída
- **Fix:** estado eliminado; el discriminador de vacíos es `periodos.length`
- **Files modified:** frontend/src/pages/Tablero.tsx
- **Verification:** `npm run build` OK, vitest 18/18

**Total deviations:** 2 auto-corregidos (Rule 1 - bugs de ejecución). **Impact:** nulo sobre el alcance del plan.

## Self-Check: PASSED

- Verificación del plan: `uv run --directory backend pytest tests/test_priorizacion.py -q` → 25 passed; `npm --prefix frontend test -- --run` → 18 passed; `npm --prefix frontend run build` → OK.
- Criterios de aceptación por tarea: todos PASS.
- Prohibiciones: sin gráficas ni mini-barras en la franja crítica (solo texto), sin Top 10 separado ni pestañas, sin umbrales configurables.
