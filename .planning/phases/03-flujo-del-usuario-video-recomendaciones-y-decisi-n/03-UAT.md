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

## Summary

total: 14
passed: 0
issues: 0
pending: 14
skipped: 0
blocked: 0

## Gaps

- truth: "Pulsar 'Registrar decisión' muestra 'Decisión registrada ✓' y regresa al tablero con el chip · v1"
  status: failed
  reason: "User reported: error 'No se pudo registrar la decisión. Compruebe su conexión e inténtelo de nuevo.' — no deja seguir"
  severity: blocker
  test: 1
  root_cause: ""
  artifacts: []
  missing: []
  debug_session: ""
- truth: "El botón 'Decidir este caso' del panel es visible sin scroll"
  status: failed
  reason: "User reported: tuvo que hacer scroll para buscar el botón DECIDIR ESTE CASO — todo debería caber en pantalla"
  severity: major
  test: 1
  root_cause: ""
  artifacts: []
  missing: []
  debug_session: ""
- truth: "El video del evento se reproduce para el usuario"
  status: failed
  reason: "User reported: el video debería haberse reproducido y no pasó (evento EV-2026-9387, Calle 25 - Avenida 2N)"
  severity: major
  test: 1
  root_cause: ""
  artifacts: []
  missing: []
  debug_session: ""
- truth: "Las sugerencias del catálogo de personas se ven dentro de la pantalla"
  status: failed
  reason: "User reported: al elegir Responsable de la ejecución o Decisión registrada por, las sugerencias salen por fuera de la pantalla"
  severity: major
  test: 1
  root_cause: ""
  artifacts: []
  missing: []
  debug_session: ""
- truth: "El clip de demostración se reproduce con velocidades 1×/0,5×/0,25×"
  status: failed
  reason: "User reported: el botón ▶ no está activo para poder pulsarlo"
  severity: major
  test: 2
  root_cause: "Demuxer del Chromium 158 de la sesión no abre los webm VP9/Opus de Wikimedia (falla igual con los originales); ffmpeg valida los archivos como íntegros y el servidor sirve video/webm con rangos. Los .ogv Theora abren sin imagen (0×0). Fix previsto: transcodificar los webm a perfil compatible (p. ej. H.264/AAC mp4 u VP8) y actualizar video_url, o validar en el navegador real del usuario."
  artifacts: ["backend/static/clips/calle25-avenida2n.webm", "frontend/src/components/ReproductorEvidencia.tsx"]
  missing: []
  debug_session: ""
- truth: "El botón 'Anular decisión' está disponible para anular la decisión vigente"
  status: failed
  reason: "User reported: no aparece el botón anular (evento 23734, decisión v1 En curso)"
  severity: major
  test: 10
  root_cause: "Evento.tsx renderiza el botón solo cuando vigente.estado === 'decidida'; con la Enmienda D-05 las decisiones nacen 'en_curso' y el botón nunca aparece. La condición debe cubrir también 'en_curso' (y en general cualquier estado vigente no anulado, según C-1)."
  artifacts: ["frontend/src/pages/Evento.tsx"]
  missing: []
  debug_session: ""
- truth: "El bloque 'Decisión vigente' e historial muestran a cargo de quién está el caso (responsable de ejecución)"
  status: failed
  reason: "User reported: sería bueno que muestre no solo la decisión sino a cargo de quién está"
  severity: minor
  test: 11
  root_cause: "Mejora solicitada: DecisionDTO del detalle no expone responsable_nombre (solo responsable_id) y el front no lo renderiza. Requiere exponer el nombre en el DTO (JOIN/relationship ya disponible) y agregarlo al render de 'Decisión vigente' y de las líneas del historial."
  artifacts: ["backend/app/schemas/decisiones.py", "frontend/src/pages/Evento.tsx"]
  missing: []
  debug_session: ""
- truth: "El tablero responde con datos vivos en segundos tras el arranque en frío y la carga demo"
  status: failed
  reason: "Hallado por el agente: tras el arranque en frío + carga demo, /api/prioridades tarda 12 s y el tablero se queda en 'Cargando eventos…'"
  severity: blocker
  test: 13
  root_cause: "Subconsulta correlacionada de recurrencia crítica en el ORDER BY: SQLite la evalúa por cada fila del mes (3.082) antes del LIMIT 25 (medido: 11,6 s servicio; 18 s sin acotar mes). Fix verificado: LEFT JOIN a subconsulta agrupada por intersección — 0,03 s, mismo resultado."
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
