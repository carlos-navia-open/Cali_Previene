---
phase: 05-roles-seguridad-y-exportaci-n
plan: 06
subsystem: ui
tags: [react, sesion, inactividad, d07, sketch-011]

# Dependency graph
requires:
  - phase: 05-01
    provides: SesionContexto (setManejadorSesionExpirado), ventana deslizante server-side de 30 min (usuario_actual), Login.tsx con alertas
provides:
  - AvisoInactividad: modal NO bloqueante a los 28 min con copies bloqueados («¿Sigues ahí?», «Seguir conectado», «Cerrar sesión ahora»)
  - Temporizador de cortesía en SesionContexto (marca de actividad por interacción; tick de 15 s) — el reloj autoritativo sigue siendo ultima_actividad del server
  - Alerta informativa de sesión expirada en /login («Tu sesión se cerró por inactividad. Vuelve a ingresar.») con flag sessionStorage cp:sesion-expirada
affects: [verify-work-5]

# Actuals (#2632)
actuals:
  tokens: 30000
  tasks: 1
  commits: 0

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Flag de sesión expirada por sessionStorage (cp:sesion-expirada): sobrevive a la carrera de redirecciones entre el navigate del cierre y el Navigate declarativo de RutaProtegida; Login lo lee UNA vez y lo limpia"
    - "Temporizador de cortesía: intervalo de 15 s que consulta la marca de actividad — NADA decide por el backend (D-07, Don't Hand-Roll)"

key-files:
  created:
    - frontend/src/components/AvisoInactividad.tsx
    - frontend/src/components/AvisoInactividad.test.tsx
  modified:
    - frontend/src/contexto/SesionContexto.tsx
    - frontend/src/pages/Login.tsx

key-decisions:
  - "El flag de expiración viaja por sessionStorage y NO por location.state: RutaProtegida redirige al ver la sesión nula (con su propio state {from}) y sobrescribiría el state del navigate del cierre — el storage sobrevive a esa carrera y Login lo limpia al leerlo"
  - "«Seguir conectado» llama a GET /api/auth/me — la renovación REAL la hace usuario_actual actualizando ultima_actividad server-side (D-07); el front solo dispara la pregunta"
  - "El aviso usa los estilos de modal existentes (react-bootstrap) — esta fase NO introduce tokens CSS nuevos (UI-SPEC)"

patterns-established:
  - "Mecánica 28/30: MS_AVISO/MS_CIERRE como constantes del contexto (minutos de mecánica, no de estilo); tick de 15 s consultando la marca — el aviso es cortesía, la muerte de la sesión es server-side"

requirements-completed: [ROLE-01, ROLE-03]

coverage:
  - id: D1
    description: "A los 28 min de inactividad aparece el modal con los copies bloqueados y «Seguir conectado» renueva con GET /api/auth/me"
    requirement: ROLE-01
    verification:
      - kind: unit
        ref: "frontend/src/components/AvisoInactividad.test.tsx#Test 5"
        status: pass
    human_judgment: false
  - id: D2
    description: "A los 30 min sin renovar la sesión termina y /login muestra la alerta informativa con el copy bloqueado; el 401 server-side produce el mismo flujo"
    requirement: ROLE-03
    verification:
      - kind: unit
        ref: "frontend/src/components/AvisoInactividad.test.tsx#Test 5"
        status: pass
    human_judgment: false

# Metrics
duration: 45min
completed: 2026-11-28
status: complete
---

# Plan 05-06: Aviso de expiración por inactividad (D-07) — Summary

**La salvaguarda de 30 minutos ahora es entendible para el funcionario: a los 28 minutos de inactividad aparece el aviso «¿Sigues ahí?» con renovación en un clic, y el cierre a los 30 aterriza en /login con una alerta informativa — sin perder el trabajo por sorpresa.**

## Performance

- **Duration:** 45 min
- **Tasks:** 1 de 1
- **Files:** 2 creados + 2 modificados

## Accomplishments
- **AvisoInactividad.tsx:** modal NO bloqueante del patrón ConfirmacionAccion (aria-labelledby, foco devuelto al cerrar, WR-03) con los copies bloqueados del UI-SPEC: título «¿Sigues ahí?», cuerpo «Tu sesión se cerrará por inactividad en 2 minutos.», botones «Seguir conectado» y «Cerrar sesión ahora». Sin tokens CSS nuevos.
- **SesionContexto:** marca de última actividad (click/keydown/mousemove/scroll del documento) + intervalo de 15 s que consulta la marca: a los 28 min abre el aviso; a los 30 ejecuta el cierre (limpia sesión, deja el flag en sessionStorage y navega a /login). «Seguir conectado» llama a GET /api/auth/me — la renovación real la hace `usuario_actual` actualizando `ultima_actividad` (D-07); el reloj autoritativo sigue siendo el server. El temporizador se limpia al cerrar sesión y al desmontar.
- **Login.tsx:** alerta informativa (`variant="info"`, role="status", data-testid="alerta-sesion-expirada") con el copy bloqueado «Tu sesión se cerró por inactividad. Vuelve a ingresar.» — se muestra UNA vez (el flag se limpia al leerlo).
- **Flujo 401:** el manejo central de cliente.ts (setManejadorSesionExpirado) también deja el flag — un vencimiento server-side produce la misma alerta informativa.

## Task Commits

Sin commits del agente — todo queda en el working tree para revisión y commit del usuario.

## Files Created/Modified
- `frontend/src/components/AvisoInactividad.tsx` — modal del aviso (copies bloqueados, 2 acciones)
- `frontend/src/components/AvisoInactividad.test.tsx` — 4 pruebas de componente + 1 de integración con fake timers (28/30 min)
- `frontend/src/contexto/SesionContexto.tsx` — temporizador de cortesía, marca de actividad, cierre por inactividad, montaje del aviso
- `frontend/src/pages/Login.tsx` — alerta informativa de sesión expirada (lee/limpia el flag)

## Decisions Made
- **Flag por sessionStorage y no por location.state:** al limpiarse la sesión, RutaProtegida también redirige a /login (con su state {from}) y sobrescribiría el state del navigate del cierre — el storage sobrevive a esa carrera y Login lo limpia al leerlo (recargar no vuelve a mostrarla).
- **El aviso NO decide por el backend:** el intervalo solo anticipa la cortesía; si el server ya mató la sesión (401), el mismo flujo de cierre se ejecuta con la misma alerta.

## Deviations from Plan

### Auto-fixed Issues

**1. [Regla 1 — tests] Testids obsoletos y carrera de redirección**
- **Found during:** test de integración
- **Issue:** (a) el test esperaba `chip-identidad`, sustituido en la UAT del 26-nov por el menú de usuario; (b) la alerta de expiración no aparecía: el Navigate declarativo de RutaProtegida sobrescribía el state del navigate del cierre (carrera al limpiar la sesión).
- **Fix:** testid `boton-menu-usuario`; flag de expiración movido a sessionStorage (leído y limpiado por Login). El stub del test también cubre las rutas de lista del tablero (el fallback de objeto rompía los .map).

**Total deviations:** 1 auto-fixed (2 ajustes). **Impact:** menor — el flag por storage es más robusto que el state (sobrevive a cualquier redirección).

## Verification Results

1. ✅ `npm --prefix frontend test -- --run` — **111 passed** (106 + 5 de AvisoInactividad)
2. ✅ `npm --prefix frontend exec tsc -- --noEmit` — sin errores
3. Verificación manual (pendiente de UAT): iniciar sesión, no interactuar 28 min — el aviso aparece; «Seguir conectado» lo disipa; a los 30 min /login muestra la alerta informativa.

## Authentication Gates

Ninguno.
