---
status: diagnosed
phase: 03-flujo-del-usuario-video-recomendaciones-y-decisi-n
source: [03-01-SUMMARY.md, 03-02-SUMMARY.md, 03-03-SUMMARY.md, 03-04-SUMMARY.md, 03-05-SUMMARY.md]
started: 2026-11-23T21:30:00-05:00
updated: 2026-11-24T20:45:00-05:00
---

## Current Test
<!-- OVERWRITE each test - shows where we are -->

[testing complete]

## Tests

### 1. Registrar una decisión (flujo completo)
expected: Confirmación visible "Decisión registrada ✓", regreso automático al tablero y chip con resumen · v1 en la fila del evento.
result: issue
reported: "1) Tuve que hacer scroll para buscar el botón DECIDIR ESTE CASO — todo debería caber en pantalla sin scroll. 2) ¿El video debería haberse reproducido? No pasó. 3) Al elegir Responsable de la ejecución o Decisión registrada por, las sugerencias salen por fuera de la pantalla. 4) [captura] 'No se pudo registrar la decisión. Compruebe su conexión e inténtelo de nuevo.' — no me deja seguir."
severity: blocker

### 2. Reproducción real del clip con velocidades
expected: El clip de demostración se reproduce; al pulsar 0,5× y 0,25× el video se nota más lento y el botón activo queda marcado.
result: issue
reported: "El botón ▶ no está activo para poder pulsarlo."
severity: major
root_cause: "El archivo webm (VP9/Opus, íntegro según ffmpeg y servido con video/webm + rangos OK) no abre en el demuxer del Chromium 158 de la sesión de prueba (DEMUXER_ERROR_COULD_NOT_OPEN); falla igual con los originales de Wikimedia → incompatibilidad navegador/archivo, no del código. Los .ogv (Theora) abren pero sin imagen (0×0)."

### 3. Chip de decisión en el tablero (D-16)
expected: Celda Intersección muestra chip "icono + palabra" (○ Sin decisión / ✓ Decidida / ✕ Anulada) con sub-línea resumen · v{n} cuando hay decisión; leyenda al pie; sin columnas nuevas.
result: pass
reported: "Todas aparecen con el chip sin decisión, incluso la Calle 25 con Avenida 2N y la Carrera 56 con Calle 9."
notas: "CORRECTO dado el estado actual: (a) la decisión de Calle 25 - Avenida 2N (EV-2026-9387) nunca se registró porque el registro falla (bloqueante de la prueba 1) — ese evento SÍ debe mostrar 'Sin decisión'; (b) los 2 casos con decisión del escenario demo (Carrera 56 - Calle 9) están en la posición ~804 de su lista filtrada (PET 3,3 s, banda moderada) — en la página ~33 del tablero filtrando por esa intersección, no en la página 1. El chip con decisión SÍ se renderiza: se verificó en la sesión automatizada inicial ('✕ Anulada — versión 2' con sub-línea · v2 en la fila 1, y '● En curso' del caso demo). Leyenda al pie y sin columnas nuevas: confirmadas."

### 4. Filtro rápido "Solo sin decisión" (D-17)
expected: El botón queda marcado, la tabla oculta las filas con decisión y el conteo "Mostrando…" refleja el filtro (paginación honesta).
result: pass
reported: "Con el botón marcado aparece 'Mostrando 1–25 de 3.081' — el mismo mensaje que sin marcar."
notas: "La diferencia es de 1 evento y es sutil a la vista: sin filtro 3.082 → con filtro 3.081 (verificado en API y navegador en esta sesión, y confirmado por la usuaria: 'lo marqué abajo apareció 1-25 de 3081, al desmarcarlo pasó a 3082'). Es correcto: solo 1 evento de octubre tiene decisión (el caso demo; el otro está en febrero). El botón marca/desmarca bien (aria-pressed) y el conteo responde al filtro. La diferencia será más notoria cuando haya muchas decisiones registradas."

### 5. Entrada al flujo "Decidir este caso" (D-01)
expected: El panel de explicación conserva todo su contenido y añade al pie "¿Listo para decidir?" con el botón que lleva a la pantalla dedicada del evento.
result: pass
reported: "Sí cumple, solo que sigue siendo necesario hacer scroll para poder llegar al botón de decidir este caso."
notas: "Funcionalidad correcta: panel intacto + pie con botón + navegación a /evento/:id. La visibilidad del botón sin scroll ya está registrada como gap propio de la prueba 1 (hallazgo 1)."

### 6. Pantalla dedicada: encabezado y estructura (D-02, sketch 004)
expected: Migas "Tablero / Detalle del evento", encabezado bloqueado (ID mono, intersección, fecha · hora · franja · actores, pill "según patrón"), PET titular con coma decimal, marca DATOS SIMULADOS, secciones numeradas 1-2-3.
result: pass
reported: "Listo ya verifiqué."
notas: "Confirmado por la usuaria tras volver a la pantalla del evento (la primera pasada la confundió el volver al tablero a mitad de la verificación)."

### 7. Reproductor: velocidades y avisos (D-02/D-03)
expected: Video embebido con rótulo "CLIP DE DEMOSTRACIÓN — no corresponde al evento real", controles 1×/0,5×/0,25× (activo marcado) y nota de los ~10 segundos previos.
result: pass

### 8. Chips de causa con "Sugerida" (D-11)
expected: Los 8 chips del catálogo; UNO solo marcado con tag "Sugerida" y línea "El sistema sugiere… — ya está marcada"; al elegir otra causa se re-consultan sus recomendaciones.
result: pass

### 9. Tarjetas de recomendación REC-02 sin prellenado (D-10)
expected: Tarjetas completas (riesgo que ataca, responsable típico, plazo, prerrequisitos, apoyo externo) con botón "Elegir esta recomendación"; el formulario NO llega prellenado.
result: pass

### 10. Historial de versiones y anulación (D-07/D-08, C-1)
expected: Bloque "Historial de decisiones" lista v1, v2… con estado y fecha; "Anular decisión" pide confirmación y crea versión nueva Anulada que hereda contenido y responsables (nunca borra).
result: issue
reported: "No aparece el botón anular."
severity: major
root_cause: "En Evento.tsx el botón 'Anular decisión' solo se renderiza si vigente.estado === 'decidida'. Desde la Enmienda D-05 (Fase 4) las decisiones nuevas nacen 'en_curso', así que el botón NUNCA aparece para decisiones registradas — condición desactualizada frente al contrato C-1 y al manual. El historial y el bloque 'Decisión vigente' SÍ se muestran correctamente (v1 — Caso de demostración — En curso, verificado en pantalla)."

### 11. Pantalla Decisiones con datos resueltos (D-15, C-2)
expected: Tabla con evento (intersección + fecha), decisión · versión, responsable, registrada por, fecha de registro y estado — nombres y fechas ya resueltos; filtros por responsable/estado/intersección; paginación "Mostrando 1–N de M".
result: pass
reported: "En Ver navega al evento, pero sería bueno que muestre no solo la decisión sino a cargo de quién está."
notas: "Navegación Ver → /evento/:id confirmada. Mejora solicitada registrada como gap menor (test 11)."

### 12. Purga segura con decisiones (409)
expected: Intentar purgar/recargar con decisiones registradas responde 409 con mensaje en español y NO borra nada; la memoria de decisión queda intacta.
result: pass
reported: "Este es el mensaje [captura]: 'Hay decisiones registradas sobre eventos de demostración. Gestione o anule esas decisiones antes de purgar, o la memoria de decisión quedaría huérfana.'"
notas: "Mensaje 409 claro en español, visible en Administración; datos intactos tras el rechazo."

### 13. Arranque en frío (smoke test)
expected: Partiendo de la base de datos vacía, el servidor arranca, crea el esquema, siembra el catálogo (8 causas, 4 personas) y tras cargar los datos demo el tablero responde con datos vivos.
result: issue
reported: "Hallado por el agente durante la ejecución guiada: tras el arranque en frío y la carga demo, el tablero se queda en 'Cargando eventos…' más de 15 s."
severity: blocker
root_cause: "Rendimiento: la subconsulta correlacionada de recurrencia crítica vive en el ORDER BY — SQLite la evalúa por CADA fila del mes (3.082) antes de aplicar el LIMIT de 25. Medido: servicio completo 11,6 s (tablero colgado >15 s para el usuario); sin límite de mes 18 s sobre 23.971 filas. Fix VERIFICADO en esta sesión: reemplazar la subconsulta correlacionada por un LEFT JOIN a una subconsulta AGRUPADA por intersección (GROUP BY interseccion_id) — 0,03 s para las mismas 25 filas y el mismo resultado (id 9387, rec 100). Sin índice compuesto (interseccion_id, banda, fecha_hora) que ayude a la variante correlacionada. El arranque en sí (esquema + seed 8 causas/4 personas + carga demo) funciona bien."

### 14. Manuales actualizados
expected: consulta.md con "Decidir un caso", "Historial y anulación" y "Consultar las decisiones"; administracion.md con "Purga con decisiones registradas".
result: pass

## Gaps

- truth: "Pulsar 'Registrar decisión' muestra 'Decisión registrada ✓' y regresa al tablero con el chip · v1"
  status: resolved
  resolved_by: debug-registro-decision-falla
  resolved_at: 2026-11-24
  reason: "User reported: error 'No se pudo registrar la decisión. Compruebe su conexión e inténtelo de nuevo.' — no deja seguir"
  severity: blocker
  test: 1
  root_cause: "Doble: (1) defecto de código — el catch de Evento.tsx enmascaraba el detail operable del backend detrás del mensaje de conexión; (2) el fallo puntual no es reproducible: el POST con el payload exacto del formulario responde 201 en vivo (disparador probable: backend saturado en el arranque en frío del test 13). Sesión completa: .planning/debug/registro-decision-falla.md"
  artifacts: ["frontend/src/pages/Evento.tsx", "frontend/src/pages/Evento.test.tsx"]
  missing: []
  debug_session: "registro-decision-falla"
- truth: "El botón 'Decidir este caso' del panel es visible sin scroll"
  status: resolved
  resolved_by: quick-fixes-uat-fase-3
  resolved_at: 2026-11-24
  reason: "User reported: tuvo que hacer scroll para buscar el botón DECIDIR ESTE CASO — todo debería caber en pantalla"
  severity: major
  test: 1
  root_cause: "El rediseño G-02-16 (video arriba, 280px, dl en columna) hacía el panel más alto que 92vh — el pie con el botón quedaba dentro del scroll interno. Fix aplicado: panel vuelve a 2 columnas (video 200px | texto), dl compacto en grilla de 2 columnas y pie ajustado. Verificado en vivo: panel 415px, cabe en viewport 674px SIN scroll interno (exceso 0) y el botón queda dentro del panel."
  artifacts: ["frontend/src/components/PanelExplicacion.tsx", "frontend/src/index.css"]
  missing: []
  debug_session: ""
- truth: "El video del evento se reproduce para el usuario"
  status: resolved
  resolved_by: quick-fixes-uat-fase-3
  resolved_at: 2026-11-24
  reason: "User reported: el video debería haberse reproducido y no pasó (evento EV-2026-9387, Calle 25 - Avenida 2N)"
  severity: major
  test: 1
  root_cause: "Misma causa del test 2: el demuxer del Chromium no abre los contenedores de Wikimedia. Fix aplicado: los 5 clips transcodificados a .mp4 H.264/AAC y video_url actualizada — el evento 9387 carga el mp4 con imagen (854×480, readyState 4)."
  artifacts: ["backend/static/clips", "backend/app/services/generador.py"]
  missing: []
  debug_session: ""
- truth: "Las sugerencias del catálogo de personas se ven dentro de la pantalla"
  status: resolved
  resolved_by: quick-fixes-uat-fase-3
  resolved_at: 2026-11-24
  reason: "User reported: al elegir Responsable de la ejecución o Decisión registrada por, las sugerencias salen por fuera de la pantalla"
  severity: major
  test: 1
  root_cause: "El datalist nativo no reposiciona su popup: cerca del final del documento las sugerencias se abren fuera de pantalla, y permitía texto libre que WR-05 luego rechazaba. Fix aplicado: datalists reemplazados por <select> nativos (catálogo siempre visible, valor siempre válido) — enmienda el mecanismo de D-09 conservando su intención (sin login, ADR-0002). Verificado en vivo: 3 opciones por select, cargan bien."
  artifacts: ["frontend/src/components/FormularioDecision.tsx", "frontend/src/index.css", "frontend/src/pages/Evento.test.tsx"]
  missing: []
  debug_session: ""
- truth: "El clip de demostración se reproduce con velocidades 1×/0,5×/0,25×"
  status: resolved
  resolved_by: quick-fixes-uat-fase-3
  resolved_at: 2026-11-24
  reason: "User reported: el botón ▶ no está activo para poder pulsarlo"
  severity: major
  test: 2
  root_cause: "Demuxer del Chromium de la sesión no abre NINGÚN contenedor de Wikimedia: webm VP9/Opus ni webm VP8/Vorbis (DEMUXER_ERROR_COULD_OPEN, code 4) y los .ogv Theora abren sin pistas de video (0×0) — verificado con canPlayType y reproducción real en el navegador de la sesión. Fix aplicado: los 5 clips transcodificados a .mp4 H.264/AAC (ffmpeg libx264 crf 23, scale 480p, faststart), video_url de la BD demo actualizada (17.857 webm + 6.114 ogv), _EXTENSIONES_CLIP prefiere .mp4 y acreditación actualizada en docs/operacion/clips.md. Verificado en vivo: los 4 mp4 cargan metadata con imagen (854×480)."
  artifacts: ["backend/static/clips", "backend/app/services/generador.py", "docs/operacion/clips.md"]
  missing: []
  debug_session: ""
- truth: "El botón 'Anular decisión' está disponible para anular la decisión vigente"
  status: resolved
  resolved_by: quick-fixes-uat-fase-3
  resolved_at: 2026-11-24
  reason: "User reported: no aparece el botón anular (evento 23734, decisión v1 En curso)"
  severity: major
  test: 10
  root_cause: "Evento.tsx renderiza el botón solo cuando vigente.estado === 'decidida'; con la Enmienda D-05 las decisiones nacen 'en_curso' y el botón nunca aparece. Fix aplicado: la condición ahora cubre cualquier estado vigente no anulado (C-1); el backend rechaza con 409 operable los estados no anulables."
  artifacts: ["frontend/src/pages/Evento.tsx"]
  missing: []
  debug_session: ""
- truth: "El bloque 'Decisión vigente' e historial muestran a cargo de quién está el caso (responsable de ejecución)"
  status: resolved
  resolved_by: quick-fixes-uat-fase-3
  resolved_at: 2026-11-24
  reason: "User reported: sería bueno que muestre no solo la decisión sino a cargo de quién está"
  severity: minor
  test: 11
  root_cause: "DecisionDTO no exponía responsable_nombre. Fix aplicado: el DTO trae responsable_nombre (opcional) resuelto en el backend (POST de decisiones + historial del detalle con UNA consulta de personas, C-2) y el front lo muestra en 'Decisión vigente' (A cargo de:) y en cada línea del historial."
  artifacts: ["backend/app/schemas/decisiones.py", "backend/app/routers/decisiones.py", "backend/app/services/priorizacion.py", "frontend/src/pages/Evento.tsx", "frontend/src/api/cliente.ts"]
  missing: []
  debug_session: ""
- truth: "El tablero responde con datos vivos en segundos tras el arranque en frío y la carga demo"
  status: resolved
  resolved_by: quick-tablero-recurrencia-lenta
  resolved_at: 2026-11-24
  reason: "Hallado por el agente: tras el arranque en frío + carga demo, /api/prioridades tarda 12 s y el tablero se queda en 'Cargando eventos…'"
  severity: blocker
  test: 13
  root_cause: "Subconsulta correlacionada de recurrencia crítica en el ORDER BY: SQLite la evalúa por cada fila del mes (3.082) antes del LIMIT 25 (medido: 11,6 s). Fix aplicado y verificado: LEFT JOIN a subconsulta agrupada por intersección — 66 ms in-proceso, 39-52 ms en vivo, mismo ranking. Registro: .planning/quick/20261124-tablero-recurrencia-lenta/. NOTA: el servidor en :8000 corre sin --reload — reiniciarlo para cargar el fix."
  artifacts: ["backend/app/services/priorizacion.py"]
  missing: []
  debug_session: ""

## Summary

total: 14
passed: 10
issues: 3
pending: 0
skipped: 0
blocked: 0

## Fixes aplicados tras la UAT (2026-11-24, sesión de debug + quick tasks)

- **Test 1 (bloqueante, registro de decisión):** defecto de observabilidad corregido en `Evento.tsx` — el detail operable del backend reemplaza al mensaje genérico de conexión (fallo de red real conserva el mensaje de conexión). El fallo reportado no es reproducible (POST 201 en vivo); diagnóstico completo en `.planning/debug/registro-decision-falla.md`. Pruebas 11b/11c nuevas.
- **Test 1/2 (video):** los 5 clips transcodificados a `.mp4` H.264/AAC (universales); `video_url` de la BD demo actualizada; `generador.py` prefiere `.mp4`; acreditación actualizada en `docs/operacion/clips.md`. Verificado en vivo: metadata con imagen en los 4 clips probados.
- **Test 10 (mayor):** botón "Anular decisión" visible para cualquier vigente no anulada (C-1) — ya no solo `decidida`.
- **Test 11 (minor):** "A cargo de: {responsable}" en Decisión vigente e historial — `responsable_nombre` resuelto en el backend (C-2).
- **Test 13 (bloqueante):** recurrencia por JOIN agrupado — 11,6 s → 0,04-0,07 s. Quick task registrado en STATE.md.
- **Bug adicional hallado durante los fixes:** la recurrencia del DETALLE del evento devolvía 10.917.765 (producto cruzado: subconsulta correlacionada evaluada sin FROM externo). Corregido — 696, coherente con el tablero (100 en octubre).
- **Suites:** frontend 90/90 · backend test_priorizacion+test_recomendaciones 48/48 · test_decisiones+test_priorizacion 40/40.
- **Segunda tanda de fixes de UI (test 1, hallazgos 1 y 3):** (a) panel de explicación compacto — 2 columnas (video 200px | texto), dl en grilla de 2 columnas, pie ajustado: verificado en vivo, panel 415px cabe en viewport 674px SIN scroll interno y el botón "Decidir este caso" queda visible; (b) datalists de personas reemplazados por `<select>` nativos — las sugerencias SIEMPRE se ven dentro de la pantalla y el valor siempre es válido (enmienda el mecanismo de D-09, conserva su intención); pruebas actualizadas a selectOptions.
- **Pendiente de re-verificación humana (usuaria):** tests 1, 2, 10 y 13 — con el backend reiniciado (corre sin --reload).
