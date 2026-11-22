---
phase: 02-motor-de-priorizaci-n-y-tablero
plan: 04
subsystem: api, ui, docs
tags: [fastapi, sqlalchemy, react, react-bootstrap, vitest, pytest, gap-closure, uat]

# Dependency graph
requires:
  - phase: 02-01
    provides: ServicioPriorizacion (_dto con criterio), PrioridadDTO, guardia de contrato
  - phase: 02-02
    provides: FiltrosTablero/IndicadoresMes montados, estado de filtros del tablero
  - phase: 02-03
    provides: PanelExplicacion (modal centrado), TablaPrioridades, tema CSS de sketches
provides:
  - Contratos enmendados: UI-SPEC del panel (1 columna, video arriba, max-height 92vh obligatorio), D-13 reinterpretado (fuente/limitaciones a nivel de página), manual actualizado
  - Criterio corto server-side: "Prioritario: {actor} · PET {pet} s" — panel y fila de la tabla pintan el mismo campo
  - Panel rediseñado: video centrado arriba acotado a min(100%, 280px), texto debajo en 1 columna en todos los viewports, sin Fuente/Limitaciones por evento, recurrencia numérica
  - Aviso único de fuente/limitaciones al pie del tablero (data-testid aviso-fuente, siempre visible)
  - max-height: 92vh implementado (.cp-panel y .cp-panel-contenido con overflow-y de seguridad) + red de seguridad CSS automatizada
affects: Fase 3 (pantalla de decisión reutiliza PanelExplicacion rediseñado y el patrón de aviso de página)

# Actuals (#2632)
actuals:
  tokens: 41000
  tasks: 3
  commits: 0

# Tech tracking
tech-stack:
  added:
    - "@types/node (devDependency de TIPOS — desviación documentada de T-02-SC: el test de red de seguridad CSS lee archivos con node:fs/promises; no es dependencia de runtime)"
  patterns:
    - "Contract-first en gap closure: UI-SPEC/D-13 enmendados ANTES del código (orden 1→2→3), con fecha y gap de referencia"
    - "Test de red de seguridad CSS: afirmar el CSS real vía import.meta.url (URL file:// en vitest) + node:fs/promises"
    - "Aviso de página con literal EXACTO como constante de módulo (literales centralizados)"

key-files:
  created: []
  modified:
    - .planning/phases/02-motor-de-priorizaci-n-y-tablero/02-UI-SPEC.md
    - .planning/phases/02-motor-de-priorizaci-n-y-tablero/02-CONTEXT.md
    - docs/manuales/consulta.md
    - backend/app/services/priorizacion.py
    - backend/tests/test_priorizacion.py
    - frontend/src/index.css
    - frontend/src/components/PanelExplicacion.tsx
    - frontend/src/pages/Tablero.tsx
    - frontend/src/pages/Tablero.test.tsx
    - frontend/src/App.test.tsx
    - frontend/tsconfig.json
    - frontend/package.json

key-decisions:
  - "ENMIENDA D-13 (2026-11-20, G-02-16): fuente/limitaciones dejan de mostrarse por evento; aviso ÚNICO al pie del tablero con el literal EXACTO del spec — PRIOR-02 sigue cubierto"
  - "Criterio corto 'Prioritario: {actor} · PET {pet} s' construido SOLO en el backend (_dto): panel y fila comparten el campo sin transformarlo (T-02-10)"
  - "recurrencia_critica ya era int en el DTO — el cambio fue SOLO de render (número puro, sin repetir 'intersección')"
  - "max-height: 92vh implementado en .cp-panel Y .cp-panel-contenido (overflow-y: auto de seguridad) — la omisión histórica del spec era la causa mecánica de G-02-18"
  - "@types/node añadido como devDependency de TIPOS (desviación Rule 1 documentada): sin ella el build TS falla al leer el CSS en el test de red de seguridad; el runtime no cambia"

patterns-established:
  - "Gap closure contract-first: primero los .md del contrato, después el código — evita que el código dispare de nuevo al contrato"
  - "Red de seguridad CSS: test que afirma declaraciones (max-height/1fr) en el archivo real, no el render jsdom"

requirements-completed: [PRIOR-02, PRIOR-04]

coverage:
  - id: D1
    description: Contratos enmendados antes del código — UI-SPEC del panel (1 columna, video arriba, max-height 92vh obligatorio, aviso de página), D-13 reinterpretado, manual actualizado
    requirement: PRIOR-02
    verification:
      - kind: other
        ref: "findstr /c:\"pie del tablero\" 02-UI-SPEC.md → exit 0"
        status: pass
      - kind: other
        ref: "findstr /c:\"ENMIENDA\" 02-CONTEXT.md → exit 0"
        status: pass
      - kind: other
        ref: "findstr /c:\"pie del tablero\" docs/manuales/consulta.md → exit 0"
        status: pass
    human_judgment: false
  - id: D2
    description: Criterio corto EXACTO "Prioritario: {actor} · PET {pet} s" para actor prioritario y no prioritario; DTO conserva fuente/periodo/limitaciones/recurrencia (sin regresión D-13)
    requirement: PRIOR-02
    verification:
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_prioridad_simulada_expone_fuente_periodo_y_criterio"
        status: pass
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_criterio_corto_con_actor_no_prioritario"
        status: pass
      - kind: integration
        ref: "backend/tests/test_priorizacion.py::test_evento_no_simulado_expone_fuente_de_bd_sin_marca"
        status: pass
    human_judgment: false
  - id: D3
    description: Panel sin Fuente/Limitaciones por evento; recurrencia numérica dentro del panel; criterio corto mostrado; pill DATOS SIMULADOS conservada (D-12)
    requirement: PRIOR-02
    verification:
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > clic en el evento abre el modal con la explicación completa (D-13)"
        status: pass
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > evento no simulado no lleva la marca DATOS SIMULADOS"
        status: pass
    human_judgment: false
  - id: D4
    description: Aviso único de fuente/limitaciones al pie del tablero, siempre visible (data-testid aviso-fuente)
    requirement: PRIOR-02
    verification:
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > aviso único de fuente y limitaciones al pie del tablero (G-02-16, D-13 enmendado)"
        status: pass
    human_judgment: false
  - id: D5
    description: max-height 92vh + grid 1fr en el CSS real, sin regla de dos columnas (210px) — red de seguridad automatizada
    requirement: PRIOR-04
    verification:
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > red de seguridad CSS: panel 1 columna con max-height 92vh (G-02-18)"
        status: pass
    human_judgment: false
  - id: D6
    description: Verificación visual en navegador del panel rediseñado (video centrado arriba, modal completo sin scroll en escritorio y móvil)
    verification: []
    human_judgment: true
    rationale: "El ajuste visual real (altura renderizada, centrado del video) requiere navegador; la red de seguridad CSS y la suite cubren lo declarado. Queda para el re-test del UAT tras este plan (tests 16 y 18)."

# Metrics
duration: 75min
completed: 2026-11-21
status: complete
---

# Phase 02 Plan 04: Cierre de brechas G-02-16/G-02-18 — Panel de explicación rediseñado Summary

**El panel de explicación muestra el video centrado arriba y el texto debajo en una columna, sin Fuente ni Limitaciones repetidas por evento (pasan a un aviso único al pie del tablero), con criterio corto "Prioritario: {actor} · PET {pet} s" y recurrencia numérica — y el modal vuelve a caber en pantalla con max-height: 92vh.**

## Performance

- **Duration:** ~75 min
- **Tasks:** 3 (Task 1 contratos, Tasks 2-3 TDD)
- **Files modified:** 12 (10 del plan + tsconfig/package.json por desviación documentada)

## Accomplishments
- **Task 1 (contratos primero):** `02-UI-SPEC.md` — panel enmendado (1 columna en TODOS los viewports, video centrado arriba acotado, max-height 92vh OBLIGATORIO con overflow de seguridad, contenido reducido, aviso único de página con literal EXACTO) y fila "Mini-frase de criterio" del Copywriting Contract enmendada con ambos ejemplos (fix del WARNING del checker); `02-CONTEXT.md` — D-13 con ENMIENDA de alcance; `docs/manuales/consulta.md` actualizado.
- **Task 2 (TDD, RED→GREEN):** criterio corto en `_dto()` de `priorizacion.py`; tests de igualdad exacta para actor prioritario ("Prioritario: motociclista · PET 0,74 s") y no prioritario ("Prioritario: otro actor vial · PET 1,40 s"); sin regresión del DTO (fuente/periodo/limitaciones intactos).
- **Task 3 (TDD, RED→GREEN):** `index.css` — `.cp-panel` con max-height: 92vh, `.cp-panel-contenido` con max-height + overflow-y de seguridad, `.cp-panel-grid` a `1fr`, `.cp-panel-video` centrado con hijo acotado a `min(100%, 280px)`, media query móvil simplificado (ya no hay dos columnas que colapsar); `PanelExplicacion.tsx` sin Fuente/Limitaciones, recurrencia numérica con etiqueta llana; `Tablero.tsx` con `AVISO_FUENTE_LIMITACIONES` (constante de módulo) y `data-testid="aviso-fuente"` siempre visible; tests reescritos (mocks con criterio corto, panel sin Fuente/Limitaciones, recurrencia "12" dentro del panel con `within`, aviso de página, red de seguridad CSS); `App.test.tsx` con mocks al formato corto.

## Task Commits

Sin commits — regla del usuario de NO ejecutar `git commit`/`git add` (cambios en el árbol de trabajo para revisión).

## Files Created/Modified
- `.planning/phases/02-motor-de-priorizaci-n-y-tablero/02-UI-SPEC.md` — contrato del panel enmendado (G-02-16/G-02-18) + mini-frase del Copywriting Contract
- `.planning/phases/02-motor-de-priorizaci-n-y-tablero/02-CONTEXT.md` — D-13 con ENMIENDA de alcance
- `docs/manuales/consulta.md` — panel y aviso de página documentados
- `backend/app/services/priorizacion.py` — criterio corto en `_dto()` (docstring con la enmienda)
- `backend/tests/test_priorizacion.py` — igualdad exacta + test de actor no prioritario (RED→GREEN)
- `frontend/src/index.css` — panel 1 columna, video centrado/acotado, max-height 92vh, overflow de seguridad
- `frontend/src/components/PanelExplicacion.tsx` — dl reducido, recurrencia numérica, docstring
- `frontend/src/pages/Tablero.tsx` — aviso único de página (constante + data-testid)
- `frontend/src/pages/Tablero.test.tsx` — mocks y aserciones al contrato nuevo + red de seguridad CSS
- `frontend/src/App.test.tsx` — mocks al formato corto
- `frontend/tsconfig.json` + `frontend/package.json` — @types/node (desviación)

## Decisions Made
- El test de red de seguridad CSS afirma el ARCHIVO (declaraciones max-height/1fr), no el render jsdom — jsdom no calcula layout y vitest 5 con `css: false` entrega los CSS importados vacíos (probado: import normal, ?raw y estilos inyectados devuelven "").
- `import.meta.url` en vitest SÍ es URL file:// del módulo de prueba — `node:fs/promises` + `new URL("../index.css", import.meta.url)` lee el CSS real sin rutas absolutas.
- El aviso de página usa el literal EXACTO del spec como constante de módulo, SIEMPRE renderizado (sin condicional) para que el funcionario lo vea también con BD vacía o cargando.

## Deviations from Plan

1. **[Rule 1 - Missing critical] @types/node añadido como devDependency (T-02-SC decía "sin dependencias nuevas")**
   - **Found during:** Task 3 (build)
   - **Issue:** la red de seguridad CSS necesita leer el archivo CSS; sin types node el `tsc` del build falla (TS2591) y sin el test no hay verificación automatizada de G-02-18
   - **Fix:** `npm i -D @types/node` + `types: ["node"]` en tsconfig
   - **Files modified:** frontend/package.json, frontend/package-lock.json, frontend/tsconfig.json
   - **Verification:** build OK + suite 36/36
   - **Justificación:** es una devDependency de TIPOS (no runtime), mínima para verificar G-02-18; se documenta como desviación para trazabilidad de T-02-SC
2. **[Rule 1 - Bug] El import de CSS en vitest 5/jsdom devuelve string vacío**
   - **Found during:** Task 3
   - **Issue:** import normal, `?raw` y estilos inyectados devolvieron "" (css: false + jsdom)
   - **Fix:** lectura del archivo real vía `import.meta.url` (URL file:// en vitest) + node:fs/promises
   - **Files modified:** frontend/src/pages/Tablero.test.tsx
   - **Verification:** test verde

**Total deviations:** 2 auto-corregidas (1 de alcance T-02-SC documentada, 1 bug de test). **Impact:** nulo sobre el alcance del gap; suite completa verde.

## Self-Check: PASSED

- Verificación del plan: `uv run --directory backend pytest tests/test_priorizacion.py -q` → 26 passed; `npm --prefix frontend test -- --run` → 36 passed (4 archivos); `npm --prefix frontend run build` → OK; findstr de Task 1 → exit 0 en los tres contratos.
- Criterios de aceptación por tarea: todos PASS.
- G-02-16 y G-02-18 cerrados según el diagnóstico: contrato enmendado primero, criterio corto server-side, panel 1 columna con video centrado, max-height 92vh implementado.
- Prohibiciones: sin "Vialyzer"/"KPI" en manual; `bandaDe` solo mapea; sin commits (regla del usuario).
- Pendiente humano: re-test visual del panel en navegador (tests 16 y 18 del UAT) — la usuaria confirma el rediseño.
