---
phase: 05-roles-seguridad-y-exportaci-n
plan: 03
subsystem: ui
tags: [react, roles, sketch-011, menu-por-rol, mis-casos, rutas]

# Dependency graph
requires:
  - phase: 05-01
    provides: SesionContexto (useSesion), RutaProtegida guard básico, GET /api/ejecucion/mis-casos, Login con Toast
  - phase: 05-02
    provides: patrón tabla+modal de la sección Usuarios (referencia de estilo para Mis casos)
provides:
  - Menú por rol (SECCIONES_POR_ROL en Layout) — lo prohibido ni aparece (sketch 011)
  - Aterrizaje por rol (ATERRIZAJE_POR_ROL) + RutaProtegida con prop roles + toast de acceso directo
  - Vista /mis-casos del rol operación (listarMisCasos en cliente.ts)
  - Acciones condicionadas en Tablero (panel), Evento (decisión/anular/cierre) y Seguimiento (Registrar ejecución)
affects: [05-04, 05-05, verify-work-5]

# Actuals (#2632)
actuals:
  tokens: 80000
  tasks: 2
  commits: 0

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Menú por rol: SECCIONES_POR_ROL como Record<RolUsuario, Seccion[]> — el menú se arma filtrando por useSesion().rol; lo prohibido ni aparece (sin candados)"
    - "Guard por ruta: RutaProtegida roles=[...] + ATERRIZAJE_POR_ROL — URL directa fuera del rol redirige al aterrizaje + toast, nunca 403"
    - "Acciones condicionadas: puedeDecidir en Evento/PanelExplicacion, puedeEjecutar en Seguimiento — ocultar el botón es UX, el control real es require_rol"

key-files:
  created:
    - frontend/src/pages/MisCasos.tsx
    - frontend/src/pages/MisCasos.test.tsx
  modified:
    - frontend/src/components/Layout.tsx
    - frontend/src/components/Layout.test.tsx
    - frontend/src/components/RutaProtegida.tsx
    - frontend/src/components/PanelExplicacion.tsx
    - frontend/src/App.tsx
    - frontend/src/pages/Tablero.test.tsx
    - frontend/src/pages/Evento.tsx
    - frontend/src/pages/Evento.test.tsx
    - frontend/src/pages/Seguimiento.tsx
    - frontend/src/pages/Seguimiento.test.tsx
    - frontend/src/pages/Decisiones.test.tsx
    - frontend/src/pages/Comparativos.test.tsx
    - frontend/src/pages/RegistroEjecucion.test.tsx
    - frontend/src/api/cliente.ts

key-decisions:
  - "Menú por la tabla BLOQUEADA del UI-SPEC (sketch 011): consulta [Tablero, Decisiones, Seguimiento, Exportar] · decision [+Comparativos] · operacion [Tablero, Mis casos, Seguimiento, Decisiones — sin Exportar, D-02] · administracion [todo]"
  - "«Inicio» se renombra a «Tablero» (sketch 011) — el enlace del menú y el del aviso de evento no encontrado comparten nombre (getAllByRole en tests)"
  - "El placeholder de /exportar vive en App.tsx (ruta con roles [consulta, decision, administracion]) — se elimina en 05-04 cuando exista la página real"
  - "El flag del toast vive en RutaProtegida (render del aterrizaje): el Navigate y el ToastContainer se montan juntos — el toast se muestra ~4 s"

patterns-established:
  - "Acciones por rol en pantallas: puedeDecidir (decision/administracion) para decidir/anular/cerrar; puedeEjecutar (operacion/administracion) para Registrar ejecución — la información de lectura es transversal (D-01)"

requirements-completed: [ROLE-01, ROLE-02, ROLE-03]

coverage:
  - id: D1
    description: "El menú muestra SOLO las secciones del rol (tabla bloqueada); cada rol aterriza en su pantalla natural; URL directa fuera del rol → aterrizaje + toast sin 403"
    requirement: ROLE-01
    verification:
      - kind: unit
        ref: "frontend/src/pages/Decisiones.test.tsx#Test 6 (menú por rol)"
        status: pass
      - kind: unit
        ref: "frontend/src/components/RutaProtegida.tsx"
        status: pass
    human_judgment: false
  - id: D2
    description: "Operación ve 'Mis casos' con SOLO sus casos asignados (filtro server-side), acciones por estado y vencidos primero con tag de días"
    requirement: ROLE-02
    verification:
      - kind: unit
        ref: "frontend/src/pages/MisCasos.test.tsx"
        status: pass
    human_judgment: false
  - id: D3
    description: "Las acciones de decisión/cierre solo aparecen para Decisión y Administración; 'Registrar ejecución' solo para Operación y Administración — la lectura es transversal"
    requirement: ROLE-01
    verification:
      - kind: unit
        ref: "frontend/src/pages/Seguimiento.test.tsx#Test 5 (rol operación)"
        status: pass
      - kind: unit
        ref: "frontend/src/pages/Evento.test.tsx"
        status: pass
    human_judgment: false

# Metrics
duration: "1 sesión (28-nov)"
completed: 2026-11-28
status: complete
---

# Plan 05-03: Experiencia por rol (sketch 011) — Summary

**La cara visible de la matriz de permisos: cada rol ve solo sus secciones, aterriza en su pantalla natural y las acciones que no le corresponden ni aparecen — sin candados ni páginas 403. El rol operación tiene su vista "Mis casos" con los casos que el backend le asigna.**

## Performance

- **Duration:** 1 sesión
- **Tasks:** 2 de 2
- **Files:** 2 creados + 14 modificados

## Accomplishments

### Task 1 — Menú y aterrizaje por rol + acciones condicionadas (sketch 011)
- **Layout.tsx:** constante `SECCIONES_POR_ROL` con la tabla bloqueada del UI-SPEC (consulta: Tablero·Decisiones·Seguimiento·Exportar; decisión: +Comparativos; operación: Tablero·**Mis casos**·Seguimiento·Decisiones — sin Exportar, D-02; administración: todo). El menú se arma filtrando por `useSesion().rol` — lo prohibido ni aparece. "Inicio" renombrado a "Tablero".
- **RutaProtegida:** prop `roles` + `ATERRIZAJE_POR_ROL` — URL directa fuera del rol redirige al aterrizaje natural + toast "Esa sección no está disponible para tu rol." (ToastContainer en el render del aterrizaje, ~4 s). JAMÁS página 403.
- **App.tsx:** roles por ruta — /admin → [administracion], /mis-casos → [operacion], /ejecucion/:id → [operacion, administracion], /exportar → [consulta, decision, administracion] (placeholder sobrio "Sección disponible en breve" hasta 05-04, hallazgo F-6).
- **Acciones condicionadas:** PanelExplicacion ("Decidir este caso" solo decisión/administración; consulta/operación ven el panel en solo lectura con una nota), Evento (anular + formulario de decisión + acciones del decisor solo `puedeDecidir`), Seguimiento ("Registrar ejecución" solo operación/administración con `puedeEjecutar`).

### Task 2 (tdd) — Vista "Mis casos" (D-01, ROLE-02)
- `MisCasos.tsx` en /mis-casos (RutaProtegida roles=[operacion]): nota explicativa con el copy bloqueado, tabla densa con columnas Intersección (+sub-línea recomendación·v{n}), PET coma decimal, Fecha objetivo, Estado (pill servida), Acción ("Registrar ejecución" → /ejecucion/:id en pendientes; "Ver evidencia" en ejecutados). Vencida con banda naranja + tag "▲ N días vencido" (hereda sketch 007). Guard de carreras solicitudVigente. Copies bloqueados: vacío/carga/error.
- `cliente.ts`: `listarMisCasos()` — el filtro lo impone el backend (el cliente NUNCA envía el filtro, T-5-16).

## Task Commits

Sin commits del agente — todo queda en el working tree para revisión y commit del usuario.

## Deviations from Plan

### Auto-fixed Issues

**1. [Regla 1 — tests] Siete suites desincronizadas con el menú por rol**
- **Found during:** suite completa
- **Issue:** (a) Layout.test buscaba el enlace "Inicio" (renombrado "Tablero"); (b) Decisiones Test 6 afirmaba "entre Inicio y Administración" con sesión de decisión — el rol decisión ya NO ve Administración (lo prohibido ni aparece); (c) Tablero/Evento/RegistroEjecucion montan componentes sueltos o App sin stub de /api/auth/me → `SECCIONES_POR_ROL[undefined].map` / redirección a login; (d) Seguimiento Test 5 afirmaba "Registrar ejecución" con sesión de decisión; (e) Comparativos Test 5 sin stub de auth/me → body vacío; (f) MisCasos Test 1 afirmaba filas sin esperar la carga async.
- **Fix:** testids/nombres actualizados al contrato del sketch 011; SesionContexto.Provider con sesión de administración inyectada en Tablero.test (componente suelto); stubs de /api/auth/me con el rol que corresponde por prueba (decisión en Evento, operación en RegistroEjecucion/Seguimiento Test 5); afirmaciones async con findBy.

**Total deviations:** 1 auto-fixed con 6 ajustes de pruebas. **Impact:** menor — ninguna lógica de producto alterada; los tests ahora verifican el contrato por rol.

## Verification Results

1. ✅ `npm --prefix frontend test -- --run` — **115 passed** (111 + MisCasos 4; suite completa por rol)
2. ✅ `npm --prefix frontend exec tsc -- --noEmit` — sin errores
3. ✅ `npm --prefix frontend run build` — build de producción verde

## Authentication Gates

Ninguno.

## Notes for Next Plans
- **05-04** elimina el placeholder de /exportar (App.tsx) y crea la página real con las fichas por rol (D-02).
- **05-05** añade la tarjeta "📋 Catálogo de recomendaciones" al panel (la sección de usuarios ya vive en /admin).
