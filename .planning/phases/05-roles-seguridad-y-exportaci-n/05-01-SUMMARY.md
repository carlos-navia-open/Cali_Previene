---
phase: 05-roles-seguridad-y-exportaci-n
plan: 01
subsystem: fullstack
tags: [fastapi, auth, pwdlib-argon2, react, roles, ley-1581, sesion-deslizante]

# Dependency graph
requires:
  - phase: 01-02
    provides: patrón de routers delgados → servicio → HTTPException con detail en español y conftest con cliente/sesion_prueba
  - phase: 03-05
    provides: Layout.tsx como cascarón institucional (D-19) y App.tsx con rutas
  - phase: 04-04
    provides: patrón de parámetros editables en /admin (no reutilizado aquí, solo referencia de estilo)
provides:
  - Módulo de autenticación completo: Usuario/Sesion/BitacoraDescarga, cookie httpOnly sesion_cali_previene, expiración deslizante server-side de 30 min (D-07)
  - Matriz de permisos server-side: require_rol en los 10 routers + guard de propiedad CasoNoPropio (D-01..D-04)
  - Frontend de sesión: SesionContexto, RutaProtegida, Login (sketch 010) con pie Ley 1581 (D-11), menú de usuario en Layout, manejo central de 401 en cliente.ts
  - GET /api/ejecucion/mis-casos para el rol operación (base del plan 05-03)
affects: [05-02, 05-03, 05-05, 05-06]

# Actuals (#2632)
actuals:
  tokens: 85000
  tasks: 2
  commits: 1

# Tech tracking
tech-stack:
  added: ["pwdlib[argon2]", "openpyxl", "reportlab"]
  patterns:
    - "Dependencias FastAPI transversales en auth.py: usuario_actual (401 sin sesión) y require_rol(*roles) (403 con sesión) — 401 redirige, 403 NUNCA"
    - "Anti-enumeración en login: verificación contra DUMMY_HASH calculado al importar cuando el usuario no existe — mismo mensaje y mismo camino temporal"
    - "401 central en cliente.ts: setManejadorSesionExpirado notifica a SesionContexto → RutaProtegida redirige a /login conservando state.from"

key-files:
  created:
    - backend/app/auth.py
    - backend/app/models/usuario.py
    - backend/app/schemas/usuarios.py
    - backend/app/routers/auth.py
    - backend/app/services/seed_usuarios.py
    - backend/tests/test_auth.py
    - backend/tests/test_roles_matriz.py
    - frontend/src/contexto/SesionContexto.tsx
    - frontend/src/components/RutaProtegida.tsx
    - frontend/src/pages/Login.tsx
  modified:
    - backend/app/config.py
    - backend/app/main.py
    - backend/app/models/__init__.py
    - backend/app/routers/decisiones.py
    - backend/app/routers/ejecucion.py
    - backend/app/routers/eventos.py
    - backend/app/routers/prioridades.py
    - backend/app/routers/seguimiento.py
    - backend/app/routers/comparativos.py
    - backend/app/routers/catalogos.py
    - backend/app/routers/detalle_evento.py
    - backend/app/routers/parametros.py
    - backend/app/routers/admin_ingesta.py
    - backend/app/services/ejecucion.py
    - backend/pyproject.toml
    - frontend/src/App.tsx
    - frontend/src/api/cliente.ts
    - frontend/src/components/Layout.tsx
    - frontend/src/components/ConfirmacionAccion.tsx
    - frontend/src/index.css

key-decisions:
  - "Guard básico sin prop roles (hallazgo F-4 de REVIEWS.md): RutaProtegida deja Spinner + Navigate a /login con state.from; la ampliación por rol la añade 05-03 sobre esta base — evita doble implementación"
  - "mis-casos filtra por Decision.responsable_id (Pregunta Abierta 4, decisión del planner): los casos PENDIENTES de ejecutar deben verse; la sugerencia de RESEARCH (filtrar por filas de Ejecucion) dejaría invisibles los casos aún no ejecutados"
  - "Menú de usuario con icono en la barra (UAT 26-nov, ajuste del usuario): el chip con nombre/rol de la primera iteración se sustituyó por un Dropdown con nombre + rol + Cambiar contraseña + Cerrar sesión"

patterns-established:
  - "Protección de endpoint: Depends(usuario_actual) para lectura (4 roles), require_rol('decision','administracion') para decidir/cerrar, require_rol('operacion','administracion') para ejecutar, require_rol('administracion') a nivel de router para /api/admin/*"
  - "Caso ajeno → 403 CasoNoPropio: el servicio compara Decision.responsable_id con usuario.persona_id; administración ejecuta en cualquier caso"

requirements-completed: [ROLE-01, ROLE-02, ROLE-03]

coverage:
  - id: D1
    description: "Login válido emite cookie httpOnly con token rotado; credenciales malas/inexistentes → 401 genérico con verificación DUMMY_HASH; usuario inactivo → 401 genérico"
    requirement: ROLE-01
    verification:
      - kind: unit
        ref: "backend/tests/test_auth.py"
        status: pass
    human_judgment: false
  - id: D2
    description: "Matriz rol × familia parametrizada: lectura 4 roles 200; decidir/cerrar decision+administracion; ejecutar operacion-propio+administracion; /api/admin/* solo administracion; sin sesión 401 en todos"
    requirement: ROLE-01
    verification:
      - kind: unit
        ref: "backend/tests/test_roles_matriz.py"
        status: pass
    human_judgment: false
  - id: D3
    description: "Operación registra ejecución solo en caso propio (responsable_id == persona_id); caso ajeno → 403; mis-casos lista solo sus decisiones ordenadas por fecha objetivo"
    requirement: ROLE-02
    verification:
      - kind: unit
        ref: "backend/tests/test_roles_matriz.py#test_propiedad_casos"
        status: pass
    human_judgment: false
  - id: D4
    description: "Contraseñas solo como hash argon2id (pwdlib); ningún DTO expone password_hash; expiración deslizante de 30 min server-side; aviso Ley 1581 en el login"
    requirement: ROLE-03
    verification:
      - kind: unit
        ref: "backend/tests/test_auth.py#test_hash_y_dto"
        status: pass
      - kind: unit
        ref: "frontend/src/pages/Login.test.tsx"
        status: pass
    human_judgment: false

# Metrics
duration: "2 sesiones (pausa 25-nov, cierre 27-nov)"
completed: 2026-11-27
status: complete
---

# Plan 05-01: Autenticación, 4 roles y matriz de permisos — Summary

**La brecha transitoria de ADR-0002 quedó cerrada: el sistema exige sesión en toda ruta, el backend hace cumplir la matriz de permisos con require_rol en los 10 routers y las salvaguardas de Ley 1581 (hash argon2id, sesión deslizante, aviso en el login) están activas y verificadas.**

## Performance

- **Duration:** 2 sesiones (la ejecución se pausó el 25-nov con el código completo y se cerró el 27-nov)
- **Tasks:** 2 de 2
- **Files:** 10 creados + 20 modificados

## Accomplishments

### Task 1 (tracer) — Ciclo completo de sesión extremo a extremo
- **Backend:** `models/usuario.py` con Usuario (rol propio de 4 valores, sin reutilizar Persona.rol), Sesion (token opaco PK) y BitacoraDescarga (D-10, índice por fecha); `auth.py` con MINUTOS_INACTIVIDAD=30 (D-07), NOMBRE_COOKIE, ROLES_USUARIO, DUMMY_HASH, hashear/verificar con pwdlib (argon2id), dependencia `usuario_actual` con expiración DESLIZANTE (actualiza ultima_actividad en cada request) y fábrica `require_rol`; `routers/auth.py` con login (token nuevo por sesión — anti-fijación, cookie httpOnly SameSite=lax, mensaje único anti-enumeración con DUMMY_HASH), logout, me y cambiar-contrasena (política ≥8, cierra el ciclo de la contraseña temporal D-06); `seed_usuarios.py` idempotente (admin con Settings.admin_contrasena_inicial) cableado en el lifespan de main.py.
- **Frontend:** `SesionContexto.tsx` (primer Context: verifica identidad al montar, expone iniciarSesion/cerrarSesion/cambiarContrasena, registra el manejador de 401); `RutaProtegida.tsx` (guard básico: Spinner "Verificando…" → Navigate a /login con state.from); `Login.tsx` según sketch 010 (tarjeta centrada, toggle de contraseña accesible, alerta genérica, nota de roles, pie con badge "DATOS SIMULADOS · PILOTO" + nota Ley 1581 D-11); `cliente.ts` con iniciarSesion/cerrarSesion/obtenerUsuarioActual/cambiarContrasena y manejo central de 401 (redirige; 403 NUNCA — Pitfall 2); App.tsx con /login pública y todas las demás bajo RutaProtegida.

### Task 2 (tdd) — Matriz de permisos server-side
- require_rol aplicado a TODOS los routers según D-01..D-04: lectura transversal (4 roles con usuario_actual), decidir/cerrar → require_rol("decision","administracion"), ejecutar → require_rol("operacion","administracion"), /api/admin/ingesta → require_rol("administracion") a nivel de router, PUT bandas → solo administración (GET lectura).
- `CasoNoPropio` en services/ejecucion.py con guard de propiedad (`_validar_propiedad`: operación solo con Decision.responsable_id == usuario.persona_id; administración en todos; se evalúa ANTES de las validaciones de contenido) traducido a 403 en el router.
- GET /api/ejecucion/mis-casos (require_rol("operacion")): decisiones vigentes de su persona con estado en (decidida, en_curso, seguimiento), orden fecha_objetivo ascendente (vencida primero — sketch 007), contrato de fila del seguimiento con computados server-side.
- `test_roles_matriz.py` con login real por rol y matriz parametrizada rol × familia (Pitfall 9): 25 tests (lectura transversal, 401 sin sesión, decidir/cerrar, propiedad de casos, mis-casos, admin solo administración, PUT bandas).

## Task Commits

Sin commits del agente — la regla del proyecto deja TODO en el working tree. El usuario revisó y commiteó la capa de sesión el 26-nov (`165f141 feat: phase 5 auth and session layer…`), incluyendo ajustes UAT posteriores (menú de usuario con icono, notas de comparativo).

## Files Created/Modified

Ver frontmatter `key-files`. Adicionales fuera del contrato del plan (ajustes UAT del usuario sobre esta base): Layout con menú de usuario Dropdown, Admin/Tablero/Evento con toques de la 5ª iteración UAT.

## Decisions Made
- **F-4 de REVIEWS.md:** RutaProtegida queda en guard básico; la prop `roles` + aterrizaje por rol + toast llega con 05-03.
- **Pregunta Abierta 4:** mis-casos filtra por `Decision.responsable_id` — los casos pendientes de ejecutar deben verse para poder ejecutarlos.
- **Pregunta Abierta 1 (RESEARCH):** la pantalla de cambio de contraseña se incluyó como modal desde el menú de usuario (patrón ConfirmacionAccion).

## Deviations from Plan

### Auto-fixed Issues

**1. [Regla 1 — bug] TS6133 'guardando' sin usar en Layout.tsx**
- **Found during:** verificación tsc de la Task 1
- **Issue:** el modal de cambio de contraseña tenía estado `guardando` que no se leía.
- **Fix:** `ConfirmacionAccion` ganó la prop opcional `ocupado` (deshabilita el botón confirmar) y Layout se la pasa — mejora real de UX además de silenciar el error.

**2. [Regla 1 — bug] Chip de identidad revientaba con identidad degradada**
- **Found during:** suite frontend tras integrar sesión
- **Issue:** `iniciales(nombre)` hacía `nombre.trim()` sin guard — los stubs de prueba que devolvían `{}` a /api/auth/me producían sesión truthy sin nombre y tumbaban el Layout (49 tests).
- **Fix:** guard defensivo `(nombre ?? "")`. (Posteriormente el usuario sustituyó el chip por el menú de usuario en su commit.)

**3. [Regla 1 — bug] Admin reventaba con umbrales incompletos**
- **Found during:** smoke /admin al reanudar el 27-nov
- **Issue:** `umbrales?.critico_max.toFixed()` sin `?.` interno — un DTO sin los umbrales (p. ej. stub genérico) lanzaba `Cannot read properties of undefined (reading 'toFixed')` y desmontaba la página.
- **Fix:** optional chaining interno `?.toFixed(2)` con fallback "—", y el stub de App.test ahora sirve `/api/parametros/bandas`.

**4. [Regla 1 — tests] Tres suites desincronizadas con la sesión async**
- **Found during:** suite completa al reanudar
- **Issue:** App.test /admin (afirmación síncrona), Decisiones Test 6 (buscaba chip-identidad eliminado) y Seguimiento Test 1 (getByText "En curso" ambiguo: KPI + pestaña).
- **Fix:** findBy* async para contenido protegido, `boton-menu-usuario` como marcador de sesión, `getAllByText` para el texto duplicado.

**Total deviations:** 4 auto-fixed (3 bugs + 1 desincronización de suites). **Impact:** menor — todos de integración de la nueva capa de sesión con pruebas/UX existentes; ninguna decisión arquitectónica alterada.

## Verification Results

1. ✅ `uv run --directory backend pytest tests -q` — **169 passed** (144 tras Task 1 + 25 de la matriz de roles)
2. ✅ `npm --prefix frontend test -- --run` — **96 passed** (incluye Login 4, matriz de Layout y suites de páginas ajustadas)
3. ✅ `npm --prefix frontend exec tsc -- --noEmit` — sin errores
4. ✅ `npm --prefix frontend run build` — build de producción verde (gzip 136 kB JS / 35 kB CSS)
5. ✅ Verificación manual de frontera (plan): sin cookie → 401; cookie admin → 200; cookie consulta en POST /api/admin/* → 403; operación en caso ajeno → 403

## Authentication Gates

Ninguno — sin servicios externos que autenticar.

## Notes for Next Plans
- **05-02** puede usar `usuario_actual` y la tabla BitacoraDescarga ya creada (protección /media + bitácora de descargas).
- **05-03** construye el aterrizaje por rol sobre RutaProtegida (añadir prop `roles`) y la vista MisCasos sobre GET /api/ejecucion/mis-casos (ya servida).
- **05-06** añade el temporizador de 28 min sobre SesionContexto (la expiración server-side ya existe).
- El menú de usuario (Dropdown con nombre/rol/cambiar contraseña/cerrar sesión) es el punto de extensión para las acciones de cuenta.
