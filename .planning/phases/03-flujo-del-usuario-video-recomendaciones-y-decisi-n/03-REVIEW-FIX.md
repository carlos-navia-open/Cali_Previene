---
phase: "03"
fixed_at: 2026-11-23
review_path: .planning/phases/03-flujo-del-usuario-video-recomendaciones-y-decisi-n/03-REVIEW.md
iteration: 1
findings_in_scope: 11
fixed: 11
skipped: 0
status: all_fixed
---

# Fase 03: Reporte de corrección de la revisión de código

**Fecha de corrección:** 2026-11-23
**Revisión fuente:** `03-REVIEW.md`
**Iteración:** 1

**Resumen:**
- Hallazgos en alcance: 11 (fix_scope: all — 5 Warning + 6 Info)
- Corregidos: 11
- Omitidos: 0

**Modo de trabajo:** los cambios se aplicaron DIRECTAMENTE en el checkout
principal y quedan SIN staging y SIN commit — el usuario los revisa y hace el
commit manualmente (instrucción explícita del orquestador: prohibidos `git
commit`/`git add`/worktrees para esta corrida).

## Fixed Issues

### WR-01: Cambio de causa roba el foco y lo manda al encabezado

**Archivos modificados:** `frontend/src/pages/Evento.tsx`
**Commit:** pendiente (el usuario hace el commit manualmente)
**Fix aplicado:** el foco al `<header>` ocurre SOLO en el primer montaje con
datos, con la ref `yaEnfocado` (`useEffect` sobre `[detalle]` guarda la
bandera antes de enfocar). Los cambios de causa (que re-consultan el detalle
con `?causa_id` y actualizan `detalle`) ya no transportan el foco al inicio
de la página; "Reintentar" tras un fallo de carga tampoco (el detalle llega
de nuevo, pero la bandera ya quedó en true — el foco se respeta).

### WR-02: Carrera en `cambiarCausa` sin guard; el backend acepta recomendación de otra causa

**Archivos modificados:** `frontend/src/pages/Evento.tsx`,
`frontend/src/api/cliente.ts`, `backend/app/schemas/decisiones.py`,
`backend/app/services/decisiones.py`
**Commit:** pendiente (el usuario hace el commit manualmente)
**Fix aplicado:**
- **(a) Frontend:** guard `solicitudVigente` (ref de contador, patrón ya
  usado en `Tablero.tsx` y `Decisiones.tsx`) en `cambiarCausa`: la respuesta
  de una solicitud vieja se descarta (`return` antes de `setDetalle`) y solo
  el último clic apaga el spinner (`setCargandoCausa(false)` condicionado).
- **(b) Backend:** el POST ahora acepta un campo opcional `causa_id` (la
  causa marcada en pantalla) y el servicio valida — método nuevo
  `_validar_recomendacion`, patrón de `_validar_personas` — que la
  `recomendacion_id` exista y pertenezca a esa causa; si el cuerpo no trae
  `causa_id`, valida contra la causa sugerida del evento
  (`evento.causa_probable_id`); sin causa en ninguna parte, solo exige
  existencia. Incoherencia o id fantasma → 422 operable (ver IN-03).
  `Evento.tsx` envía `causa_id: causaActivaId` en el registro (la anulación
  conserva el cuerpo EXACTO `{estado:"anulada"}` del contrato C-1).

**Nota de adaptación:** la sugerencia original de la revisión era "opcional"
y no detallaba cómo conoce el backend la causa marcada: sin el campo en el
contrato, la única validación posible era contra `evento.causa_probable_id`,
que habría roto el flujo diseñado D-11 (cambiar de causa y elegir una
recomendación de ESA causa terminaría siempre en 422). La adaptación extiende
el DTO con `causa_id` opcional (retrocompatible) para que la validación sea
coherente con la pantalla. Verificado: los POST de `test_decisiones.py`,
`test_priorizacion.py` y `test_ingesta.py` siguen en 201 (19 passed).

### WR-03: Fallo del POST de decisión reemplaza toda la pantalla y pierde el formulario

**Archivos modificados:** `frontend/src/pages/Evento.tsx`
**Commit:** pendiente (el usuario hace el commit manualmente)
**Fix aplicado:** estado nuevo `errorRegistro` separado del `error` de carga.
Los `catch` de `registrar` y `anular` ahora alimentan `errorRegistro`, que se
renderiza como `Alert variant="danger"` DENTRO del paso 3, encima del
formulario — el formulario permanece montado y el texto/responsables ya
tecleados se conservan (el botón "Registrar decisión" hace de reintento). La
pantalla completa de error con "Reintentar"/"Volver al tablero" queda
reservada a los fallos de `cargar()` (carga del evento o del catálogo). Una
recarga (`cargar()`) limpia también `errorRegistro`.

### WR-04: `cargar_eventos()` se consume dos veces por ingesta

**Archivos modificados:** `backend/app/services/ingesta.py`
**Commit:** pendiente (el usuario hace el commit manualmente)
**Fix aplicado:** `_persistir_fuente` materializa
`eventos = self.proveedor.cargar_eventos()` UNA sola vez al inicio y
reutiliza la misma lista en el bloque "1b. Causas probables" y en el paso
"3. Eventos individuales". Con el proveedor simulado se elimina la segunda
ejecución completa del generador (decenas de miles de DTOs) por cada
`cargar()`/`recargar()`, y con una fuente futura no determinista causas y
filas ya no pueden divergir (riesgo de FK nula o causa fantasma).

### WR-05: "Decisión registrada por" hace fallback silencioso al responsable de ejecución

**Archivos modificados:** `frontend/src/components/FormularioDecision.tsx`
**Commit:** pendiente (el usuario hace el commit manualmente)
**Fix aplicado:** validación en `registrar()`: si hay un nombre tecleado en
"Decisión registrada por" que no matchea el catálogo de decisores, error de
campo "Quien registra debe ser una persona del catálogo." (con
`aria-invalid`, mismo patrón del campo responsable). Si el campo queda vacío,
hint explícito del fallback: "Si se deja vacío, se registrará a nombre del
responsable de ejecución." — el fallback del POST no cambia (el formulario
sigue enviando el id del responsable de ejecución cuando no se teclea nada).

### IN-01: Detección de conflicto de versión acoplada al mensaje de SQLite

**Archivos modificados:** `backend/app/services/decisiones.py`
**Commit:** pendiente (el usuario hace el commit manualmente)
**Fix aplicado:** `_es_conflicto_version` compara además contra el NOMBRE de
la constraint (`uq_decision_evento_version`, el que PostgreSQL reporta en
"duplicate key value violates unique constraint"). El comportamiento SQLite
queda intacto (mismos 409 del Test 8) y la migración prevista en ADR-0001 ya
no convertiría un duplicado en 500.

### IN-02: `setTimeout(navigate, 1500)` sin limpieza al desmontar

**Archivos modificados:** `frontend/src/pages/Evento.tsx`
**Commit:** pendiente (el usuario hace el commit manualmente)
**Fix aplicado:** ref `temporizadorNavegacion` guarda el id del timeout que
fijan `registrar` y `anular`; el cleanup del efecto de montaje hace
`clearTimeout` al desmontar (o al cambiar de evento). Si el usuario navega
por su cuenta (migas, "Volver"), el temporizador ya no dispara un
`navigate("/")` desde un componente desmontado.

### IN-03: `recomendacion_id` inexistente produce 500 en vez de 422

**Archivos modificados:** `backend/app/services/decisiones.py`,
`backend/app/routers/decisiones.py`
**Commit:** pendiente (el usuario hace el commit manualmente)
**Fix aplicado:** el servicio valida la existencia de la recomendación
(método `_validar_recomendacion`, patrón de `_validar_personas`) con la
excepción nueva `RecomendacionNoEncontrada`; el router la mapea a 422 con
detail en español ("La recomendación indicada no existe en el catálogo.").
Un id fantasma vía API directa ya no llega al `commit` como IntegrityError
ajena (500).

### IN-04: Historial muestra "Decisión del catálogo" en lugar del título

**Archivos modificados:** `backend/app/schemas/decisiones.py`,
`backend/app/services/priorizacion.py`, `backend/app/routers/decisiones.py`,
`frontend/src/api/cliente.ts`, `frontend/src/pages/Evento.tsx`,
`frontend/src/pages/Evento.test.tsx`
**Commit:** pendiente (el usuario hace el commit manualmente)
**Fix aplicado:** `DecisionDTO` trae `recomendacion_titulo` (resuelto en el
backend, patrón C-2): el servicio de detalle resuelve los títulos del
historial con UNA consulta (`RecomendacionCatalogo.id.in_(...)`) y el router
resuelve el título para la respuesta del POST. El cliente espeja el campo en
su interfaz `Decision` y el historial de `Evento.tsx` muestra
`texto_final ?? recomendacion_titulo ?? "Decisión del catálogo"` — el
placeholder genérico solo aparece si el backend no pudiera resolver nada.
**Test actualizado (mínimo):** los dos fixtures `Decision` de
`Evento.test.tsx` ganan el campo `recomendacion_titulo` exigido por el
contrato tipado (necesario para `tsc --noEmit`; sin cambio de aserciones).

### IN-05: Ids de Tooltip duplicados en los chips del tablero

**Archivos modificados:** `frontend/src/components/ChipDecision.tsx`
**Commit:** pendiente (el usuario hace el commit manualmente)
**Fix aplicado:** el id del `Tooltip` incluye el evento:
`tooltip-chip-{eventoId}-{estado}` — sin ids repetidos entre las ~25 filas
(HTML válido para lectores de pantalla). `TablaPrioridades` ya pasaba
`eventoId`; no hizo falta tocar más llamadas.

### IN-06: Copys con valor crudo de enum y ternario redundante

**Archivos modificados:** `frontend/src/pages/Evento.tsx`,
`frontend/src/pages/Decisiones.tsx`
**Commit:** pendiente (el usuario hace el commit manualmente)
**Fix aplicado:**
- **(a) Franja:** el encabezado y la pill "según patrón" de `Evento.tsx`
  muestran `etiquetaFranja(detalle.franja)` en lugar del valor crudo
  (`manana` sin acento). **Elección documentada:** se reutiliza la función
  `etiquetaFranja` ya existente en `utils/formato.ts` (creada en la corrección
  de la Fase 02 y usada por `IndicadoresMes`) en vez de crear
  `ETIQUETAS_FRANJA` en el backend — es la opción más consistente con el
  código: el mapeo centralizado del cliente ya existía para este mismo
  enum, sin formato libre en las páginas.
- **(b) Ternario redundante:** en `Decisiones.tsx` las dos ramas de
  `e instanceof ErrorApi` eran idénticas — queda una sola cadena y el
  `catch` sin enlace (`import { ErrorApi }` retirado por dejar de usarse;
  `noUnusedLocals` lo habría marcado).

## Verificación

Gates ejecutados en el CHECKOUT PRINCIPAL (no hubo worktree en esta corrida,
por prohibición del orquestador), por lo que los resultados son directamente
reproducibles desde el árbol de trabajo:

- **Backend:** `ast.parse` OK para los 5 archivos editados;
  `uv run python -m pytest tests/test_decisiones.py tests/test_ingesta.py -q`
  → **19 passed** (módulos dirigidos de los servicios tocados).
- **Frontend:** `npx tsc --noEmit` → **OK (0 errores)**;
  `npx vitest run src/pages/Evento.test.tsx src/pages/Decisiones.test.tsx`
  → **22 passed** (2 archivos).
- No se ejecutó la suite completa ni `npm run build` (prohibido por el
  orquestador); la verificación completa corresponde a la fase verificadora.
- Nota de lógica: WR-02 (guard de carrera y validación causa↔recomendación)
  y WR-03 (separación de estados de error) cambian comportamiento — se
  verificaron sintaxis, tipos y tests dirigidos, y se recomienda confirmación
  humana en el UAT de la fase.

## Resumen de archivos modificados

| Archivo | Hallazgos |
|---------|-----------|
| `backend/app/schemas/decisiones.py` | WR-02b, IN-04 |
| `backend/app/services/decisiones.py` | WR-02b, IN-01, IN-03 |
| `backend/app/routers/decisiones.py` | IN-03 (mapeo 422), IN-04 |
| `backend/app/services/priorizacion.py` | IN-04 |
| `backend/app/services/ingesta.py` | WR-04 |
| `frontend/src/api/cliente.ts` | WR-02b, IN-04 |
| `frontend/src/pages/Evento.tsx` | WR-01, WR-02a/b, WR-03, IN-02, IN-04, IN-06a |
| `frontend/src/components/FormularioDecision.tsx` | WR-05 |
| `frontend/src/components/ChipDecision.tsx` | IN-05 |
| `frontend/src/pages/Decisiones.tsx` | IN-06b |
| `frontend/src/pages/Evento.test.tsx` | fixture IN-04 (campo nuevo en contrato) |

---

_Corregido: 2026-11-23_
_Corrector: el agente (gsd-code-fixer)_
_Iteración: 1_
