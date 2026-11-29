---
phase: 05-roles-seguridad-y-exportaci-n
plan: 02
subsystem: fullstack
tags: [fastapi, media, bitacora, ley-1581, react, crud-usuarios, sketch-012]

# Dependency graph
requires:
  - phase: 05-01
    provides: usuario_actual/require_rol (auth.py), modelos Usuario/Sesion/BitacoraDescarga, cliente.ts con manejo central de 401
provides:
  - GET /media/{ruta} autenticado con guard CR-01 y bitácora de evidencias (D-10) — el mount estático anónimo fue retirado
  - GET /api/admin/bitacora paginada y descendente, solo administración
  - CRUD de usuarios completo por API (listar/crear/editar/restablecer/desactivar/reactivar) con revocación de sesiones
  - Sección "Usuarios y roles" en /admin con ModalUsuario (tarjetas-radio 2×2, sketch 012)
affects: [05-03, 05-05]

# Actuals (#2632)
actuals:
  tokens: 90000
  tasks: 3
  commits: 0

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Router de media con resolución DUAL: evidencias/ resuelve contra get_settings().evidencias_dir (redirigible en pruebas), el resto del árbol contra RAIZ_ESTATICA — mismo contrato de URL /media/..."
    - "CRUD con require_rol a NIVEL DE ROUTER (dependencies=[...]) — 403 para toda la familia, no endpoint por endpoint"
    - "Revocación inmediata: restablecer/desactivar borran las filas Sesion del usuario (Pitfall 6)"

key-files:
  created:
    - backend/app/routers/media.py
    - backend/app/routers/admin_bitacora.py
    - backend/app/routers/admin_usuarios.py
    - backend/tests/test_bitacora.py
    - backend/tests/test_usuarios.py
    - frontend/src/components/ModalUsuario.tsx
    - frontend/src/components/ModalUsuario.test.tsx
  modified:
    - backend/app/main.py
    - backend/app/schemas/usuarios.py
    - frontend/src/pages/Admin.tsx
    - frontend/src/pages/Admin.test.tsx
    - frontend/src/App.test.tsx
    - frontend/src/api/cliente.ts
    - frontend/src/index.css

key-decisions:
  - "Resolución DUAL en media.py: las evidencias resuelven contra get_settings().evidencias_dir (el fixture evidencias_tmp las redirige a tmp_path en pruebas) y el resto del árbol contra backend/static — un solo contrato de URL /media/..."
  - "El admin no puede desactivar su propia cuenta (409) — evita perder el único administrador y bloquear el sistema (T-5-14)"
  - "La contraseña temporal NO va en el modal de edición: endpoint dedicado /restablecer con nota de entrega personal (D-06, sketch 012)"

patterns-established:
  - "Bitácora: SOLO descargas de evidencias/ se registran; la visualización de clips NUNCA (mínimo dato necesario, Ley 1581)"
  - "Desactivar ≠ borrar: activo=False conserva la fila y el historial; inactivo tachado/gris con acción Reactivar (sketch 012)"

requirements-completed: [ROLE-01, ROLE-02, ROLE-03]

coverage:
  - id: D1
    description: "Descargar evidencia sin sesión → 401; con sesión → 200 y la descarga queda en la bitácora; ver clip NO registra"
    requirement: ROLE-03
    verification:
      - kind: unit
        ref: "backend/tests/test_bitacora.py"
        status: pass
    human_judgment: false
  - id: D2
    description: "Path traversal (../ y %2e%2e) → 404 — guard CR-01 is_relative_to"
    requirement: ROLE-03
    verification:
      - kind: unit
        ref: "backend/tests/test_bitacora.py#test_media_path_traversal_404"
        status: pass
    human_judgment: false
  - id: D3
    description: "El administrador crea/edita/restablece/desactiva/reactiva usuarios por API y UI; otros roles → 403; sin borrado físico; sin password_hash en respuestas"
    requirement: ROLE-01
    verification:
      - kind: unit
        ref: "backend/tests/test_usuarios.py"
        status: pass
      - kind: unit
        ref: "frontend/src/pages/Admin.test.tsx#Usuarios y roles"
        status: pass
    human_judgment: false
  - id: D4
    description: "El modal asigna EXACTAMENTE UN rol con radios reales agrupados (tarjetas-radio 2×2 descriptivas) — imposible enviar sin rol"
    requirement: ROLE-01
    verification:
      - kind: unit
        ref: "frontend/src/components/ModalUsuario.test.tsx"
        status: pass
    human_judgment: false

# Metrics
duration: "1 sesión (27-nov RED, 28-nov GREEN)"
completed: 2026-11-28
status: complete
---

# Plan 05-02: /media protegido, bitácora y gestión de usuarios — Summary

**El árbol /media ya no se sirve anónimo (401 sin sesión, path traversal → 404), toda descarga de evidencia queda en la bitácora consultable por administración, y el rol administración gestiona usuarios end-to-end desde la interfaz con el sketch 012 — sin borrado físico y con revocación inmediata de sesiones.**

## Performance

- **Duration:** 2 sesiones (RED el 27-nov, GREEN el 28-nov)
- **Tasks:** 3 de 3
- **Files:** 7 creados + 7 modificados

## Accomplishments

### Task 1 (tdd) — /media autenticado y bitácora (ROLE-03, D-10)
- `routers/media.py`: GET /media/{ruta:path} con `usuario_actual` ANTES de resolver (sin sesión → 401); guard CR-01 (resolve + is_relative_to contra la raíz estática — path traversal → 404); FileResponse. Resolución DUAL: evidencias/ contra `get_settings().evidencias_dir` (redirigible en pruebas con EVIDENCIAS_DIR), el resto contra backend/static. Descarga de evidencia INSERTA BitacoraDescarga (usuario, acción "evidencia", ruta) ANTES de responder; clips/ NUNCA se registra (D-10).
- `routers/admin_bitacora.py`: GET /api/admin/bitacora con `require_rol("administracion")` a nivel de router, paginado total/offset/limit, orden descendente por fecha_hora, nombre del usuario resuelto server-side (C-2).
- `main.py`: el mount `/media` StaticFiles anónimo fue ELIMINADO; los routers media y admin_bitacora incluidos. El contrato de URL no cambia (el navegador envía la cookie same-origin sola).

### Task 2 (tdd) — CRUD de usuarios (D-04/D-05/D-06/D-08)
- `routers/admin_usuarios.py` con `dependencies=[require_rol("administracion")]` a NIVEL DE ROUTER: GET listado (nombre de la Persona resuelto, SIN password_hash), POST alta (201 — get-or-create de Persona; usuario duplicado → 409; persona ya vinculada → 409; contraseña ≥8 y rol Literal de 4 valores validados en el schema), PUT edición (nombre/usuario/rol), POST restablecer (re-hashea la temporal y BORRA las sesiones — Pitfall 6), POST desactivar/reactivar (sin borrado físico; desactivar mata sesiones; el admin NO puede desactivarse a sí mismo → 409, T-5-14).
- `schemas/usuarios.py`: UsuarioListaDTO, UsuarioNuevoDTO, UsuarioEditaDTO, RestablecerContrasenaDTO — ninguno expone password_hash (T-5-13).
- `test_usuarios.py`: 12 pruebas de matriz (403 por rol), política de contraseñas (422), duplicados (409), revocación de sesiones, login bloqueado de desactivados y auto-desactivación prohibida.

### Task 3 — Sección "Usuarios y roles" en /admin (sketch 012)
- `Admin.tsx`: nueva Card con tabla densa (avatar iniciales + nombre + cuenta en Plex Mono, tag de rol por privilegio con pares existentes del tema, Activo/Inactivo, último ingreso es-CO, acciones por fila). Inactivo tachado/gris con Reactivar (D-05). Botón "Nuevo usuario" abre ModalUsuario en alta.
- `ModalUsuario.tsx`: modal controlado con foco devuelto (WR-03); contraseña SOLO en alta; rol como TARJETAS-RADIO 2×2 con radios REALES agrupados (name="rol", flechas del teclado, required — imposible enviar sin rol, D-08) y descripción de qué puede hacer cada rol.
- Modal pequeño de contraseña temporal con la nota "Entréguela personalmente…" (D-06). Confirmación de desactivación con el copy bloqueado del sketch 012.
- `cliente.ts`: listarUsuarios/crearUsuario/editarUsuario/restablecerContrasena/desactivarUsuario/reactivarUsuario/listarBitacora + tipos UsuarioLista/BitacoraFila.
- `index.css`: estilos cp-rol-tag (4 pares por privilegio), cp-usuario-inactivo, cp-roles-radio/cp-rol-op con :has(input:checked) y foco visible.

## Task Commits

Sin commits del agente — la regla del proyecto deja TODO en el working tree para revisión y commit del usuario.

## Deviations from Plan

### Auto-fixed Issues

**1. [Regla 1 — tests] El TestClient/httpx normaliza `../` en la URL**
- **Found during:** test de path traversal
- **Issue:** `cliente.get("/media/../app/auth.py")` llega al servidor como `/app/auth.py` (httpx normaliza) — el 200 era del catch-all del SPA, no del router de media.
- **Fix:** la variante de ataque real es la ENCODED (`/media/%2e%2e/...`) — uvicorn hace unquote y el router SÍ ve `../`; el guard la rechaza con 404. El test también afirma que la variante plain jamás sirve el contenido del .py.

**2. [Regla 1 — bug] Las evidencias no resolvían bajo la raíz estática en pruebas**
- **Found during:** test de descarga de evidencia
- **Issue:** media.py resolvía TODO contra backend/static, pero el fixture evidencias_tmp redirige la carpeta de evidencias a tmp_path (fuera de la raíz) → 404.
- **Fix:** resolución DUAL — evidencias/ contra get_settings().evidencias_dir (misma fuente que services/ejecucion.py), el resto contra la raíz estática.

**3. [Regla 1 — tests] Tres aserciones desincronizadas**
- **Found during:** suite completa
- **Issue:** contraseña "corta123" tenía 8 caracteres (pasaba la política); formato es-CO real "27 de nov de 2026"; texto "Nuevo usuario" duplicado (botón + heading).
- **Fix:** contraseña de 7, formato real, y el modal se identifica por sus campos (el dump del DOM de testing-library se trunca antes del diálogo).

**4. [Regla 1 — tests] App.test /admin sin stub de usuarios**
- **Found during:** suite completa
- **Issue:** el fallback del stub devolvía el DTO de ingesta (objeto) a GET /api/admin/usuarios → `usuarios.map is not a function`.
- **Fix:** stub del listado de usuarios en simularFetch.

**Total deviations:** 4 auto-fixed (bugs de integración y aserciones). **Impact:** menor — ninguno cambió decisiones del plan.

## Verification Results

1. ✅ `uv run --directory backend pytest tests -q` — **190 passed** (169 + 9 bitácora + 12 usuarios)
2. ✅ `npm --prefix frontend test -- --run` — **106 passed** (96 + 6 ModalUsuario + 4 sección Usuarios)
3. ✅ `npm --prefix frontend exec tsc -- --noEmit` — sin errores
4. ✅ `npm --prefix frontend run build` — build de producción verde

## Authentication Gates

Ninguno.

## Notes for Next Plans
- **05-03** añade la prop `roles` a RutaProtegida y la vista MisCasos (GET /api/ejecucion/mis-casos ya existe).
- **05-05** replica el patrón tabla+modal de la sección Usuarios para el CRUD del catálogo (ModalCatalogo).
- La bitácora (listarBitacora) queda lista para que 05-04 registre las exportaciones de documentos (acción "exportacion").
