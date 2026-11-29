---
phase: 05-roles-seguridad-y-exportaci-n
depth: standard
files_reviewed: 16
files_reviewed_list:
  - backend/app/auth.py
  - backend/app/config.py
  - backend/app/main.py
  - backend/app/routers/admin_catalogos.py
  - backend/app/routers/admin_usuarios.py
  - backend/app/routers/auth.py
  - backend/app/routers/exportaciones.py
  - backend/app/services/exportacion_xlsx.py
  - backend/tests/test_usuarios.py
  - frontend/src/App.tsx
  - frontend/src/api/cliente.ts
  - frontend/src/components/AvisoInactividad.tsx
  - frontend/src/components/Layout.tsx
  - frontend/src/contexto/SesionContexto.tsx
  - frontend/src/pages/Exportar.test.tsx
  - frontend/src/pages/Exportar.tsx
status: issues_found
findings:
  critical: 0
  warning: 1
  info: 2
  total: 3
  necessity: 0
reviewed_at: 2026-11-29
reviewer: gsd-code-reviewer (revisión incremental post-fix)
scope_source: "lista explícita del workflow (16 archivos); cambios desde diff_base = ea9c486 vía git diff ea9c486 -- backend frontend"
verification_baseline: "backend 213 passed · frontend 132 passed · tsc --noEmit limpio (provisto por el workflow; NO re-ejecutado — revisión por lectura)"
---

# Code Review — Fase 05 (re-revisión incremental post-fix)

**Revisado:** 2026-11-29 · **Profundidad:** standard · **Archivos:** 16 · **Estado:** issues_found

## Summary

Re-revisión incremental de los 16 archivos en alcance, centrada en los cambios del
working tree desde `ea9c486` (los fixes documentados en `05-REVIEW-FIX.md`). Se leyó
el contenido ACTUAL de cada archivo y el diff completo; como contexto de validación
se leyeron además (solo lectura) `RutaProtegida.tsx`, `Admin.tsx`,
`schemas/usuarios.py`, `services/exportacion_pdf.py`, `routers/eventos.py` y
`pyproject.toml`.

**Veredicto: los 13 fixes son correctos y completos; ninguno introdujo regresiones.**
Los 3 hallazgos omitidos deliberadamente (IN-2 rate limiting, IN-9 `conteos.cerrados`,
IN-11 cambio forzado de contraseña) siguen intactos — no empeoraron.

La re-revisión adversarial encontró **1 Warning nuevo** — pre-existente, FUERA del
diff de este pase: el manejo de respuestas 204 en `procesar` rompe el flujo de
borrado del catálogo en la UI (el borrado SÍ ocurre, pero la interfaz reporta un
error en inglés y no refresca la lista). Más 2 Info menores. Sin hallazgos críticos
ni de la categoría necessity (referencia `necessity-review.md` leída; ningún
hallazgo encaja en esa taxonomía).

### Validación de los fixes (05-REVIEW-FIX.md)

| Fix | Verificación (líneas leídas) | Resultado |
|---|---|---|
| WR-1 ruta duplicada | `App.tsx:86-97` — UNA sola declaración con `roles=["operacion","administracion"]`; `RutaProtegida.tsx:62-79` redirige al aterrizaje del rol + toast | ✅ correcto |
| WR-2 auto-quite de rol | `admin_usuarios.py:132,145-149` — guard 409 ANTES del chequeo de duplicados; test nuevo `test_usuarios.py:247-267` afirma el 409 y el rol intacto en BD | ✅ correcto |
| WR-3 aviso de truncado | `Exportar.tsx:35-40,55,186-193` + Test 8 (`Exportar.test.tsx:272-282`); contrato front-back verificado: `/api/eventos` acepta `limit≤1000` (`routers/eventos.py:51`) y sirve `total` (`eventos.py:37-39,81-88`) — sin 422 en el uso real | ✅ correcto |
| WR-4 throttling de escritura | `auth.py:105-110` — ventana efectiva 30–31 min; el front cierra a los 30 min exactos (`SesionContexto.tsx:29-30`) → el front es más estricto que el server, sin 401 sorpresivos | ✅ correcto |
| IN-1 cookie secure | `config.py:50-54` + `routers/auth.py:86-89` — activable con `COOKIES_SEGURAS`; `get_settings()` cacheada | ✅ correcto |
| IN-3 purga de sesiones | `main.py:60-68` — misma condición de vencimiento que `usuario_actual` (`auth.py:89`); idempotente, solo al arrancar | ✅ correcto |
| IN-4 imports xlsx | `exportacion_xlsx.py:20-21` — `timedelta`/`BytesIO` al tope; `io_bytes()` eliminado; usos directos en líneas 90, 127 y 214 | ✅ correcto |
| IN-5 dict de ficha | `exportaciones.py:107-127` — dict base + `update` solo con `vigente`; sin cambio semántico: los valores `None` los cubre `_tabla_clave_valor` (`exportacion_pdf.py:59-63`); los 4 endpoints anotan `usuario: Usuario` (58, 160, 190, 239) | ✅ correcto |
| IN-6 require_rol redundante | `admin_catalogos.py:35-39` — guard solo a nivel de router; sin `Depends` por endpoint | ✅ correcto |
| IN-7 get-or-create Persona | documentado en el docstring de `crear_usuario` (`admin_usuarios.py:73-78`) — la opción "documentarlo" del hallazgo | ✅ conforme |
| IN-8 descargarDocumento | `cliente.ts:950-953` — pasa por `pedir()` (manejo central de 401 + fallo de red en español) | ✅ correcto |
| IN-10 copy de minutos | `AvisoInactividad.tsx:19,28,58-59` + `SesionContexto.tsx:176` — `MINUTOS_CIERRE − MINUTOS_AVISO = 2`, coherente con `MINUTOS_INACTIVIDAD = 30` del backend (`auth.py:32`) | ✅ correcto |
| IN-12 fecha local | `Exportar.tsx:63` — `toLocaleDateString("en-CA")` (YYYY-MM-DD local, no UTC) | ✅ correcto |
| (extra) Layout imports | `Layout.tsx:1-5` — formateo a 3 líneas | ✅ correcto |

Notas de la validación adversarial de los fixes:

- **WR-2:** FastAPI cachea dependencias por request, así que el doble
  `usuario_actual` (router-level `require_rol` + `Depends(usuario_actual)` del
  endpoint) ejecuta la resolución UNA sola vez — no hay segunda escritura ni
  carrera con el throttle de WR-4.
- **WR-4:** la expiración sigue evaluándose con la marca posiblemente desactualizada
  (`auth.py:89`), lo que deja la ventana real entre 30 y 31 min; el cierre local del
  front a los 30 min hace que el usuario nunca vea un 401 de inactividad sin aviso
  previo.
- **WR-3:** el aviso usa `eventos.length` real (honesto aunque el backend capara el
  límite) y no aparece con catálogo vacío (`0 > 0` es falso).

---

## Warnings

### WR-01: `procesar` no maneja respuestas 204 — borrar causa/recomendación muestra un error falso y deja la lista desactualizada

**Archivo:** `frontend/src/api/cliente.ts:104-128` (función `procesar`), con
`cliente.ts:455-459` y `cliente.ts:500-504` (los dos DELETE), `Admin.tsx:330-341` y
`Admin.tsx:373-384` (llamadores), `backend/app/routers/admin_catalogos.py:108-121` y
`199-209` (endpoints que responden 204).

**Categoría:** bug funcional (pre-existente — NO introducido por los fixes de este
pase; sobrevivió a la revisión previa de 69 archivos).

**Issue (cadena verificada por lectura):**

1. Los endpoints de borrado declaran `status_code=204` y devuelven `None`
   (`admin_catalogos.py:108` y `:199`) — con FastAPI ≥ 0.163.1 (`pyproject.toml:7`)
   la respuesta 204 viaja SIN cuerpo.
2. En el front, ambos DELETE pasan por `procesar<null>`
   (`cliente.ts:456-458` y `:501-503`).
3. `procesar` solo protege la rama de error: cuando `respuesta.ok` es verdadero hace
   `return (await respuesta.json()) as T;` (`cliente.ts:128`) SIN manejar el caso
   204. En el navegador, `Response.json()` sobre un cuerpo vacío rechaza con
   `SyntaxError` («Unexpected end of JSON input») — SIEMPRE, incluso cuando el
   borrado fue exitoso.
4. El llamador en `Admin.tsx` interpreta ese rechazo como fallo: `quitarRecomendacion`
   (`Admin.tsx:334-341`) y `quitarCausa` (`Admin.tsx:377-384`) caen en el `catch`,
   muestran `(error as Error).message` — un mensaje técnico EN INGLÉS del navegador,
   violando la regla de literales en español del proyecto — y **se saltan
   `recargarCatalogo()`**, así que la fila borrada sigue visible hasta que otro
   re-render recargue el catálogo.

**Por qué no lo atrapó ninguna prueba:** los mocks de `fetch` de vitest siempre
proveen `json: async () => ...` (p. ej. `Exportar.test.tsx:113-118`), así que el
contrato 204-sin-cuerpo nunca se ejercita; los tests de backend usan TestClient/httpx
y no parsean el 204.

**Fix sugerido (opción mínima, un lugar):**

```ts
async function procesar<T>(respuesta: Response): Promise<T> {
  if (!respuesta.ok) {
    // ... manejo actual del error ...
  }
  // 204 No Content: sin cuerpo que parsear (DELETE de catálogo, etc.).
  if (respuesta.status === 204) {
    return null as T;
  }
  return (await respuesta.json()) as T;
}
```

Alternativa equivalente: que los DELETE devuelvan 200 con un cuerpo JSON
(`{"eliminado": true}`) — pero tocar `procesar` cubre cualquier 204 futuro.

---

## Info

### IN-01: `seguirConectado` confunde «backend caído» con «sesión expirada»

**Archivo:** `frontend/src/contexto/SesionContexto.tsx:106-115`

**Issue:** el `catch` de `seguirConectado` trata CUALQUIER rechazo de
`obtenerUsuarioActual()` como sesión muerta y llama a `cerrarPorInactividad()` — que
escribe el flag `cp:sesion-expirada` en `sessionStorage` y navega a `/login`. Pero un
fallo de red produce `ErrorApi` con `estado === 0` (`cliente.ts:137-141`): en ese caso
la sesión del server puede seguir viva y el mensaje de «finalizó por inactividad» que
muestra Login es engañoso (el problema es de conectividad). Área tocada por los fixes
IN-10/WR-4, aunque el patrón es previo.

**Fix:** distinguir el caso — `if (error instanceof ErrorApi && error.estado === 0)`
mostrar un aviso de conectividad y reabrir el aviso de inactividad en lugar de cerrar
la sesión.

### IN-02: La bitácora de descargas de /exportar no se refresca tras descargar

**Archivo:** `frontend/src/pages/Exportar.tsx:103-114` (`cargarBitacora` solo en el
montaje, dependencias `[esAdministracion]`) frente a `ejecutar` (`Exportar.tsx:117`).

**Issue:** para administración, la tabla de bitácora se carga una sola vez al montar;
`ejecutar` no vuelve a llamar `cargarBitacora()` tras una descarga exitosa, de modo
que la fila que la descarga ACABA de generar (D-10) no aparece hasta recargar la
página. Pre-existente y menor — la sección se presenta como «Registro de descargas».

**Fix:** al final de la rama de éxito de `ejecutar`, `if (esAdministracion) void cargarBitacora();`.

---

## Lo que quedó bien (para el registro)

- **Frontera de seguridad intacta tras los fixes:** los guards a nivel de router
  (`admin_usuarios.py:33-38`, `admin_catalogos.py:35-39`) y por endpoint
  (`exportaciones.py:58,160,190,239`) siguen cableados; `test_roles_matriz.py` y
  `test_catalogos_crud.py` siguen siendo la red (213 passed según el baseline).
- **Revocación coherente:** restablecer/desactivar siguen borrando sesiones
  (`admin_usuarios.py:56-62`) y `usuario_actual` revoca cuentas desactivadas
  (`auth.py:99-104`) — la purga del lifespan (`main.py:60-68`) usa exactamente la
  misma ventana de 30 min, sin riesgo de podar sesiones vivas.
- **Anti-enumeración y rotación de token** sin cambios y correctos
  (`routers/auth.py:59-64`, token nuevo por login en `:71-79`).
- **Test nuevo de WR-2** bien construido: afirma el 409 Y que el rol en BD no cambió
  (`test_usuarios.py:247-267`) — no solo el código de estado.
- **Test 8 de WR-3** ejercita el contrato completo del aviso (total 5000 vs 2 filas)
  con el mismo mock de App completa.

---

_Reviewed: 2026-11-29_
_Reviewer: the agent (gsd-code-reviewer) — re-revisión incremental_
_Depth: standard_
_Previous review preserved in git history: `ea9c486`_
