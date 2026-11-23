---
phase: "03"
phase_name: "Flujo del usuario: video, recomendaciones y decisión"
depth: standard
date: 2026-11-23
files_reviewed: 43
status: issues
findings:
  critical: 0
  warning: 5
  info: 6
  total: 11
scope_note: >
  Alcance tomado de los archivos creados/modificados por los 5 SUMMARY de la
  fase (backend 23 + frontend 19 + manuales 2, sin duplicados). Código fuente
  revisado en profundidad (por archivo, con verificación cruzada entre capas);
  archivos de prueba revisados a nivel de patrón (suite completa verde:
  89 pytest + 63 vitest + build Vite OK).
---

# Code Review — Phase 03: Flujo del usuario (video, recomendaciones y decisión)

## Resumen

La fase entrega el flujo de decisión completo de punta a punta con calidad
sólida: historial append-only correctamente protegido por constraint de BD,
cerradura compartida ingesta↔decisión (C-3) bien implementada, purga segura
con guardia antes del borrado, DTOs con datos resueltos en el backend (C-2)
y frontend con manejo de carreras correcto en Tablero/Decisiones
(`solicitudVigente`). Los hallazgos de la revisión de planes (REVIEWS.md) que
bloqueaban (validador XOR vs. POST de anulación) quedaron resueltos en el
código ejecutado: `DecisionNuevaDTO._validar_contenido_segun_estado` permite
el cuerpo `{estado:"anulada"}` y el servicio hereda contenido/responsables.

**0 hallazgos críticos.** 5 advertencias (3 de UX/accesibilidad en
`Evento.tsx`, 1 de rendimiento en ingesta, 1 de integridad de atribución en
el formulario) y 6 informativas. Ninguna bloquea el cierre de la fase; las
WR se recomiendan para la iteración de pulido o como insumo de la Fase 4.

## Findings

### Warnings

#### WR-01 — Cambio de causa roba el foco y lo manda al encabezado (accesibilidad/teclado)
- **Archivo:** `frontend/src/pages/Evento.tsx:88-91`
- **Evidencia:** `useEffect(() => { if (detalle) encabezadoRef.current?.focus(); }, [detalle])` —
  `cambiarCausa()` hace `setDetalle(actualizado)` con la re-consulta
  `?causa_id`, lo que dispara el efecto y mueve el foco al `<header>` de la
  página.
- **Impacto:** un usuario de teclado que marca un chip de causa queda
  transportado al inicio de la página en cada cambio de causa; el flujo
  "marcar causa → leer tarjetas → elegir" se rompe para navegación sin ratón.
  También afecta tras "Reintentar" (aceptable ahí), pero no debería re-ejecutarse
  en cambios de causa.
- **Sugerencia:** acotar el foco inicial al primer montaje con datos
  (p. ej. `useEffect(..., [])` + ref de "ya enfocado", o dependencia sobre
  `noEncontrado`/primer `detalle !== null`), no sobre cada objeto `detalle`.

#### WR-02 — Carrera en `cambiarCausa` sin guard de solicitud vigente; el backend acepta recomendación de otra causa
- **Archivos:** `frontend/src/pages/Evento.tsx:120-136` · `backend/app/services/decisiones.py:131-145`
- **Evidencia:** dos clics rápidos en chips distintos lanzan dos
  `obtenerDetalleEvento(id, causaId)` sin identificador de solicitud; el
  `setDetalle` lo gana la respuesta que llegue última (no el último clic) y el
  catch intermedio deja las tarjetas con las recomendaciones de la causa
  anterior mientras el chip nuevo queda marcado. El POST resultante envía
  `recomendacion_id` que puede no pertenecer a la causa marcada, y el
  backend no valida esa coherencia (solo valida personas en
  `_validar_personas`).
- **Impacto:** decisión registrada con par (causa marcada, recomendación de
  otra causa) inconsistente — dato de auditoría con semántica confusa.
- **Sugerencia:** replicar el guard `solicitudVigente` (patrón ya usado en
  `Tablero.tsx:138` y `Decisiones.tsx:89`) en `Evento.tsx`, y opcionalmente
  validar en el servicio que `recomendacion_id` pertenezca a la causa
  marcada del evento (o a la sugerida si no se cambió).

#### WR-03 — Fallo del POST de decisión reemplaza toda la pantalla y pierde el formulario
- **Archivo:** `frontend/src/pages/Evento.tsx:158-190` (ramas `catch` de `registrar`/`anular` → `setError`)
- **Evidencia:** el render temprano `if (error && !exito)` devuelve la
  pantalla de error completa; el formulario (con responsable, texto y fecha
  ya tecleados) se desmonta. "Reintentar" llama `cargar()`, que además de
  recargar resetea `detalle` a null.
- **Impacto:** un fallo transitorio de red en el registro destruye el trabajo
  del funcionario (pérdida de datos de entrada) — contrario a la meta de
  usabilidad para usuarios no técnicos.
- **Sugerencia:** diferenciar el error de registro (mostrar la Alert dentro
  del paso 3, conservando el formulario montado) del error de carga inicial;
  reservar la pantalla completa de error para fallos de `cargar()`.

#### WR-04 — `cargar_eventos()` se consume dos veces: el generador produce el dataset completo dos veces por ingesta
- **Archivo:** `backend/app/services/ingesta.py:113-121` y `:163` (`_persistir_fuente`)
- **Evidencia:** el bloque "1b. Causas probables que traen los eventos" itera
  `self.proveedor.cargar_eventos()` para poblar `causas`, y el paso "3.
  Eventos individuales" vuelve a llamar `self.proveedor.cargar_eventos()`.
  Con el proveedor simulado cada llamada ejecuta `GeneradorCalibrado.generar`
  completo (~9 intersecciones × 9 meses × ~600 eventos ≈ decenas de miles de
  DTOs) — doble trabajo de CPU y memoria en cada `cargar()`/`recargar()`.
- **Impacto:** rendimiento (la ingesta tarda el doble de lo necesario). Riesgo
  latente: con un proveedor futuro no determinista, el diccionario de causas y
  las filas insertadas podrían divergir (FK nula o causa fantasma).
- **Sugerencia:** materializar una sola vez `eventos = self.proveedor.cargar_eventos()`
  al inicio de `_persistir_fuente` y reutilizarla para causas y filas.

#### WR-05 — "Decisión registrada por" hace fallback silencioso al responsable de ejecución
- **Archivo:** `frontend/src/components/FormularioDecision.tsx:53-66`
- **Evidencia:** `registradoPorId: idRegistrador ?? idResponsable` — si el
  nombre tecleado en "Decisión registrada por" no coincide con el catálogo de
  decisores, el POST atribuye el registro al ejecutor sin ningún aviso (el
  campo no es obligatorio ni valida contra la lista).
- **Impacto:** dato de auditoría ("quién registró") puede quedar atribuido a
  la persona equivocada de forma silenciosa; el historial es append-only, así
  que corregirlo exige anular y re-registrar.
- **Sugerencia:** si `registradoPor` está tecleado y no matchea, mostrar
  error de campo ("Quien registra debe ser una persona del catálogo"); si el
  campo queda vacío, hacer explícito el fallback (hint "se registrará a
  nombre del responsable de ejecución") o exigirlo.

### Info

#### IN-01 — Detección de conflicto de versión acoplada al formato de mensaje de SQLite
- **Archivo:** `backend/app/services/decisiones.py:40-45` (`_es_conflicto_version`)
- **Detalle:** matchea `"unique constraint failed"` + `"decision.evento_id"`
  del mensaje de SQLite. ADR-0001 fija SQLite para el piloto (correcto hoy),
  pero la migración a PostgreSQL prevista no matchearía
  (`duplicate key value violates unique constraint "uq_decision_evento_version"`)
  y el duplicado devolvería 500 en vez de 409. Al migrar, comparar también
  contra el nombre de la constraint.

#### IN-02 — `setTimeout(navigate, 1500)` sin limpieza al desmontar
- **Archivo:** `frontend/src/pages/Evento.tsx:170-171` y `:191-192`
- **Detalle:** si el usuario navega por su cuenta (migas, "Volver") antes de
  que venza el temporizador de la confirmación, el timer dispara igual y
  fuerza `navigate("/")` desde un componente desmontado. Guardar el id del
  timeout en un ref y limpiarlo en el cleanup del efecto de montaje.

#### IN-03 — `recomendacion_id` inexistente produce 500 en vez de 422
- **Archivo:** `backend/app/services/decisiones.py:131-145`
- **Detalle:** el servicio valida la existencia de personas pero no de la
  recomendación; un `recomendacion_id` inexistente (solo posible vía API
  directa — la UI manda ids del catálogo) llega al `commit` como
  IntegrityError no reconocido y se relanza → 500. Validar existencia
  (patrón de `_validar_personas`) daría un 422 operable.

#### IN-04 — Historial muestra "Decisión del catálogo" en lugar del título de la recomendación
- **Archivo:** `frontend/src/pages/Evento.tsx:296-301` · `backend/app/schemas/decisiones.py:64-79`
- **Detalle:** `DecisionDTO` no trae `recomendacion_titulo`; el `<li>` del
  historial cae al placeholder genérico para decisiones tomadas del catálogo.
  El servicio ya tiene cargado `RecomendacionCatalogo` en otras consultas —
  añadir el título al DTO (JOIN) cerraría la brecha de trazabilidad del
  historial.

#### IN-05 — Ids de Tooltip duplicados en los chips del tablero
- **Archivo:** `frontend/src/components/ChipDecision.tsx:38`
- **Detalle:** `<Tooltip id={`tooltip-chip-${estado ?? "sin"}`}>` genera el
  mismo id (`tooltip-chip-sin`, `tooltip-chip-decidida`…) para las ~25 filas
  de la página — HTML inválido (ids duplicados) con riesgo menor para
  lectores de pantalla. Incluir `eventoId` en el id.

#### IN-06 — Copys visibles con valor crudo de enum y ternario redundante
- **Archivos:** `frontend/src/pages/Evento.tsx:236-238` (franja) · `frontend/src/pages/Decisiones.tsx:104-108`
- **Detalle:** (a) el encabezado y la pill "según patrón" muestran la franja
  cruda del backend (`manana`, sin acento) — regla del proyecto de español
  correcto en UI (D-14): mapear a "Mañana/Tarde/Noche" (el backend ya sirve
  `RANGOS_FRANJA` para el chip crítico; un `ETIQUETAS_FRANJA` equivalente lo
  resolvería sin formato libre en el cliente). (b) En `Decisiones.tsx` el
  ternario de `e instanceof ErrorApi` tiene las dos ramas idénticas — dejar
  una sola cadena.

## Verificaciones positivas (sin hallazgo)

- **Append-only real:** sin rutas de update/delete para decisiones
  (`routers/decisiones.py` — solo POST/GET); constraint
  `uq_decision_evento_version` + índice en `models/decision.py:41-45`.
- **C-3 cerradura compartida:** `registrar_decision` toma
  `cerradura_ingesta` (RLock del proceso) y la guardia `_guardar_decisiones`
  corre dentro de la misma cerradura en `purgar`/`recargar` — la carrera
  guardia↔registro está cerrada por construcción.
- **Purga segura:** borra solo `es_simulado=TRUE` y filas de fuente
  "simulado"; catálogos y decisiones sobreviven (probado en
  `test_ingesta.py`).
- **C-2 honesto:** `DecisionFilaDTO` y `DetalleEventoDTO` traen nombres,
  franja y fechas resueltos por JOIN en el backend; el cliente nunca deriva
  etiquetas ni fechas (`cliente.ts` espeja los contratos).
- **Chip sin N+1:** la decisión vigente llega embebida en `/api/prioridades`
  con subconsulta correlacionada + 2 LEFT JOINs, y el filtro
  `solo_sin_decision` se aplica a filas Y conteo (paginación honesta).
- **Path traversal cerrado en el SPA catch-all** (`main.py:118-123`):
  `resolve()` + `is_relative_to(_DIST)` + guard de prefijos api/media.
- **Sin XSS:** ningún `dangerouslySetInnerHTML`; React escapa todo el
  contenido servido.
- **Carreras de red controladas en Tablero/Decisiones** con
  `solicitudVigente` (falta solo en `Evento.tsx` — WR-02).

## Cobertura

| Área | Archivos | Profundidad |
|------|----------|-------------|
| Modelos + esquemas backend | 8 | Por archivo, con verificación cruzada de contratos |
| Servicios backend (decisión, ingesta, priorización, generador, seed) | 5 | Por archivo, trazas de concurrencia y SQL |
| Routers + main backend | 7 | Por archivo, códigos HTTP y errores de dominio |
| Frontend páginas + componentes + API | 15 | Por archivo, estados, carreras y a11y |
| Pruebas backend/frontend | 8 | Patrones y cobertura (suite verde: 89 + 63) |

**No revisado en esta pasada:** `docs/manuales/*.md` (contenido, no código),
`frontend/src/index.css` (solo clases referenciadas por los componentes),
archivos de configuración (tsconfig/vite — sin cambios de la fase).
