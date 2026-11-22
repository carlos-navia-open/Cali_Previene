---
name: sketch-findings-movial
description: Validated design decisions, CSS patterns, and visual direction from sketch experiments. Auto-loaded during UI implementation on Movial (Cali Previene).
---

<context>
## Project: Movial (Cali Previene)

Tablero institucional sobrio heredado del PMV: tinta azul `#0F2340` sobre fondo nube, con el **semáforo de severidad (rojo / naranja / amarillo) como único color portador de significado**. Ajuste de la usuaria: *"no muy fría; jerarquía visual sin contaminar la vista"* — calidez por neutrales suaves, sombras amables y jerarquía tipográfica (Space Grotesk para cifras titulares). Lenguaje no técnico ("casi-accidente", PET en segundos con coma decimal, se descartó el término "KPI"). El PET es la cifra titular que manda; el funcionario entra y ve lo importante sin clics previos.

Reference points: `Idea/Context/Panel de Decision - PMV interactivo.html` (referencia visual, no su código), `frontend/src/index.css` (paleta integrada a Bootstrap 5, D-19), `Idea/Context/ALCANCE_PANEL_DECISION.md`.

Sketch sessions wrapped: 2026-11-18, 2026-11-21
</context>

<design_direction>
## Overall Direction

- **Paleta:** tinta `#0F2340` (texto/encabezados), fondo `#F4F6F9`, superficie blanca, bordes `#DFE5EE`. Semáforo de severidad: rojo `#C7402F` (crítico < 1 s), naranja `#C2571A` (alto 1–3 s), amarillo oscurecido `#9A7B0A` (moderado 3–5 s, contraste AA). Teal `#146356` como color de acción primaria. Color SOLO donde significa severidad o acción — el resto en grises institucionales.
- **Tipografía:** Space Grotesk para cifras titulares y títulos, Inter para texto, IBM Plex Mono para IDs y datos técnicos.
- **Formas:** radios suaves (6/10/14 px), sombras amables de doble capa, foco visible azul `#1A73E8` en todos los controles.
- **Layout:** tabla densa ganadora (no tarjetas grandes ni lista híbrida); KPIs como fila de tarjetas arriba; explicación en panel centrado sobre máscara.
- **Interacción:** tooltips educativos en TODOS los encabezados de tabla, ayudas de clic en 3 niveles (coach-mark + flecha + texto), fijar con ★ persistente en localStorage, PET siempre con coma decimal.
</design_direction>

<findings_index>
## Design Areas

| Area | Reference | Key Decision |
|------|-----------|--------------|
| Lista y tarjeta | references/001-lista-y-tarjeta.md | Tabla densa estilo PMV con mini-frase de criterio siempre visible y tooltips educativos |
| Explicación de la prioridad | references/002-explicacion-prioridad.md | Máscara de pantalla + panel centrado con explicación completa + video, sin scroll |
| KPIs y encabezado | references/003-kpis-encabezado.md | Fila de tarjetas "Resumen de indicadores del mes" (sin el término KPI) |
| Pantalla del evento y entrada al flujo | references/004-detalle-decision.md | Pantalla dedicada /evento/:id; el panel de Fase 2 queda como vista rápida + botón "Decidir este caso" |
| Estados de decisión en tablero | references/005-chip-decision-tablero.md | Pill "✓ Decidida / ✕ Anulada / ○ Sin decisión" junto a la intersección, sin columnas nuevas; enum de estados etiquetado Fase 3/Fase 4 |
| Causa probable y recomendaciones | references/006-selector-causa.md | Chips: causa sugerida resaltada + palabra "Sugerida" en el mismo chip; al cambiar la causa las recomendaciones cambian solas; un solo elemento marcado |
| Transversales | references/000-transversales.md | Tooltips en encabezados, ayudas de clic 1+2+3, Fijar última columna, estado vacío |

## Theme

The winning theme file is at `sources/themes/default.css`.

## Source Files

Original sketch HTML files are preserved in `sources/` for complete reference.
</findings_index>

<metadata>
## Processed Sketches

- 001-lista-y-tarjeta
- 002-explicacion-prioridad (incluye 002b ayudas-clic)
- 003-kpis-encabezado
- 004-detalle-decision
- 005-chip-decision-tablero
- 006-selector-causa
</metadata>
