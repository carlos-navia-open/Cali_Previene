---
status: diagnosed
trigger: "Modal de explicación compacto: cabe en pantalla sin scroll interno (hoy es muy largo). Reportado en Test 18 de UAT; usuaria lo vincula al rediseño del panel (G-02-16)."
created: 2026-11-20T00:00:00
updated: 2026-11-20T00:00:00
---

## Current Focus

bug_class: Bohrbug (determinista — el modal SIEMPRE mide lo mismo con los mismos datos; reproducido por lectura de código).
hypothesis: CONFIRMADA — el modal desborda por dos factores combinados: (1) el CSS nunca implementó el `max-height: 92vh` que el UI-SPEC línea 221 exige (`.cp-panel` solo fija width), y (2) el contenido es verboso (8–9 pares dt/dd con oraciones largas + pill + nota de cierre) — demasiado alto para caber aunque se aplicara max-height sin scroll interno.
test: Lectura de código (diagnóstico only) + grep de max-height/overflow en index.css + contraste con UI-SPEC 221–222.
expecting: hecho — ver Evidence.
next_action: Diagnóstico cerrado — causa raíz confirmada con evidencia (goal find_root_cause_only).

reasoning_checkpoint:
  hypothesis: "El modal mide más que el viewport porque (a) falta max-height en .cp-panel (desviación del UI-SPEC 221) y (b) el contenido de la columna de texto (8–9 dt/dd + pill + nota) es intrínsecamente más alto que 92vh en viewports comunes de escritorio"
  confirming_evidence:
    - "index.css: .cp-panel { width: min(680px, 94vw); } — sin max-height; único overflow en todo el bloque del panel es overflow:hidden del marco del video (línea 248)"
    - "UI-SPEC línea 221 fija max-height: 92vh — nunca implementado"
    - "PanelExplicacion.tsx: Modal.Body con dl de 8 dt/dd obligatorios + 1 condicional (Limitaciones), pill DATOS SIMULADOS y <p> de ayuda de cierre"
    - "UI-SPEC línea 222: 'Debe caber SIN scroll (requisito de la usuaria)' — el requisito existía y el contenido implementado lo viola"
  falsification_test: "Si existiera max-height: 92vh en .cp-panel, el modal nunca mediría más que el viewport (el desborde sería scroll interno, otra sintomatología). Se verificó por grep que no existe."
  fix_rationale: "Restaurar max-height del spec + reducir contenido (rediseño G-02-16) ataca la altura total: contenedor acotado + contenido que cabe dentro"
  blind_spots: "No se midió en navegador real (sin servidor corriendo); la estimación de altura es por conteo de filas de contenido, no por medición DOM"
  candidate_causes:
    - "code: .cp-panel sin max-height (index.css 213–215)"
    - "contract/content: contenido verboso del dl fijado por UI-SPEC 223 + f-string de criterio en backend (mismo factor que G-02-16)"
  and_gate: "SÍ — dos condiciones simultáneas: sin max-height el desborde es visible; con max-height pero contenido verboso habría scroll interno (también viola 'sin scroll'). Ambas deben resolverse."

known_pattern_candidate: "panel-explicacion-rediseño (G-02-16) — mismo contenido verboso documentado como causa; G-02-18 es la consecuencia vertical del mismo contenido"

## Symptoms

expected: El modal del panel de explicación se muestra centrado y su contenido cabe en la pantalla sin scroll (escritorio).
actual: "toca hacer scroll porque es muy largo" (Test 18 UAT; vinculada al issue G-02-16: rediseño video arriba centrado + texto reducido debe resolver la longitud).
errors: None reported
reproduction: Test 18 in UAT
started: Discovered during UAT

## Eliminated

## Evidence

- timestamp: 2026-11-20
  checked: frontend/src/index.css (grep max-height|overflow|92vh en todo el archivo + lectura líneas 200–310)
  found: `.cp-panel { width: min(680px, 94vw); }` (213–215) — SOLO width. NO hay `max-height` ni `overflow-y` en ninguna clase del panel (.cp-panel, .cp-panel-contenido, .cp-panel-grid). El único `overflow: hidden` del bloque es el del marco del video (línea 248). Bootstrap 5 pone `overflow-y: auto` en `.modal` (la capa), así que el desborde se percibe como scroll de la página/capa — exactamente lo que la usuaria reporta.
  implication: El requisito del UI-SPEC línea 221 — `max-height: 92vh` — NUNCA se implementó. Desviación directa spec→código.

- timestamp: 2026-11-20
  checked: frontend/src/components/PanelExplicacion.tsx (completo)
  found: Modal con `centered`, dialogClassName="cp-panel", contentClassName="cp-panel-contenido". El Modal.Body contiene: pill DATOS SIMULADOS (condicional) + `<dl>` con 8 pares dt/dd obligatorios (Intersección, Fecha y hora, Actores, Fuente, Periodo, Criterio aplicado, Recurrencia con la oración larga "N casi-accidente(s) crítico(s) de esta intersección en el periodo", y Limitaciones condicional — texto largo del piloto) + `<p>` de ayuda "Cierre con la ✕, la tecla Esc o haciendo clic sobre la capa.". Cada dt lleva margin-top: 8px + font 12px uppercase; dd a 1rem con valores que hacen wrap (criterio del backend con sufijos, recurrencia como oración).
  implication: La columna de texto sola suma ~8–10 filas de contenido → 500–700px+ de alto de cuerpo; sumado al header del modal supera 92vh en viewports de escritorio comunes (768–900px útiles). El video (210px ancho → ~118px alto 16:9) NO es el driver de altura en el layout horizontal actual; el driver es la lista dt/dd.

- timestamp: 2026-11-20
  checked: .planning/phases/02-motor-de-priorizaci-n-y-tablero/02-UI-SPEC.md líneas 47, 221–222
  found: Línea 221: "Dimensiones: `width: min(680px, 94vw)`, **`max-height: 92vh`**, radio 14 px...". Línea 222: "Cuerpo en grid 210px + 1fr... Debe caber **SIN scroll** (requisito de la usuaria). En móvil (<640px): 1 columna.". Línea 223 (vía debug hermano): contenido = pill + Fuente + Periodo + Criterio + Recurrencia + Limitaciones.
  implication: El spec ya fijaba dimensiones Y el requisito sin-scroll; la implementación omitió el max-height Y el contenido fijado por el propio spec (línea 223 + D-13) resulta más alto que 92vh — el contrato era internamente inconsistente con viewports comunes.

- timestamp: 2026-11-20
  checked: UAT 02-UAT.md líneas 115–143 (Test 18 + gaps)
  found: Test 18 expected "modal centrado sin scroll"; reported: "toca hacer scroll porque es muy largo, pero fue lo que te dije anteriormente". Gap G-02-18: "Modal de explicación compacto: cabe en pantalla sin scroll interno (hoy es muy largo)", reason lo vincula explícitamente a G-02-16 (misma causa raíz).
  implication: Confirmado que la usuaria trata ambos como un solo problema: el rediseño del panel (G-02-16) debe resolver también la longitud.

- timestamp: 2026-11-20
  checked: frontend/src/pages/Tablero.test.tsx y App.test.tsx (grep scroll|alto|caber|max-height)
  found: Ninguna prueba afirma dimensiones, max-height o ausencia de scroll del modal — solo coincidencias falsas ("banda: alto").
  implication: No hay red de seguridad automatizada para este requisito; cualquier fix debería añadir una (o al menos no romper tests existentes).

## Resolution

root_cause: Causa doble (AND-gate sí): (1) DESVIACIÓN DE IMPLEMENTACIÓN — el UI-SPEC (02-UI-SPEC.md línea 221) exige `max-height: 92vh` en el modal y el CSS nunca lo implementó: `.cp-panel` solo fija `width: min(680px, 94vw)` (frontend/src/index.css líneas 213–215, sin max-height ni overflow en el panel); por eso el modal crece sin límite y Bootstrap desplaza el scroll a la capa `.modal`. (2) CONTENIDO VERBOSO (compartido con G-02-16) — el cuerpo renderiza 8–9 pares dt/dd (Fuente, Periodo, Recurrencia como oración completa "N casi-accidente(s) crítico(s) de esta intersección en el periodo", Limitaciones largas), pill DATOS SIMULADOS y una nota de cierre, en la columna de texto de una grilla `210px + 1fr` — más alto que 92vh en viewports de escritorio comunes; incluso con max-height habría scroll interno, que el requisito "Debe caber SIN scroll" (UI-SPEC 222) prohíbe.
fix: n/a — goal find_root_cause_only
verification: n/a
files_changed: []

### Factores adicionales anotados
- Header del modal suma ~60–70px (título con 3 elementos + CloseButton) sobre el cuerpo.
- Breakpoint móvil (<640px) ya colapsa a 1 columna → en móvil el video apilado aumenta aún más la altura (el reporte es de escritorio, pero el rediseño debe medirse en ambos).
- El ancho 680px deja a la columna de texto ~426px útiles (680 − 210 − gap 12 − padding), lo que provoca wrap en criterio/recurrencia/limitaciones y multiplica filas.

### Pruebas/UI-SPEC que fijan dimensiones o scroll
- 02-UI-SPEC.md línea 221: `max-height: 92vh` (no implementado — este es el gap mecánico).
- 02-UI-SPEC.md línea 222: "Debe caber SIN scroll (requisito de la usuaria)" — requisito funcional del modal.
- Sin tests automatizados que afirmen dimensiones/scroll (verificado por grep en frontend/src).
