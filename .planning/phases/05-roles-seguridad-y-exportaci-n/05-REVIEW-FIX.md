---
phase: 05-roles-seguridad-y-exportaci-n
status: all_fixed
findings_in_scope: 3
fixed: 3
skipped: 0
iteration: 1
fix_scope: all
fix_mode: working-tree (sin commits — regla del proyecto)
review_path: 05-REVIEW.md
verified_after_fix:
  backend: "uv run --directory backend pytest tests -q → 213 passed (sin cambios en backend)"
  frontend: "npx vitest run → 132 passed (Test C2 ampliado); npx tsc --noEmit limpio"
---

# Code Review Fix — Fase 05 (re-revisión incremental)

Aplicación de los 3 hallazgos de la re-revisión (`05-REVIEW.md`, status: issues_found) con `fix_scope=all`, sobre el working tree (sin `git add` ni `git commit` — regla del proyecto). El reporte de la aplicación anterior (13 fixes) quedó preservado en el historial de git.

**Summary:**
- Findings in scope: 3 (WR-01, IN-01, IN-02 — todos de frontend)
- Fixed: 3
- Skipped: 0

## Corregidos (3)

### WR-01 — `procesar` no manejaba respuestas 204 (borrado mostraba error falso)

**Archivo:** `frontend/src/api/cliente.ts:129-134` (función `procesar`)

- Tras la rama de error se añadió `if (respuesta.status === 204) { return null as T; }` antes de `respuesta.json()` — el 204 real de FastAPI (≥ 0.163) viaja sin cuerpo y `json()` rechazaba con `SyntaxError` incluso tras un borrado exitoso.
- Impacto verificado en los llamadores: `quitarRecomendacion` (`Admin.tsx:330-341`) y `quitarCausa` (`Admin.tsx:373-384`) ahora caen en la rama de éxito — mensaje «eliminada.» en español y `recargarCatalogo()` refresca la lista (la fila borrada desaparece de inmediato).

**Prueba ajustada** (`frontend/src/pages/Admin.test.tsx`):

- Nuevo helper `respuesta204()`: objeto `{ ok: true, status: 204 }` SIN método `json` (igual que el `Response` del navegador).
- El mock de DELETE del catálogo ya no usa `respuestaJson(null, 204)` (que fingía un cuerpo parseable): ahora devuelve `respuesta204()` y ejercita el contrato real 204-sin-cuerpo.
- `Test C2` ampliado: tras confirmar el borrado afirma (a) «Recomendación eliminada.» en `exito-catalogo` — antes salía el mensaje técnico en inglés del `SyntaxError` — y (b) que hay un `GET /api/admin/catalogo/recomendaciones` DESPUÉS del DELETE (el catálogo se recarga).

### IN-01 — `seguirConectado` confundía «backend caído» con «sesión expirada»

**Archivo:** `frontend/src/contexto/SesionContexto.tsx:107-126`

- Se importa `ErrorApi` y el `catch` de `seguirConectado` distingue el fallo de red: `if (error instanceof ErrorApi && error.estado === 0)` → NO cierra la sesión ni escribe el flag `cp:sesion-expirada`; reabre el aviso de inactividad (`setAvisoAbierto(true)`) para reintentar «Seguir conectado» — la opción más simple y coherente con la UI existente (sin componente nuevo).
- Solo cuando el rechazo NO es de red (401 de sesión muerta, etc.) se ejecuta `cerrarPorInactividad()`, como antes.

### IN-02 — La bitácora de /exportar no se refrescaba tras descargar

**Archivo:** `frontend/src/pages/Exportar.tsx:138-139` (rama de éxito de `ejecutar`)

- Al final de la rama de éxito: `if (esAdministracion) void cargarBitacora();` — la fila que la descarga acaba de crear (D-10) aparece sin recargar la página.

## Verificación

| Suite | Resultado |
|---|---|
| backend (`uv run --directory backend pytest tests -q`) | **213 passed** (sin cambios en backend; warnings de deprecación pre-existentes) |
| frontend (`npx vitest run`) | **132 passed** (15 archivos; `Test C2` ampliado ejercita el 204 sin cuerpo) |
| frontend (`npx tsc --noEmit`) | **limpio** (exit 0) |

Verificación ejecutada sobre el working tree del checkout principal (sin worktree). Nada quedó en staging ni commits (regla del usuario).

---

_Fixed: 2026-11-29_
_Fixer: the agent (gsd-code-fixer)_
_Iteration: 1 (re-revisión; la aplicación anterior de 13 fixes quedó en el historial de git)_
