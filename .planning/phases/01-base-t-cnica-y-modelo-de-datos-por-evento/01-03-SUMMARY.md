---
phase: 01-base-t-cnica-y-modelo-de-datos-por-evento
plan: 03
subsystem: frontend-admin
tags: [react, admin, modal-bootstrap, accesibilidad, vitest, testing-library]
requires: [01-01, 01-02]
provides:
  - Página /admin completa: cargar, purgar (con confirmación), recargar y resumen de estado
  - Componente ConfirmacionAccion (modal React propio, Escape + devolución de foco)
  - Cascarón pulido: paleta institucional en variables CSS, foco visible, smoke tests
affects: [01-04]
tech-stack:
  added:
    - "@testing-library/user-event 14.6.12"
  patterns:
    - modal React propio con clases Bootstrap (sin bundle JS imperativo)
    - cliente fetch tipado con códigos de éxito del contrato (201/200/200/200)
key-files:
  created:
    - frontend/src/pages/Admin.test.tsx
    - frontend/src/components/ConfirmacionAccion.tsx
    - frontend/src/components/Layout.test.tsx
    - frontend/src/index.css
  modified:
    - frontend/src/pages/Admin.tsx
    - frontend/src/api/cliente.ts
    - frontend/src/components/Layout.tsx
    - frontend/src/pages/Inicio.tsx
    - frontend/src/main.tsx
key-decisions:
  - "ConfirmacionAccion es un componente React propio con clases de modal de Bootstrap — sin depender del bundle JS imperativo; cierra con Escape y devuelve el foco al botón que lo abrió"
  - "Los botones Purgar/Recargar se deshabilitan cuando no hay datos que purgar (evita errores 404/409 inútiles)"
  - "Paleta institucional como variables CSS junto a Bootstrap (--cp-tinta #0F2340, --cp-fondo #F3F6FA, semáforo de severidad) con foco visible de 3px"
requirements-completed: [DATA-01, DATA-03]
duration: 40 min
completed: 2026-11-18
coverage:
  - deliverable: Ciclo completo de ingesta desde el navegador sin terminal (D-14/D-20)
    verification:
      - kind: test
        ref: frontend/src/pages/Admin.test.tsx (6 tests: resumen al montar, POST cargar actualiza, confirmación antes de DELETE, recargar en un paso, error conserva estado + mensaje en español, 409 sugiere recargar)
        status: pass
      - kind: command
        ref: npm --prefix frontend test -- --run
        status: pass
    human_judgment: false
  - deliverable: Cascarón pulido y verificado (D-19)
    verification:
      - kind: test
        ref: frontend/src/components/Layout.test.tsx (3 tests: marca, navegación ida y vuelta, subtítulo institucional sin "Vialyzer")
        status: pass
      - kind: command
        ref: npm --prefix frontend run build (tsc strict + vite)
        status: pass
    human_judgment: false
  - deliverable: Experiencia visual completa (contraste medido, navegación total por teclado más allá de Escape/foco)
    human_judgment: true
    rationale: "El alcance de Fase 1 define accesibilidad básica (contraste, foco visible, responsive); la verificación profunda se hace cuando las pantallas maduren (D-27) — verificación diferida registrada en el plan"
---

# Phase 1 Plan 03: Página /admin operable sin terminal — Summary

**El ciclo completo de ingesta (cargar, purgar con confirmación, recargar) funciona desde el navegador, y el cascarón Cali Previene queda pulido con su paleta institucional y verificado con pruebas.**

## Accomplishments

- `Admin.tsx` completa: tres acciones (cargar → 201, purgar → 200 con modal de confirmación, recargar → 200) con estados de carga/éxito/error en español de Colombia; el resumen de estado conserva el último estado válido ante errores y muestra total, periodo, fuente y última ingesta (D-20).
- `ConfirmacionAccion.tsx`: modal React propio con clases de Bootstrap (sin bundle JS imperativo), cierra con Escape y devuelve el foco al botón que lo abrió.
- `cliente.ts` tipado con los cuatro endpoints y sus códigos de éxito del contrato de 01-02; `ErrorApi` con el estado HTTP (el test de 409 verifica la sugerencia de recargar).
- Cascarón pulido: `index.css` con variables de la paleta institucional (tinta #0F2340, fondo #F3F6FA, semáforo de severidad rojo/ámbar/teal), foco visible 3px en todos los controles, nav Bootstrap lista para las pantallas de fases 2–4, subtítulo institucional "Plataforma central CGM Cali y analítica de tráfico" (nunca "Vialyzer"), `lang="es"`.
- Sin banner global de "simulado" ni etiqueta por evento (D-09): la marcación vive en BD y API.

## Tasks Completed

| Task | Name | Result |
|---|---|---|
| 1 | Página /admin completa (TDD) | 6/6 comportamientos verificados por Vitest |
| 2 | Cascarón pulido y verificado | 3/3 smoke tests + build strict OK |

## Verification Results

- `npm --prefix frontend test -- --run` → **11 passed** (6 Admin + 3 Layout + 2 App smoke)
- `npm --prefix frontend run build` → **OK** (tsc strict + vite, 958ms)
- `npm run test` (raíz) → Vitest 11 passed + pytest 24 passed

## Deviations from Plan

- **[Rule 2 - Missing dev dependency] `@testing-library/user-event` añadido** — Found during: Task 1 | Issue: los 6 comportamientos exigen interacción real (clics, teclado); fireEvent crudo no cubre el modal | Fix: instalado `@testing-library/user-event@14.6.12` | Files modified: `frontend/package.json` | Verification: suite verde.

**Total deviations:** 1 auto-fixed. **Impact:** ninguno sobre el contrato.

## Issues Encountered

None

## Self-Check: PASSED

- Archivos `key-files.created/modified` verificados en disco ✓
- Los 2 `<verify>` de las tareas pasan (Vitest + build) ✓
- `npm run test` (verificación del plan) pasa completo ✓
