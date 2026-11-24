---
phase: 04-ejecuci-n-seguimiento-y-comparativo-antes-despu-s
fixed_at: 2026-11-23T23:45:00-05:00
review_path: .planning/phases/04-ejecuci-n-seguimiento-y-comparativo-antes-despu-s/04-REVIEW.md
iteration: 1
findings_in_scope: 15
fixed: 7
skipped: 8
status: partial
---

# Phase 04: Code Review Fix Report

**Fixed at:** 2026-11-23T23:45:00-05:00
**Source review:** `.planning/phases/04-ejecuci-n-seguimiento-y-comparativo-antes-despu-s/04-REVIEW.md`
**Iteration:** 1

**Summary:**

- Findings in scope: 15 (6 warnings + 9 info; fix_scope=all)
- Fixed: 7
- Skipped: 8 (deudas conscientes a escala piloto / correctos tal cual)

**Verificación:** suite completa ejecutada en el checkout principal (sin worktree —
los commits los hace la usuaria; el flujo worktree/commit del fixer quedó anulado
por prohibición explícita de esta ejecución).

- Backend: `uv run --directory backend pytest tests -q` → **121 passed** (baseline 121)
- Frontend: `npm --prefix frontend test -- --run` → **88 passed** (baseline 88)
- Frontend build: `npm --prefix frontend run build` → **OK** (tsc + vite, se tocaron tipos en `cliente.ts`)

**Ajuste de aserciones de test (no debilitamiento):** dos aserciones codificaban el
comportamiento que estos fixes corrigen y se actualizaron preservando su intención:

- `Comparativos.test.tsx` Test 1 (notas al pie): afirmaba el ISO crudo
  (`2026-07-18 – 2026-08-15`) — exactamente la inconsistencia que corrige IN-08.
  Ahora afirma el formato es-CO de `formatoFechaHora`.
- `Admin.test.tsx` Test U3 (últimas 2 aserciones): afirmaban el valor acumulado
  del bug (`Number("") === 0` → clear+type producía `"05"`/`"03"`, y por eso
  `not.toBe("3")` pasaba). Con el fix el campo muestra EXACTAMENTE lo tecleado;
  la intención del test (los valores escritos permanecen tras el 422) se afirma
  ahora como `toBe("5")`/`toBe("3")`.

## Fixed Issues

### WR-01: Orphan evidence files on failed/partial upload

**Files modified:** `backend/app/services/ejecucion.py`
**Status:** fixed
**Applied fix:** `guardar_evidencia` se separó en `_validar_evidencia` (lee y valida
TAMAÑO + content-type + magic bytes en memoria, SIN tocar disco) y
`_escribir_evidencia` (escribe un archivo YA validado con nombre uuid4). En
`registrar_ejecucion` el lote completo (fotos + documento) se valida en memoria
ANTES de crear la ejecución; la escritura a disco ocurre solo cuando todo el lote
quedó validado, inmediatamente antes del `commit()`. Si la foto 3 de 5 falla, las
1–2 ya no quedan huérfanas en `static/evidencias/`. Se conserva la ruta devuelta
`evidencias/{nombre}` y el orden de prioridades de los errores (422/409/404).

### WR-02: WebP magic check accepts any RIFF container

**Files modified:** `backend/app/services/ejecucion.py`
**Status:** fixed
**Applied fix:** la regla `(b"RIFF", ".webp")` salió de `MAGIC_BYTES`; la nueva
función módulo `_extension_por_magic` verifica la firma real WebP con
`len(contenido) >= 12 and contenido[8:12] == b"WEBP"`. Un WAV/AVI RIFF ya no se
guarda como `{uuid}.webp`. Extensión deducida se mantiene `.webp`.

### WR-03: Admin threshold inputs allow NaN via empty field

**Files modified:** `frontend/src/pages/Admin.tsx`
**Status:** fixed: requires human verification
**Applied fix:** los dos inputs trabajan sobre un BORRADOR de texto
(`BorradorUmbrales`) tal como se escribe — un campo vacío o con valor no numérico
(coma decimal es-CO) ya no se convierte en `0`/`NaN` en el estado. `guardarUmbrales`
parsea el borrador y, si algún valor no es finito, muestra un mensaje propio del
cliente (`error-umbrales`, operable, sin perder lo escrito) SIN hacer el PUT; la
validación `0 < crítico < alto` sigue siendo del backend. Las etiquetas con coma
decimal y el restablecido del borrador tras guardar se conservan.

### WR-04: Seguimiento drops rows with missing responsable (silent INNER JOIN)

**Files modified:** `backend/app/routers/seguimiento.py`, `backend/app/schemas/ejecucion.py`, `frontend/src/api/cliente.ts`, `frontend/src/pages/Seguimiento.tsx`
**Status:** fixed
**Applied fix:** el join con `Persona` ahora es `isouter=True` (mismo patrón que
`recomendacion`): una integridad futura imperfecta ya no elimina casos del
seguimiento silenciosamente. `SeguimientoFilaDTO.responsable_id` y
`responsable_nombre` pasaron a opcionales (`None` cuando la fila no tiene
responsable) y el front renderiza el fallback `"—"` (igual que
`recomendacion_titulo`). El tipo espejo `SeguimientoFila` de `cliente.ts` quedó
`number | null` / `string | null`.

### WR-05: Pestañas de Seguimiento: contadores por estado cuentan solo la página

**Files modified:** `frontend/src/pages/Seguimiento.tsx`
**Status:** fixed: requires human verification
**Applied fix (opción elegida, sin cambio de backend):** `filasSegunEstado` se
reemplazó por `conteoPestaña`. Los estados SERVIDOS en `conteos`
(`en_curso`, `seguimiento`, `cerrados`) muestran el total del CONJUNTO COMPLETO
(igual que los KPI); "● Vencida" sigue con `conteos.vencidos` y "Todas" con
`total`. "Decidida" y "Anulada" NO tienen conteo servido por el backend: se
muestra el conteo de página SOLO cuando `total <= CASOS_POR_PAGINA` (la página ES
el conjunto completo y el conteo es el total real); con más de una página se OMITE
el número en vez de presentar el conteo de una página como si fuera el total —
el cliente no inventa conteos que el backend no sirve (C-2).

### WR-06: Comparativo: banda del PET mínimo derivada en el cliente con umbrales hardcodeados

**Files modified:** `frontend/src/components/Comparativo.tsx`
**Status:** fixed: requires human verification
**Applied fix (opción preferida de la revisión, sin cambio de backend):** el duelo
dejó de derivar bandas en el navegador — se eliminó el ternario con los umbrales
1/3 hardcodeados de ambas cifras. La cifra "antes" no lleva clase de banda
(neutra) y la cifra "después" conserva ÚNICAMENTE la regla bloqueada del sketch:
teal (`pet-mejora`) solo con mejora real entre cifras SERVIDAS. El color de banda
vive en los chips-leyenda y la tabla de conteos, ambos servidos por el backend —
"el color de banda nunca indica si el cambio es bueno" queda sin excepción de
cliente.

### IN-08: `ComparativoDTO.ventana_*` viajan como `date` ISO

**Files modified:** `frontend/src/components/Comparativo.tsx`, `frontend/src/pages/Comparativos.test.tsx`
**Status:** fixed
**Applied fix:** las 4 fechas de ventana de las notas al pie se formatean con el
util central `formatoFechaHora` (patrón `${fecha}T00:00:00`, igual que las fechas
de la tabla de seguimiento) en vez del ISO crudo. La aserción del Test 1 se
actualizó al formato es-CO real de Intl ("18 de jul de 2026 · 00:00 – …").

## Skipped Issues

### IN-01: `_es_vencida` usa `hoy` del servidor (naive local)

**File:** `backend/app/routers/seguimiento.py`
**Reason:** SKIP — coherente con el Supuesto A8 y con el resto del sistema; piloto
en un solo servidor. Ya documentado en el código.

### IN-02: Seguimiento pagina en memoria tras cargar todas las filas

**File:** `backend/app/routers/seguimiento.py`
**Reason:** SKIP — deuda consciente aceptada (necesidad #4 de la revisión); el
volumen del piloto (cientos de casos) lo hace fino. Mover filtro/paginación a SQL
es complejidad sin beneficio de piloto.

### IN-03: `Comparativo.intervenciones()` carga todas las ejecuciones

**File:** `backend/app/services/comparativos.py`
**Reason:** SKIP — escala de piloto; el join + dedupe en Python es O(ejecuciones),
aceptable. Un GROUP BY SQL añade complejidad sin beneficio medible ahora.

### IN-04: RegistroEjecucion resuelve el evento vía `listarSeguimiento({limit:1000})`

**File:** `frontend/src/pages/RegistroEjecucion.tsx`
**Reason:** SKIP — workaround documentado (necesidad #1: no existe GET de decisión
por id); añadir el endpoint es una decisión de contrato (04-01), no un fix de
revisión.

### IN-05: Dropzone revoca object URLs en onLoad

**File:** `frontend/src/components/DropzoneEvidencia.tsx`
**Reason:** SKIP — correcto en la práctica (el bitmap de la `<img>` ya se cargó);
el patrón más blindado (revocar al desmontar) es un refactor sin síntoma actual.

### IN-06: Demo seed: `texto_final` como marca de idempotencia

**File:** `backend/app/services/ingesta.py`
**Reason:** SKIP — riesgo anecdótico aceptado (necesidad #3); una columna dedicada
de marca es un cambio de esquema injustificado para el piloto.

### IN-07: `sembrar_escenario_demo` commitea fuera de la transacción de carga

**File:** `backend/app/services/ingesta.py`
**Reason:** SKIP — coherente con D-19 (el demo es ornamento): la carga real queda
confirmada aunque el sembrado falle; comportamiento aceptado en la fase.

### IN-09: `nombre_original` truncado a 255 sin normalización Unicode

**File:** `backend/app/services/ejecucion.py`
**Reason:** SKIP — correcto tal cual (verificado en la revisión: solo trazabilidad,
jamás participa en rutas de disco).

## Notas

- Los 4 hallazgos "Necesidad" del review son deudas conscientes aceptadas en la
  fase (verificadas por el revisor) — fuera de alcance por política del fixer.
- No se creó ningún commit: la usuaria revisa el working tree y commitea ella.
  Archivos modificados (7): `backend/app/services/ejecucion.py`,
  `backend/app/routers/seguimiento.py`, `backend/app/schemas/ejecucion.py`,
  `frontend/src/api/cliente.ts`, `frontend/src/pages/Seguimiento.tsx`,
  `frontend/src/pages/Admin.tsx`, `frontend/src/components/Comparativo.tsx` +
  tests ajustados (`frontend/src/pages/Comparativos.test.tsx`,
  `frontend/src/pages/Admin.test.tsx`).
- WR-03/WR-05/WR-06 quedan marcados `fixed: requires human verification`: son
  cambios de lógica de presentación (mensaje de cliente, omisión de contadores,
  regla de color del duelo) que conviene confirmar visualmente en la verificación
  de la fase; las suites automatizadas pasan (121 + 88).

---

_Fixed: 2026-11-23T23:45:00-05:00_
_Fixer: the agent (gsd-code-fixer)_
_Iteration: 1_
