---
phase: 04-ejecuci-n-seguimiento-y-comparativo-antes-despu-s
plan: 05
subsystem: ui
tags: [react, vitest, fastapi-error-handling, ux-feedback, gap-closure]

# Dependency graph
requires:
  - phase: 04-01
    provides: registro de ejecución con evidencia (POST multipart) y máquina de estados
  - phase: 04-03
    provides: tarjeta enfocada RegistroEjecucion, cliente.ts procesar() y suites de pruebas
  - phase: 04-04
    provides: umbrales de bandas en /admin con validación server-side 0 < crítico < alto
provides:
  - Bloque de éxito de registro de ejecución PERSISTENTE (sin auto-navegación) con botón "Volver al seguimiento" que navega solo al clic (G-04-1)
  - Normalización del detail 422 de FastAPI en procesar(): array de validación → mensajes .msg legibles unidos; detail string intacto (G-04-2)
  - Pruebas Test 3 ajustado + Test 6 nuevo (RegistroEjecucion) y U3 ajustado + U4 nuevo (Admin)
affects: [05-roles-seguridad-y-exportaci-n, verify-work-4]

# Actuals (#2632)
actuals:
  tokens: 9800
  tasks: 2
  commits: 0

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Normalización de errores en la puerta única del cliente (procesar): detail array de FastAPI → .msg unidos; nunca el objeto crudo en UI"

key-files:
  created: []
  modified:
    - frontend/src/pages/RegistroEjecucion.tsx
    - frontend/src/pages/RegistroEjecucion.test.tsx
    - frontend/src/api/cliente.ts
    - frontend/src/pages/Admin.test.tsx
    - backend/tests/test_tracer.py

key-decisions:
  - "G-04-1: la navegación a /seguimiento vive SOLO en el onClick del botón 'Volver al seguimiento' — cero variantes de cierre automático (la queja de la usuaria era que el mensaje no se alcanzaba a leer)"
  - "G-04-2: la normalización del detail vive SOLO en procesar() — todas las páginas ya renderizan e.message y se benefician sin cambios"
  - "Test obsoleto de test_tracer.py actualizado a la prioridad .mp4-first: cambio deliberado SIN commit de una sesión previa (clips transcodificados a H.264/AAC tras hallazgo UAT fase 03) dejó la aserción .ogv-first obsoleta — aprobado por la usuaria en el gate de regresión"

patterns-established:
  - "Errores 422 de FastAPI: el cliente une los .msg del array de validación con espacio; sin .msg utilizable cae al fallback 'Error {status}'"

requirements-completed: [EXEC-02, COMP-03]

coverage:
  - id: D1
    description: "Tras registrar una ejecución con éxito, el bloque ✓ 'El caso pasó a ● Seguimiento…' permanece visible hasta el clic en 'Volver al seguimiento', que navega a /seguimiento (sin auto-navegación)"
    requirement: EXEC-02
    verification:
      - kind: unit
        ref: "frontend/src/pages/RegistroEjecucion.test.tsx#Test 3"
        status: pass
      - kind: unit
        ref: "frontend/src/pages/RegistroEjecucion.test.tsx#Test 6"
        status: pass
    human_judgment: false
  - id: D2
    description: "Un 422 de umbrales con detail-array de FastAPI muestra el mensaje legible unido de los .msg en error-umbrales (nunca '[object Object]'); un detail string sigue mostrándose textual"
    requirement: COMP-03
    verification:
      - kind: unit
        ref: "frontend/src/pages/Admin.test.tsx#Test U3"
        status: pass
      - kind: unit
        ref: "frontend/src/pages/Admin.test.tsx#Test U4"
        status: pass
    human_judgment: false

# Metrics
duration: 25min
completed: 2026-11-25
status: complete
---

# Plan 04-05: Cierre de gaps G-04-1 y G-04-2 (UAT fase 04) — Summary

**Los dos gaps mayores de la UAT de fase 04 quedaron cerrados sin tocar el backend: el éxito del registro de ejecución ya no desaparece a los 1,8 s y el 422 de umbrales se muestra legible en lugar de "[object Object]".**

## Performance

- **Duration:** 25 min
- **Tasks:** 2 de 2
- **Files modified:** 4 del plan + 1 de corrección de regresión preexistente

## Accomplishments
- **G-04-1:** eliminados la ref `temporizadorNavegacion` y el `setTimeout` de auto-navegación de `RegistroEjecucion.tsx`; el bloque `.exito` con el copy bloqueado permanece en pantalla y debajo se añadió el botón "Volver al seguimiento" (`btn btn-outline-secondary`) que navega a `/seguimiento` solo al clic. Comentario de cabecera actualizado (el patrón "con temporizador" de Evento.tsx quedó obsoleto).
- **G-04-2:** `procesar()` en `cliente.ts` tipa el cuerpo de error como `{ detail?: string | Array<{ msg?: string }> }`; si `detail` es array une los `.msg` legibles con espacio, si es string lo usa tal cual y sin detail utilizable conserva el fallback `Error {status}`. La normalización beneficia a todas las páginas sin cambios adicionales.
- **Pruebas:** Test 3 ajustado (bloque persistente + botón presente) y Test 6 nuevo (flujo completo: el éxito sigue presente tras `waitFor` — la navegación NO ocurre sola — y el clic lleva a la vista /seguimiento); mock del 422 de bandas actualizado al formato REAL de FastAPI (array de validación) y Test U4 nuevo (detail string sigue textual).

## Task Commits

Sin commits — la regla del proyecto deja TODO en el working tree: el usuario revisa, hace staging y commit.

1. **Task 1 (G-04-1):** éxito persistente + botón — cambios en working tree
2. **Task 2 (G-04-2):** normalización detail 422 — cambios en working tree

## Files Created/Modified
- `frontend/src/pages/RegistroEjecucion.tsx` — éxito SIN temporizador; botón "Volver al seguimiento" al clic; ref y clearTimeout eliminadas
- `frontend/src/pages/RegistroEjecucion.test.tsx` — Test 3 ajustado + Test 6 nuevo (navegación solo al clic)
- `frontend/src/api/cliente.ts` — `procesar()` normaliza detail array/string con tipado ampliado
- `frontend/src/pages/Admin.test.tsx` — mock 422 en formato real de FastAPI (array) + opción `detalleBandas` + Test U4 (detail string intacto)
- `backend/tests/test_tracer.py` — corrección de regresión PREEXISTENTE aprobada por la usuaria (ver Deviations)

## Decisions Made
- El botón de éxito usa la clase existente `btn btn-outline-secondary` sin flecha (la variante "←" es de migas, no esta), según el plan.
- La normalización de errores vive solo en `procesar()` — puerta única de errores de la API (T-04-13: el objeto crudo nunca llega a la UI; React escapa por defecto).

## Deviations from Plan

### Auto-fixed Issues

**1. Regresión preexistente (fuera del alcance del plan, aprobada por la usuaria)**
- **Found during:** gate de regresión (verificación 3 del plan)
- **Issue:** `tests/test_tracer.py::test_video_url_usa_la_extension_real_del_clip_en_disco` fallaba (1 failed, 120 passed). El working tree traía SIN commit un cambio deliberado de una sesión previa en `backend/app/services/generador.py` (`_EXTENSIONES_CLIP` de `(".ogv", ".webm", ".mp4")` a `(".mp4", ".ogv", ".webm")` — clips transcodificados a H.264/AAC tras el hallazgo UAT fase 03: los .ogv/.webm no abrían en el Chromium de la usuaria), pero la aserción del test seguía esperando prioridad .ogv. NO fue causada por 04-05 (este plan solo toca frontend).
- **Resolution:** la usuaria eligió "Corregir el test obsoleto" en el gate; `test_tracer.py` actualizado para afirmar la prioridad .mp4-first. Suite backend completa: 121 passed.

## Verification Results

1. ✅ `npm --prefix frontend test -- --run` — 92 passed (9 suites; incluye Test 3 ajustado + Test 6 nuevo y U3 ajustado + U4 nuevo)
2. ✅ `npm --prefix frontend run build` — tsc + vite en verde (355 módulos, sin errores de tipos por el tipado ampliado de `detail`)
3. ✅ `uv run --directory backend pytest tests -q` — 121 passed (regresión intacta; backend de producción SIN cambios)
4. ✅ Puerta de grep: `setTimeout` en `frontend/src/pages/RegistroEjecucion.tsx` → 0 ocurrencias (ni en comentarios)

(La conducta "nunca el literal de objeto" no tiene puerta de grep por diseño — la cubren de extremo a extremo los Tests U3/U4 sobre la ruta real de `procesar()`.)

## Self-Check: PASSED

- Los 4 archivos `files_modified` del plan existen y fueron modificados en el working tree.
- Criterios de aceptación de ambas tareas verificados (ver coverage + Verification Results).
- Sin commits (regla del proyecto); cambios listos para revisión y commit del usuario.
