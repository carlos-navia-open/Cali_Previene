---
phase: 02-motor-de-priorizaci-n-y-tablero
plan: 03
subsystem: ui, docs
tags: [react, react-bootstrap, accesibilidad, localStorage, vitest, manual]

# Dependency graph
requires:
  - phase: 02-01
    provides: Tablero.tsx en la ruta /, PrioridadDTO con explicación auditable, cliente tipado
  - phase: 02-02
    provides: FiltrosTablero, IndicadoresMes, estado de filtros cableado a lista e indicadores
provides:
  - TablaPrioridades (columnas # · PET · Severidad · Intersección · Actores · Fecha · hora → Ver → Fijar, Fijar SIEMPRE última)
  - PanelExplicacion (modal centrado, cierre triple Esc/✕/capa, foco devuelto al activador, video o aviso D-07)
  - CoachMark de primera visita (cp:coach-visto, una sola vez)
  - Fijar intersecciones persistente (cp:intersecciones-fijadas, degradación silenciosa en AMBAS claves)
  - Tema visual de sketches (index.css) + fuentes Google (index.html)
  - Manual del funcionario docs/manuales/consulta.md completo
affects: Fase 3 (pantalla de decisión reutiliza PanelExplicacion y el patrón de fila), Fase 4 (bandas fijas)

# Actuals (#2632)
actuals:
  tokens: 42000
  tasks: 3
  commits: 0

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Modal accesible con patrón ConfirmacionAccion: foco guardado/restaurado por efecto sobre `abierto`"
    - "localStorage con degradación silenciosa: try/catch + validación de shape + retorno seguro (AMBAS claves)"
    - "bandaDe SOLO mapea el campo banda del backend a clase CSS — nunca deriva severidad del PET en el navegador"

key-files:
  created:
    - frontend/src/components/TablaPrioridades.tsx
    - frontend/src/components/PanelExplicacion.tsx
    - frontend/src/components/CoachMark.tsx
    - frontend/src/utils/formato.ts
    - frontend/src/utils/preferencias.ts
  modified:
    - frontend/src/pages/Tablero.tsx
    - frontend/src/pages/Tablero.test.tsx
    - frontend/src/index.css
    - frontend/index.html
    - docs/manuales/consulta.md

key-decisions:
  - "Columna Fijar SIEMPRE última (corrección doble de la usuaria, sketch 000-transversales)"
  - "CloseButton con aria-label='Cerrar' SIEMPRE (el default es 'Close' en inglés — Pitfall 6)"
  - "bandaDe solo mapea el campo `banda` del backend a clase CSS; la severidad NUNCA se calcula en el navegador (decisión de stack)"
  - "Storage corrupto/denegado degrada sin excepción en cp:intersecciones-fijadas Y cp:coach-visto (criterio de aceptación explícito)"
  - "Tooltip Severidad con límite abierto: 'Crítico: menos de 1 s · Alto: 1 a 3 s · Moderado: 3 s o más' (enmienda 2026-11-19)"
  - "Delta VIDEO-02 registrada: el requisito literal añade '— no corresponde al evento real' y el UI-SPEC aprobado bloquea solo 'CLIP DE DEMOSTRACIÓN' (gobierna el UI-SPEC)"

patterns-established:
  - "estrella aria-pressed con etiquetas 'Fijar intersección {nombre}' / 'Quitar fijación de {nombre}'"
  - "fila de tabla enfocable (tabIndex 0) con Enter para abrir el panel"
  - "formato es-CO centralizado en utils/formato.ts con Intl (nunca replace ad-hoc)"

requirements-completed: [PRIOR-02, PRIOR-03, PRIOR-04]

coverage:
  - id: D1
    description: Clic o Enter en el evento abre el modal centrado con fuente, mes, criterio, recurrencia, limitaciones y marca Datos simulados según es_simulado
    requirement: PRIOR-02
    verification:
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > clic en el evento abre el modal con la explicación completa (D-13)"
        status: pass
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > evento no simulado no lleva la marca DATOS SIMULADOS"
        status: pass
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > fila accesible por teclado: Enter abre el panel"
        status: pass
    human_judgment: false
  - id: D2
    description: Cierre triple (Esc / ✕ / backdrop) funciona y el foco vuelve a la fila activadora
    requirement: PRIOR-02
    verification:
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > los TRES mecanismos de cierre funcionan y el foco vuelve a la fila (Test 2)"
        status: pass
    human_judgment: false
  - id: D3
    description: Video con URL muestra player con marca CLIP DE DEMOSTRACIÓN; null muestra 'Video no disponible para este evento'
    requirement: PRIOR-02
    verification:
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > video con URL muestra player con marca; null muestra el aviso exacto (D-07, Test 3)"
        status: pass
    human_judgment: false
  - id: D4
    description: Fijar intersección persiste IDs en localStorage, limita la consulta y alterna etiquetas accesibles; sobrevive entre visitas
    requirement: PRIOR-03
    verification:
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > fijar intersección persiste IDs y limita la consulta (D-17/D-18, Test 4)"
        status: pass
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > fijación previa se restaura entre visitas"
        status: pass
    human_judgment: false
  - id: D5
    description: Coach-mark de primera visita con Entendido; storage corrupto/denegado degrada sin excepción en ambas claves
    requirement: PRIOR-04
    verification:
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > coach-mark aparece una sola vez hasta Entendido (Test 5)"
        status: pass
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > storage corrupto o denegado degrada sin excepción en AMBAS claves"
        status: pass
    human_judgment: false
  - id: D6
    description: Estados diferenciados (carga, error, BD vacía, filtro sin resultados, un solo evento) con copy y acciones contractuales; nombre largo íntegro
    requirement: PRIOR-04
    verification:
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > estado BD vacía usa el copy contractual y enlaza a administración (D-08, Task 2)"
        status: pass
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > filtro sin resultados muestra 'Ningún evento coincide' + 'Limpiar filtros' (Task 2)"
        status: pass
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > un solo evento conserva las cuatro medidas válidas (zero-one-many, Task 2)"
        status: pass
      - kind: automated_ui
        ref: "frontend/src/pages/Tablero.test.tsx > backstop: el nombre largo 'Carrera 56 - Calle 9' permanece íntegro (Task 2)"
        status: pass
    human_judgment: false
  - id: D7
    description: Manual del funcionario completo (consulta.md) con bandas abiertas, fuente institucional y sin términos prohibidos
    requirement: PRIOR-02
    verification:
      - kind: other
        ref: "uv run --directory backend python -c (assert tablero/Datos simulados/sin Vialyzer/sin KPI) → Manual OK"
        status: pass
    human_judgment: false
  - id: D8
    description: Verificación visual en navegador (jerarquía de PET, tabla desplazable, modal centrado sin scroll, copy bloqueado, nombre largo) — el human-check del plan
    verification: []
    human_judgment: true
    rationale: "Es la comprobación visual del <human-check> del plan: complementa (no reemplaza) las pruebas automáticas y requiere navegador real escritorio + viewport móvil. Nota de reproducibilidad: los clips son .ogv (Theora) — Chrome/Edge/Firefox los reproducen; Safari NO (decisión abierta registrada en el ledger del plan)."

# Metrics
duration: 65min
completed: 2026-11-20
status: complete
---

# Phase 02 Plan 03 Summary: Panel de explicación, fijar intersecciones y acabado del tablero

**El funcionario abre cualquier evento y entiende por qué es prioritario (modal centrado con video o aviso, cierre triple y foco restaurado), fija intersecciones que persisten en su navegador, y cuenta con el tema visual de los sketches y el manual de consulta.**

## Performance

- **Duration:** ~65 min (incluye reanudación tras pausa)
- **Tasks:** 3 (Tasks 1-2 TDD, Task 3 docs)
- **Files modified:** 9 (5 creados, 4 modificados)

## Accomplishments
- `TablaPrioridades.tsx`: tabla densa con orden de columnas bloqueado `# · PET · Severidad · Intersección · Actores · Fecha · hora → Ver → Fijar` (Fijar SIEMPRE última), mini-frase de criterio siempre visible, tooltips educativos con textos EXACTOS del UI-SPEC (hover + foco), fila enfocable con Enter, estrella ☆/★ con aria-pressed y etiquetas contractuales.
- `PanelExplicacion.tsx`: modal centrado sobre máscara con blur (sketch 002), grilla 210px+1fr (1 columna en móvil), pill DATOS SIMULADOS por evento, fuente/periodo/criterio/recurrencia/limitaciones, video con marca "CLIP DE DEMOSTRACIÓN" o aviso exacto "Video no disponible para este evento", cierre triple y foco devuelto a la fila activadora.
- `CoachMark.tsx` + `utils/preferencias.ts`: aviso de primera visita con copy bloqueado y botón "Entendido"; localStorage con degradación silenciosa validada para AMBAS claves (JSON malformado y storage que lanza).
- Tema visual completo en `index.css` (tokens de severidad con `--cp-alto-fondo`/`--cp-moderado-fondo`, `--cp-fijar` renombrado desde `--cp-amber`, panel centrado, coach teal, selector de mes teal) y fuentes Google (Inter, Space Grotesk, IBM Plex Mono) en `index.html`.
- Estados diferenciados probados: carga ("Cargando eventos…"), error con "Reintentar", BD vacía (D-08 con "Ir a administración"), filtros sin resultados ("Ningún evento coincide con los filtros" + "Limpiar filtros"), un solo evento (zero-one-many) y backstop del nombre largo "Carrera 56 - Calle 9" íntegro.
- `docs/manuales/consulta.md` redactado completo en español colombiano: regla de priorización, selector de mes, indicadores, filtros, fijación, lectura de severidad con bandas abiertas ("Moderado: 3 s o más"), panel de explicación, estados y uso móvil.

## Task Commits

Sin commits — regla del usuario de NO ejecutar `git commit`/`git add` (cambios en el árbol de trabajo para revisión).

1. **Task 1: Panel de explicación accesible + fijar intersecciones** — tests primero (cierre triple, video sí/no, fijación, coach, storage) → componentes + integración en Tablero
2. **Task 2: Estados del tablero y diseño responsive** — pruebas de estados diferenciados + tema CSS + fuentes
3. **Task 3: Manual de consulta** — consulta.md completo + verificación de contrato (sin términos prohibidos)

## Files Created/Modified
- `frontend/src/components/TablaPrioridades.tsx` (NUEVO) — tabla densa con Fijar al final
- `frontend/src/components/PanelExplicacion.tsx` (NUEVO) — modal centrado accesible
- `frontend/src/components/CoachMark.tsx` (NUEVO) — aviso de primera visita
- `frontend/src/utils/formato.ts` (NUEVO) — formatoPet/formatoFechaHora/claseBanda es-CO
- `frontend/src/utils/preferencias.ts` (NUEVO) — localStorage con degradación silenciosa
- `frontend/src/pages/Tablero.tsx` — integra tabla, panel, coach, fijación y limpiar filtros
- `frontend/src/pages/Tablero.test.tsx` — 20 pruebas (32 en total con el resto de la suite)
- `frontend/src/index.css` — tema completo de sketches
- `frontend/index.html` — Google Fonts
- `docs/manuales/consulta.md` — manual del funcionario completo

## Decisions Made
- El test de video (D-07) requiere re-montar el componente tras cambiar el stub de fetch: cambiar el stub solo no dispara refetch (los filtros no cambian) — quedó documentado en el propio test.
- El chip de franja crítica y el pill "DATOS SIMULADOS" usan los tokens de fondo del tema (`--cp-aviso-fondo`/`--cp-aviso-borde`) en lugar de tokens nuevos.
- El CTA "Ir a administración" usa `Link` de react-router con clases de botón (IN-05: navegación por cliente) — `Button to=` de react-bootstrap no está disponible en la versión instalada.
- **Delta VIDEO-02 (trazabilidad):** el requisito VIDEO-02 literal dice "CLIP DE DEMOSTRACIÓN — no corresponde al evento real"; el UI-SPEC aprobado bloquea solo la marca corta "CLIP DE DEMOSTRACIÓN". Gobierna el UI-SPEC (aprobado con la usuaria); la delta queda registrada aquí.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Test D-07: cambiar el stub de fetch no dispara refetch**
- **Found during:** Task 1 (reanudación tras pausa)
- **Issue:** `vi.unstubAllGlobals()` + nuevo stub no re-ejecutan `cargarDatos` (los filtros no cambian); la tabla conservaba los datos viejos y el panel abría con la prioridad anterior (con video)
- **Fix:** `cleanup()` + re-montar con el stub nuevo dentro del mismo test
- **Files modified:** frontend/src/pages/Tablero.test.tsx
- **Verification:** vitest 32/32

**2. [Rule 1 - Bug] Matches ambiguos en pruebas de estados (multiple elements)**
- **Found during:** Task 2
- **Issue:** "Cargando eventos…", "0,74 s" y "Carrera 56 - Calle 9" aparecen en varios nodos → `Found multiple elements`
- **Fix:** `findAllByText(...).length` y aserciones por lista
- **Files modified:** frontend/src/pages/Tablero.test.tsx
- **Verification:** vitest 32/32

**3. [Rule 1 - Bug] Test de carga: resolver pendientes por ruta (TypeError intersecciones.map)**
- **Found during:** Task 2
- **Issue:** el resolver único entregaba el cuerpo de prioridades a TODAS las llamadas pendientes (incluidas /api/intersecciones) → `intersecciones.map is not a function`
- **Fix:** cola de pendientes con URL; cada una se resuelve con su cuerpo por ruta
- **Files modified:** frontend/src/pages/Tablero.test.tsx
- **Verification:** vitest 32/32

**4. [Rule 1 - Bug] Button to= no soportado por react-bootstrap instalado (TS2322)**
- **Found during:** Task 1 (build)
- **Issue:** `<Button to="/admin">` no existe en la firma tipada de la versión instalada
- **Fix:** `<Link className="btn btn-primary btn-sm">` (IN-05)
- **Files modified:** frontend/src/pages/Tablero.tsx
- **Verification:** `npm run build` OK

**5. [Rule 1 - Bug] Verify del manual: case exacto "Datos simulados"**
- **Found during:** Task 3
- **Issue:** el verify exige el literal con mayúscula inicial; el manual solo tenía "DATOS SIMULADOS"
- **Fix:** frase añadida con la forma "Datos simulados" referenciando la interfaz
- **Files modified:** docs/manuales/consulta.md
- **Verification:** comando verify del plan → "Manual OK"

**Total deviations:** 5 auto-corregidos (todos Rule 1 - bugs de ejecución/test). **Impact:** nulo sobre el alcance; suite completa verde.

## Self-Check: PASSED

- Verificación del plan: `npm --prefix frontend test -- --run` → 32 passed (4 archivos); `npm --prefix frontend run build` → OK (typecheck limpio); `uv run --directory backend pytest tests/test_priorizacion.py -q` → 25 passed (contrato de ranking consumido por la pantalla); verify del manual → "Manual OK".
- Criterios de aceptación por tarea: todos PASS.
- Prohibiciones verificadas: sin nivel de confianza ni insignias Alto/Medio/Bajo, sin "KPI" ni "Vialyzer" en interfaz ni manual, sin pantalla de decisión en el panel (solo explicación + vista previa), sin librería de iconos (glifos Unicode).
- Pendiente humano (`<human-check>` del plan, no bloqueante para las pruebas): revisión visual en navegador escritorio + móvil (jerarquía de PET, modal sin scroll, copy bloqueado). Nota: clips .ogv (Theora) no reproducen en Safari — decisión abierta para la demo (Chrome/Edge/Firefox OK; transcodificación o plan B --desde-carpeta si la demo exige Safari).
