---
phase: 04-ejecuci-n-seguimiento-y-comparativo-antes-despu-s
depth: standard
status: issues_found
files_reviewed: 52
findings:
  critical: 0
  blocker: 0
  warning: 6
  info: 9
  total: 15
  necessity: 4
reviewed_at: 2026-11-23
scope_note: >-
  Scope from SUMMARY.md key-files (4 planes) cross-checked with git status
  (working tree — phase 4 is uncommitted). Evaluation-scope resolver reported
  degraded (no-task-commit-rows), so the SUMMARY scope is authoritative.
  ConfirmacionAccion.tsx (modified per 04-03 deviations, absent from
  key-files) was added to the scope.
---

# Phase 04 Code Review — Ejecución, seguimiento y comparativo antes/después

Revisión estándar (por archivo, con cruces entre módulos) de los 52 archivos
cambiados en la fase: backend (máquina de estados de ejecución/cierre,
seguimiento, comparativos, parámetros, congelación de bandas, escenario demo)
y frontend (seguimiento, registro de ejecución, cierre, comparativo, umbrales
en /admin).

## Veredicto

**Sin hallazgos críticos.** La máquina de estados es correcta y los guards
server-side (vigente-only, no juez y parte, validación de evidencia con magic
bytes + nombre UUID) están bien implementados. Se reportan 6 warnings
(robustez/consistencia, ninguno rompe el piloto) y 9 infos.

---

## Warnings

### WR-01: Orphan evidence files on failed/partial upload
**File:** `backend/app/services/ejecucion.py` (`registrar_ejecucion`, `guardar_evidencia`)
**Severity:** warning
**Category:** robustez / consistencia disco↔BD

Los binarios se escriben en disco **dentro del loop de fotos, antes del
`commit()`**. Si la foto 3 de 5 falla la validación (tamaño/magic bytes) o el
`commit()` falla, las fotos 1–2 ya quedaron escritas en `static/evidencias/`
y la transacción se revierte: quedan archivos huérfanos sin fila en
`evidencia`, sin ningún mecanismo de recolección.

En el piloto el impacto es bajo (espacio en disco), pero el patrón crece con
el uso real. Mitigación simple: validar TODOS los archivos primero (leer y
verificar magic bytes en memoria), y escribir a disco solo después de
validarlos todos, inmediatamente antes del commit; o limpiar los escritos en
el `except`.

### WR-02: WebP magic check accepts any RIFF container
**File:** `backend/app/services/ejecucion.py` (`MAGIC_BYTES`)
**Severity:** warning
**Category:** seguridad (baja) / validación de entrada

La regla `(b"RIFF", ".webp")` acepta **cualquier** archivo RIFF (WAV, AVI,
otro contenedor) mientras el cliente no declare un content-type fuera de la
whitelist — un WAV subido sin content-type (o con uno genérico
`application/octet-stream`... que sí es rechazado; sin header pasa) se guarda
como `{uuid}.webp`. La validación correcta es el índice 8–12 del header:
`contenido[8:12] == b"WEBP"`.

Riesgo real bajo (el archivo se sirve estático con extensión `.webp`, no se
ejecuta), pero cierra la puerta a la confusión de tipos.

### WR-03: Admin threshold inputs allow NaN via empty field
**File:** `frontend/src/pages/Admin.tsx` (`guardarUmbrales`, inputs numéricos)
**Severity:** warning
**Category:** bug latente (UX operable)

`onChange` hace `Number(e.target.value)`: si el usuario borra el campo,
`Number("") === 0`, y el PUT sale con `critico_max: 0` → el validador del
backend responde 422 (bien), pero el mensaje que viaja es "El umbral alto debe
ser mayor que el crítico…", que **no** explica lo que el usuario ve (campo
vacío). Peor: `Number("")` es 0 y `Number("1,5")` (coma decimal, teclado es-CO)
es `NaN` → el PUT sale con `NaN`, que `JSON.stringify` serializa como `null`
→ 422 con mensaje de validación también confuso.

Sugerencia: `const v = e.target.valueAsNumber; if (!Number.isFinite(v)) return;`
más mensaje cliente propio para campo vacío.

### WR-04: Seguimiento drops rows with missing responsable (silent INNER JOIN)
**File:** `backend/app/routers/seguimiento.py` (join con `Persona`)
**Severity:** warning
**Category:** robustez de consulta

`Decision.responsable_id` es NOT NULL, así que hoy no pierde filas. Pero el
join INNER con `responsable` y `recomendacion` (outer, este último bien) hace
que cualquier integridad futura imperfecta (purga parcial, import manual)
elimine casos del seguimiento **silenciosamente**, desalineando los conteos
KPI de la pestaña del front (`filasSegunEstado` cuenta sobre `pagina.filas`,
no sobre `conteos`). Hoy no ocurre; el riesgo es la degradación silenciosa.
Costo de blindarlo: `isouter=True` + fallback de nombre "—", igual que
`recomendacion`.

### WR-05: Pestañas de Seguimiento: contadores por estado cuentan solo la página
**File:** `frontend/src/pages/Seguimiento.tsx` (`filasSegunEstado`)
**Severity:** warning
**Category:** bug de UI con paginación

Los contadores del KPI son del conjunto completo (servidos), pero el contador
de cada pestaña de estado (`Decidida`, `En curso`, …) se calcula con
`pagina.filas.filter(...)` — **solo la página actual (25 filas)**. Con más de
25 casos, el contador de la pestaña dice p. ej. "Decidida 3" mientras el KPI
dice 17. La pestaña "● Vencida" sí usa `conteos.vencidos` (correcto).

Sugerencia: pedir a 04-01 un `conteos` por estado (o un total por estado
servido), o mostrar el contador solo cuando `total <= CASOS_POR_PAGINA`.

### WR-06: Comparativo: banda del PET mínimo derivada en el cliente con umbrales hardcodeados
**File:** `frontend/src/components/Comparativo.tsx` (duelo, clases `pet`)
**Severity:** warning
**Category:** violación leve de C-2/IN-04 (cliente deriva clasificación)

El color del duelo usa literales `> 1 && < 3 ? "alto" : >= 3 ? "moderado" : "critico"`
— los umbrales 1/3 viven ahora en BD (D-16) y el admin puede cambiarlos. Si
el admin pone crítico=2.0, la cifra del duelo sigue coloreando con 1/3. El
resto de la app jamás deriva bandas en el navegador (regla IN-04). La frase de
impacto usa los conteos servidos (bien); solo el color de la cifra deriva.

Sugerencia: que 04-02 sirva `banda` del PET mínimo (o los umbrales vigentes)
en `ComparativoDTO`; mientras tanto, documemtar la desviación.

---

## Info

### IN-01: `_es_vencida` usa `hoy` del servidor (naive local)
`backend/app/routers/seguimiento.py` — `date.today()` del servidor decide la
vencencia (Supuesto A8, coherente con el resto). Documentado; correcto para el
piloto en un solo servidor.

### IN-02: Seguimiento pagina en memoria tras cargar todas las filas
`backend/app/routers/seguimiento.py` — el filtrado/paginación son en Python
sobre el conjunto completo de casos vigentes. Con el volumen del piloto
(miles de eventos → cientos de casos) es aceptable; si crece, mover el filtro
de estado a SQL y usar `LIMIT/OFFSET`.

### IN-03: `Comparativo.intervenciones()` carga todas las ejecuciones
`backend/app/services/comparativos.py` — el join trae todas las ejecuciones y
deduplica en Python. Fino para el piloto; un `GROUP BY`/ventana SQL lo hace
O(intersecciones).

### IN-04: RegistroEjecucion resuelve el evento vía `listarSeguimiento({limit:1000})`
`frontend/src/pages/RegistroEjecucion.tsx` — workaround documentado (no existe
GET de decisión por id). Con >1000 casos vigentes la fila no se encontraría
(no encontrada en vez de error). Aceptable como deuda consciente; la alternativa
es el endpoint GET de decisión.

### IN-05: Dropzone revoca object URLs en onLoad
`frontend/src/components/DropzoneEvidencia.tsx` — la miniatura revoca su
object URL al renderizar. Si React re-renderiza la lista, la `<img>` ya tiene
su bitmap; correcto en la práctica. (Patrón más blindado: revocar al
desmontar/quitar chip.)

### IN-06: Demo seed: `texto_final` como marca de idempotencia
`backend/app/services/ingesta.py` (`sembrar_escenario_demo`) — el caso vencido
demo se deduplica por `texto_final == CASO_VENCIDO_DEMO`; si un funcionario
escribe ese mismo texto en una decisión real, el sembrado la trataría como
marca (efecto: no crear el demo, sin daño). Riesgo anecdótico; una marca en
columna dedicada lo eliminaría.

### IN-07: `sembrar_escenario_demo` commitea fuera de la transacción de carga
Se invoca tras `self.session.commit()` de la carga; su propio `commit()` final
es independiente — si el sembrado falla, la carga ya quedó confirmada (los
eventos están, el demo no). Aceptable (D-19: el demo es ornamento), pero no es
"todo-o-nada" conjunto.

### IN-08: `ComparativoDTO.ventana_*` viajan como `date` ISO
El front los imprime crudos (`2026-08-15 – 2026-09-12`) sin formatear a es-CO,
a diferencia de todas las demás fechas (`formatoFechaHora`). Consistencia de
formato pendiente; no bloquea.

### IN-09: `nombre_original` truncado a 255 sin normalización Unicode
`backend/app/services/ejecucion.py` — solo trazabilidad, jamás rutas (verificado:
ningún uso construye rutas con él). Correcto tal cual.

---

## Necesidad (deuda consciente aceptada en la fase, verificada)

Estas desviaciones fueron decisiones documentadas de los SUMMARY; se listan
para que la revisión las confirme como aceptables:

1. **RegistroEjecucion sin GET de decisión** (IN-04) — contrato C-2 reutilizado; aceptable.
2. **Campo "Cierra" controlado por nombre** (`Evento.tsx`) — hallazgo de depuración de 04-03; el id se resuelve al confirmar y hay 422/409 server-side; aceptable.
3. **Demo seed con marcas por nota/texto** (IN-06) — idempotencia por get-or-create determinista; aceptable para el piloto.
4. **Paginación en memoria del seguimiento** (IN-02) — volumen del piloto; aceptable.

## Cruces verificados (sin hallazgos)

- Guard "no juez y parte" server-side: UI lo pide Y backend lo fuerza (409) — correcto.
- Solo la decisión VIGENTE acepta ejecución/cierre (409 para históricas) — correcto.
- Ventanas semiabiertas del comparativo: `antes = [fecha-28d, fecha)`,
  `después = [fecha, fecha+28d)` — sin doble conteo ni hueco; las 4 fechas
  siempre declaradas (D-12).
- `banda_de` parametrizada con constantes únicas compartidas seed/defaults — sin duplicación de umbrales.
- Congelación D-18: ingesta escribe `banda` con umbrales leídos UNA vez; PUT de umbrales no reescribe eventos — probado en suite.
- `pet_segundos` NOT NULL → la comparación de PET mínimo no puede recibir None.
- `/media` montado sobre la raíz estática con catch-all SPA que resuelve y
  valida `is_relative_to(_DIST)` (path traversal bloqueado, CR-01 previo).
- FormData sin Content-Type en `registrarEjecucion` (boundary del navegador) — correcto.
- `preferencias.ts`: degradación silenciosa verificada en la nueva clave `cp:solo-vencidos`.
- Rutas y NavLinks de /seguimiento, /comparativos, /ejecucion/:decisionId presentes y coherentes.

## Cobertura de la revisión

52 archivos: 14 creados + 38 modificados según SUMMARY, más
`ConfirmacionAccion.tsx` (modificado en desviación de 04-03, ausente de
key-files) — leídos los servicios, routers, modelos, schemas y páginas
completos; tests (`test_ejecucion.py`, `test_comparativos.py`,
`test_parametros_bandas.py`, `Seguimiento.test.tsx`, `RegistroEjecucion.test.tsx`,
`Comparativos.test.tsx`, `Admin.test.tsx`, `Evento.test.tsx`, `conftest.py`),
`pyproject.toml`, `uv.lock`, `index.css` y `docs/manuales/administracion.md`
verificados por muestreo (la suite completa reporta 121 backend + 88 front en
verde en los SUMMARY; no se re-ejecutó en la revisión).
