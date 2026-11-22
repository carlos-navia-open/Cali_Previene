---
status: complete
phase: 02-motor-de-priorizaci-n-y-tablero
source: [02-01-SUMMARY.md, 02-02-SUMMARY.md, 02-03-SUMMARY.md, 02-04-SUMMARY.md]
started: 2026-11-21T00:02:59.109Z
updated: 2026-11-21T12:58:45.280Z
---

## Current Test

[testing complete]

## Tests

### 1. GET /api/prioridades ordena por la cascada (motocicleta primero, PET asc, recurrencia desc, id asc) con paginación estable
expected: GET /api/prioridades ordena por la cascada (motocicleta primero, PET asc, recurrencia desc, id asc) con paginación estable
result: pass
source: automated
coverage_id: 02-01-D1

### 2. Explicación auditable por prioridad (fuente institucional, periodo, criterio llano, marca simulada, limitaciones) sin confianza calculada
expected: Explicación auditable por prioridad (fuente institucional, periodo, criterio llano, marca simulada, limitaciones) sin confianza calculada
result: pass
source: automated
coverage_id: 02-01-D2

### 3. La ruta / renderiza la prioridad recibida de la API con su criterio; estados de carga, vacío (D-08) y error con reintento
expected: La ruta / renderiza la prioridad recibida de la API con su criterio; estados de carga, vacío (D-08) y error con reintento
result: pass
source: automated
coverage_id: 02-01-D3

### 4. /api/eventos conserva intacto su contrato cronológico (shape, orden, paginación) tras la llegada del motor
expected: /api/eventos conserva intacto su contrato cronológico (shape, orden, paginación) tras la llegada del motor
result: pass
source: automated
coverage_id: 02-01-D4

### 5. /api/periodos devuelve solo meses con datos en orden descendente; el tablero inicializa el más reciente
expected: /api/periodos devuelve solo meses con datos en orden descendente; el tablero inicializa el más reciente
result: pass
source: automated
coverage_id: 02-02-D1

### 6. Intersección, actor y franja filtran la lista manteniendo la cascada; mes semiabierto y noche cruzando medianoche probados por ambos lados del límite
expected: Intersección, actor y franja filtran la lista manteniendo la cascada; mes semiabierto y noche cruzando medianoche probados por ambos lados del límite
result: pass
source: automated
coverage_id: 02-02-D2

### 7. Los 4 indicadores + franja crítica se calculan server-side con los mismos filtros; sin datos → null
expected: Los 4 indicadores + franja crítica se calculan server-side con los mismos filtros; sin datos → null
result: pass
source: automated
coverage_id: 02-02-D3

### 8. IndicadoresMes muestra los títulos contractuales y el chip de franja como texto (sin gráficas)
expected: IndicadoresMes muestra los títulos contractuales y el chip de franja como texto (sin gráficas)
result: pass
source: automated
coverage_id: 02-02-D4

### 9. Clic o Enter en el evento abre el modal centrado con fuente, mes, criterio, recurrencia, limitaciones y marca Datos simulados según es_simulado
expected: Clic o Enter en el evento abre el modal centrado con fuente, mes, criterio, recurrencia, limitaciones y marca Datos simulados según es_simulado
result: pass
source: automated
coverage_id: 02-03-D1

### 10. Cierre triple (Esc / ✕ / backdrop) funciona y el foco vuelve a la fila activadora
expected: Cierre triple (Esc / ✕ / backdrop) funciona y el foco vuelve a la fila activadora
result: pass
source: automated
coverage_id: 02-03-D2

### 11. Video con URL muestra player con marca CLIP DE DEMOSTRACIÓN; null muestra 'Video no disponible para este evento'
expected: Video con URL muestra player con marca CLIP DE DEMOSTRACIÓN; null muestra 'Video no disponible para este evento'
result: pass
source: automated
coverage_id: 02-03-D3

### 12. Fijar intersección persiste IDs en localStorage, limita la consulta y alterna etiquetas accesibles; sobrevive entre visitas
expected: Fijar intersección persiste IDs en localStorage, limita la consulta y alterna etiquetas accesibles; sobrevive entre visitas
result: pass
source: automated
coverage_id: 02-03-D4

### 13. Coach-mark de primera visita con Entendido; storage corrupto/denegado degrada sin excepción en ambas claves
expected: Coach-mark de primera visita con Entendido; storage corrupto/denegado degrada sin excepción en ambas claves
result: pass
source: automated
coverage_id: 02-03-D5

### 14. Estados diferenciados (carga, error, BD vacía, filtro sin resultados, un solo evento) con copy y acciones contractuales; nombre largo íntegro
expected: Estados diferenciados (carga, error, BD vacía, filtro sin resultados, un solo evento) con copy y acciones contractuales; nombre largo íntegro
result: pass
source: automated
coverage_id: 02-03-D6

### 15. Manual del funcionario completo (consulta.md) con bandas abiertas, fuente institucional y sin términos prohibidos
expected: Manual del funcionario completo (consulta.md) con bandas abiertas, fuente institucional y sin términos prohibidos
result: pass
source: automated
coverage_id: 02-03-D7

### 16. Jerarquía visual de PET y tabla en navegador real
expected: Abrir la ruta / en el navegador (escritorio): la tabla presenta la jerarquía de PET (críticos primero), es desplazable, y el nombre largo "Carrera 56 - Calle 9" se ve íntegro en tabla e indicador.
result: issue
reported: "primero el video puede ir centrado y debajo el texto porque si notas debajo del video esta desperdiciado. Adicional me parece que desperdiciamos informacion mostrando en cada caso la fuente y limitaciones, si ya esta la fecha el periodo sobre no crees? en criterio dejar solo el actor vial y el indicador PET, EN recurrencia dejar solo el numero de casi accidentes en esa interseccion, sin decir interseccion porque ya arriba dice"
severity: minor
retest: pass
retest_note: "G-02-16 cerrado por 02-04-PLAN — la usuaria confirma el panel rediseñado (video arriba, texto reducido, aviso de página)"

### 17. Verificación visual del layout (encabezado con selector teal, grid 4/2×2 de tarjetas, chip) en navegador real
expected: En la ruta /, el encabezado muestra el selector de mes teal, las tarjetas de indicadores forman grid 4 (o 2×2) y el chip de franja crítica se lee como texto destacado.
result: pass

### 18. Verificación visual en navegador del modal y estados (jerarquía de PET, tabla desplazable, modal centrado sin scroll, copy bloqueado, nombre largo)
expected: Con navegador escritorio y viewport móvil: modal centrado sin scroll, copy bloqueado ("Datos simulados", bandas abiertas), tabla desplazable y nombre largo íntegro. Nota: los clips .ogv (Theora) NO se reproducen en Safari (Chrome/Edge/Firefox OK).
result: issue
reported: "1. toca hacer scroll porque es muy largo, pero fue lo que te dije anteriormente. 2. si. 3. si. 4. si"
severity: minor
retest: pass
retest_note: "G-02-18 cerrado por 02-04-PLAN — la usuaria confirma que el modal ya cabe sin scroll"

## Summary

total: 18
passed: 18
issues: 0
pending: 0
skipped: 0
blocked: 0

## Gaps

- gap_id: G-02-16
  truth: "Panel de explicación rediseñado: video centrado arriba y texto debajo (el espacio bajo el video no queda desperdiciado); sin fuente ni limitaciones repetidas por evento (el periodo ya está en la fila); criterio reducido a actor vial + PET; recurrencia mostrada como número de casi-accidentes sin repetir la palabra 'intersección'"
  status: resolved
  reason: "User reported: primero el video puede ir centrado y debajo el texto porque si notas debajo del video esta desperdiciado. Adicional me parece que desperdiciamos informacion mostrando en cada caso la fuente y limitaciones, si ya esta la fecha el periodo sobre no crees? en criterio dejar solo el actor vial y el indicador PET, EN recurrencia dejar solo el numero de casi accidentes en esa interseccion, sin decir interseccion porque ya arriba dice"
  severity: minor
  test: 16
  root_cause: "Enmienda de contrato, no defecto: el panel implementó fielmente el diseño vigente — 02-UI-SPEC.md líneas 222-223 (grid 210px+1fr, video a la izquierda; contenido = Fuente+Periodo+Criterio+Recurrencia+Limitaciones) y D-13 de 02-CONTEXT.md. El feedback de la usuaria enmienda ese contrato; el código lo sigue. Además el campo criterio del backend (priorizacion.py::_dto, f-string con sufijos '· {n} crítico(s) en la intersección · {periodo}') excede incluso el propio UI-SPEC (cuya mini-frase de línea 163 ya es solo 'actor · PET') y alimenta también la fila de la tabla."
  artifacts:
    - path: "frontend/src/index.css"
      issue: ".cp-panel-grid grid-template-columns: 210px 1fr (líneas 235-239; móvil 1 col solo <640px en 302-305) — espacio bajo el video sin altura fija"
    - path: "frontend/src/components/PanelExplicacion.tsx"
      issue: "<dl> con Fuente/Periodo/Criterio/Recurrencia/Limitaciones; recurrencia como oración literal '{n} casi-accidente(s) crítico(s) de esta intersección en el periodo'"
    - path: "backend/app/services/priorizacion.py"
      issue: "f-string de criterio en _dto() (~415-421) con sufijos verbosos; mismo campo alimenta TablaPrioridades.tsx:113"
    - path: ".planning/phases/02-motor-de-priorizaci-n-y-tablero/02-UI-SPEC.md"
      issue: "líneas 222-223 fijan grid y contenido del panel — contrato a enmendar"
    - path: ".planning/phases/02-motor-de-priorizaci-n-y-tablero/02-CONTEXT.md"
      issue: "D-13 'fuente + periodo + criterio + limitaciones' por evento — interpretación a enmendar (fuente/limitaciones a nivel de página)"
  missing:
    - "Enmendar UI-SPEC 222-223 y la interpretación de D-13 ANTES de tocar código"
    - "Panel en 1 columna con video centrado arriba (index.css .cp-panel-grid)"
    - "Quitar Fuente y Limitaciones del <dl>; recurrencia = solo número (recurrencia_critica: int ya es número en el DTO — solo render)"
    - "Acortar f-string de criterio a 'Prioritario: {actor} · PET {pet} s' (acorta también la fila de la tabla)"
    - "Reescribir aserciones en test_priorizacion.py::test_prioridad_simulada_expone_fuente_periodo_y_criterio y Tablero.test.tsx (mock prioridadBase + test del modal)"
  debug_session: .planning/debug/panel-explicacion-rediseño.md
  resolved_by: 02-04-PLAN.md
  resolved_at: 2026-11-21
- gap_id: G-02-18
  truth: "Modal de explicación compacto: cabe en pantalla sin scroll interno (hoy es muy largo)"
  status: resolved
  reason: "User reported: toca hacer scroll porque es muy largo, pero fue lo que te dije anteriormente (misma causa raíz que G-02-16: el rediseño del panel — video arriba centrado + texto reducido — debe resolver también la longitud del modal)"
  severity: minor
  test: 18
  root_cause: "Causa doble: (1) el UI-SPEC línea 221 exige max-height: 92vh en el modal y el CSS nunca lo implementó — .cp-panel solo fija width: min(680px, 94vw), sin max-height ni overflow, el modal crece sin límite; (2) contenido verboso compartido con G-02-16: 8-9 pares dt/dd + pill + nota de cierre en columna de ~426px útiles → cuerpo de ~500-700px que no cabe ni con max-height sin scroll interno. UI-SPEC 222 ya fijaba 'Debe caber SIN scroll (requisito de la usuaria)'; ninguna prueba automatizada afirma dimensiones o scroll."
  artifacts:
    - path: "frontend/src/index.css"
      issue: ".cp-panel (213-215) sin max-height: 92vh ni overflow exigidos por UI-SPEC 221"
    - path: "frontend/src/components/PanelExplicacion.tsx"
      issue: "lista completa de dt/dd es el driver de altura (el video solo ~118px)"
    - path: "backend/app/services/priorizacion.py"
      issue: "criterio largo contribuye al wrap"
  missing:
    - "Restaurar max-height: 92vh del spec + acotar .cp-panel-grid/cuerpo al rediseño"
    - "Resolver la longitud vía el rediseño G-02-16 (video arriba centrado + texto reducido) — misma intervención, no duplicar trabajo"
    - "Test ligero de red de seguridad sobre dimensiones/scroll (hoy no existe ninguno)"
  debug_session: .planning/debug/modal-explicacion-muy-largo.md
  resolved_by: 02-04-PLAN.md
  resolved_at: 2026-11-21
