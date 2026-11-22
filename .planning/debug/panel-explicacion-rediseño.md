---
status: diagnosed
trigger: "Panel de explicación rediseñado: video centrado arriba y texto debajo (el espacio bajo el video no queda desperdiciado); sin fuente ni limitaciones repetidas por evento (el periodo ya está en la fila); criterio reducido a actor vial + PET; recurrencia mostrada como número de casi-accidentes sin repetir la palabra 'intersección'."
created: 2026-11-20
updated: 2026-11-20
---

## Current Focus

hypothesis: (por confirmar) El layout y los campos del panel de explicación están fijados por PanelExplicacion.tsx (grilla video|texto), el CSS en index.css, el texto `criterio` construido en el backend (priorizacion.py) y los campos fuente/limitaciones/recurrencia_critica del PrioridadDTO; el rediseño requiere tocar esos 4 puntos más los tests y contratos (D-13/D-14, UI-SPEC) que los fijan.
test: Lectura de código y contratos — diagnóstico only (goal: find_root_cause_only), sin modificar implementación.
expecting: Evidencia exacta de regla CSS/clase, campos DTO, textos de criterio/recurrencia y tests que los afirman.
next_action: Leer archivos requeridos (02-UAT.md, STATE.md) y código del panel en paralelo.

## Symptoms

expected: Modal del panel de explicación con el video centrado en la parte superior, el texto debajo, sin secciones "Fuente" ni "Limitaciones" repetidas por evento, criterio que muestre solo actor vial + indicador PET, y recurrencia como número de casi-accidentes (sin la palabra "intersección" porque el encabezado del modal ya lo dice).
actual: "primero el video puede ir centrado y debajo el texto porque si notas debajo del video esta desperdiciado. Adicional me parece que desperdiciamos informacion mostrando en cada caso la fuente y limitaciones, si ya esta la fecha el periodo sobre no crees? en criterio dejar solo el actor vial y el indicador PET, EN recurrencia dejar solo el numero de casi accidentes en esa interseccion, sin decir interseccion porque ya arriba dice" (feedback de la usuaria durante UAT)
errors: None reported
reproduction: Test 16 in UAT
started: Discovered during UAT

## Eliminated

<!-- APPEND only -->

## Evidence

- timestamp: 2026-11-20
  checked: frontend/src/components/PanelExplicacion.tsx (completo)
  found: El modal renderiza `<div className="cp-panel-grid">` con dos hijos: `cp-panel-video` (izquierda) y `cp-panel-explicacion` (derecha). El `<dl>` muestra dt/dd: Intersección, Fecha y hora, Actores, **Fuente** (`prioridad.fuente`), **Periodo** (`prioridad.periodo`), **Criterio aplicado** (`prioridad.criterio`), **Recurrencia** (texto literal `"{n} casi-accidente(s) crítico(s) de esta intersección en el periodo"`) y **Limitaciones** (condicional). El docstring del componente cita explícitamente "grilla 210px + 1fr con video a la izquierda y explicación a la derecha".
  implication: Los 4 cambios pedidos (layout, quitar Fuente/Limitaciones, criterio corto, recurrencia sin "intersección") viven aquí + backend del criterio.

- timestamp: 2026-11-20
  checked: frontend/src/index.css líneas 213–305
  found: Regla exacta del layout: `.cp-panel-grid { display: grid; grid-template-columns: 210px 1fr; gap: 12px; }` (líneas 235–239). Ancho del panel: `.cp-panel { width: min(680px, 94vw); }` (213–215). Móvil: `@media (max-width: 639.98px) { .cp-panel-grid { grid-template-columns: 1fr; } }` (302–305) — en móvil ya es 1 columna, en escritorio no.
  implication: El "video centrado arriba, texto debajo" solo existe hoy en <640px; en escritorio hay que cambiar `grid-template-columns` a 1 columna (o reestructurar el markup) y centrar el video.

- timestamp: 2026-11-20
  checked: backend/app/schemas/api.py (PrioridadDTO) + frontend/src/api/cliente.ts (interface Prioridad)
  found: PrioridadDTO expone `fuente: str`, `periodo: str`, `criterio: str`, `limitaciones: str`, `recurrencia_critica: int` con comentario "Explicación auditable (PRIOR-02, D-13)". cliente.ts espeja los mismos campos (líneas 42–50).
  implication: El contrato DTO ya trae `recurrencia_critica` como número separado — mostrar solo el número NO exige quitar el campo; exige cambiar el render y (opcionalmente) el sufijo del criterio.

- timestamp: 2026-11-20
  checked: backend/app/services/priorizacion.py `_dto()` (líneas ~415–434)
  found: El texto `criterio` se construye en el BACKEND: `criterio = f"Prioritario: {actor_texto} · PET {pet_con_coma(pet)} s · {recurrencia_critica} crítico(s) en la intersección" + (f" · {periodo}" if periodo else "")`, con `actor_texto = "motociclista" if es_prioritario else "otro actor vial"`. Constantes relacionadas: `FUENTE_SIMULADA`, `LIMITACIONES_PILOTO` (líneas ~60–70).
  implication: "Criterio = actor + PET" exige editar la f-string del backend; el frontend solo muestra `p.criterio` tal cual. El mismo `criterio` también se pinta en la fila de la tabla (TablaPrioridades.tsx línea 113, mini-frase "SIEMPRE visible"), así que acortarlo beneficia ambas vistas. OJO: el ejemplo de mini-frase del UI-SPEC (línea 163) ya es exactamente "Prioritario: motociclista · PET 0,74 s" — el sufijo de recurrencia+periodo fue un exceso del backend sobre su propio spec.

- timestamp: 2026-11-20
  checked: Tests que afirman el comportamiento actual
  found: (1) `backend/tests/test_priorizacion.py::test_prioridad_simulada_expone_fuente_periodo_y_criterio` (líneas 259–283) afirma fuente institucional, periodo "noviembre 2026", "motociclista" y "0,74" en criterio; `test_evento_no_simulado_expone_fuente_de_bd_sin_marca` (286–307) afirma passthrough de fuente. (2) `frontend/src/pages/Tablero.test.tsx`: mock `prioridadBase` (líneas 7–31) trae criterio largo con sufijo; test "clic en el evento abre el modal con la explicación completa (D-13)" (~líneas 445–461) afirma la fuente visible, el periodo y el texto `/12 casi-accidente\(s\) crítico\(s\)/`. (3) `backend/tests/test_api.py` solo menciona los campos en un comentario (línea 155), sin aserciones de texto.
  implication: El cambio rompe ~2 tests backend (afirmaciones de fuente/criterio según D-13) y ~1 test frontend (afirmaciones del modal) — hay que reescribirlos junto con el contrato.

- timestamp: 2026-11-20
  checked: Contratos que fijan el diseño — 02-CONTEXT.md y 02-UI-SPEC.md
  found: **D-13** (02-CONTEXT.md línea 41): "PRIOR-02 se cumple con: fuente + periodo (mes) + criterio aplicado + mensaje 'Datos simulados' (+ limitaciones si aplica)". **02-UI-SPEC.md** línea 222: "Cuerpo en grid **210px + 1fr**: video a la izquierda; explicación a la derecha. Debe caber SIN scroll... En móvil (<640px): 1 columna". Línea 223: contenido = pill DATOS SIMULADOS + Fuente + Periodo + Criterio aplicado + Recurrencia ("3 evento(s) en el periodo") + Limitaciones. Línea 163: mini-frase de criterio = "Prioritario: motociclista · PET 0,74 s" (sin recurrencia ni periodo).
  implication: La causa raíz es CONTRACTUAL: el panel implementó fielmente el contrato vigente (UI-SPEC 222–223 + D-13); el feedback de la usuaria enmienda ese contrato. El gap G-02-18 (Test 18: "toca hacer scroll porque es muy largo") es consecuencia directa del mismo contenido verboso — misma causa raíz.

## Eliminated

- hypothesis: El video "desperdiciado" bajo el marco se debe a una altura fija del `<video>` o del marco en CSS.
  evidence: No hay altura fija: `.cp-video-marco video { width: 100%; display: block; }` — el espacio vacío bajo el video es la celda izquierda de la grilla `210px 1fr`, más alta que el video porque la columna derecha (texto) define la altura de la fila. Es el layout de 2 columnas en sí.
  timestamp: 2026-11-20



## Resolution

root_cause: No es un defecto de código sino una enmienda de contrato: el panel implementó fielmente el diseño fijado por 02-UI-SPEC.md (líneas 222–223: grid 210px+1fr video-izquierda/texto-derecha; contenido = Fuente + Periodo + Criterio + Recurrencia + Limitaciones) y D-13 ("fuente + periodo + criterio + limitaciones"). La usuaria enmienda ese contrato en UAT (G-02-16, y G-02-18 "modal muy largo" es consecuencia del mismo contenido verboso). Puntos exactos a tocar: (1) CSS `.cp-panel-grid` en frontend/src/index.css líneas 235–239 (`grid-template-columns: 210px 1fr`) + breakpoint móvil 302–305 + ancho `.cp-panel` 213–215; (2) markup del `<dl>` en frontend/src/components/PanelExplicacion.tsx (quitar dt/dd Fuente y Limitaciones; Recurrencia → solo número, sin "de esta intersección en el periodo"; reordenar video arriba centrado); (3) f-string de `criterio` en backend/app/services/priorizacion.py `_dto()` (~líneas 415–421) — dejar "Prioritario: {actor} · PET {pet} s" sin sufijos de recurrencia/periodo (esto también acorta la mini-frase de la fila en TablaPrioridades.tsx:113); (4) tests: test_priorizacion.py::test_prioridad_simulada_expone_fuente_periodo_y_criterio y Tablero.test.tsx (mock prioridadBase + test del modal D-13). El campo `recurrencia_critica: int` del DTO puede quedarse — ya es un número.
fix: n/a — goal find_root_cause_only
verification: n/a
files_changed: []

### Contractos a enmendar (para plan-phase --gaps)
- 02-UI-SPEC.md líneas 222–223 (layout del panel + contenido del panel) y línea 163 queda como está (ya coincide con el criterio reducido).
- 02-CONTEXT.md D-13: reinterpretar "fuente + periodo + limitaciones" — la fuente/periodo viven a nivel de página (selector de mes, título de lista, admin), no repetidos por evento; las limitaciones del piloto se dicen una vez (p. ej. marca DATOS SIMULADOS o coach-mark), no por evento.
- Nota: no confundir con la sección de la fila de tabla — la mini-frase de criterio de la fila (UI-SPEC 214/163) comparte el mismo campo `criterio` del backend; acortarlo es coherente con el spec original.

