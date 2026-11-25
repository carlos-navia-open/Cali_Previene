---
name: sketch-findings-movial
description: Validated design decisions, CSS patterns, and visual direction from sketch experiments. Auto-loaded during UI implementation on Movial (Cali Previene).
---

<context>
## Project: Movial (Cali Previene)

Tablero institucional sobrio heredado del PMV: tinta azul `#0F2340` sobre fondo nube, con el **semáforo de severidad (rojo / naranja / amarillo) como único color portador de significado**. Ajuste de la usuaria: *"no muy fría; jerarquía visual sin contaminar la vista"* — calidez por neutrales suaves, sombras amables y jerarquía tipográfica (Space Grotesk para cifras titulares). Lenguaje no técnico ("casi-accidente", PET en segundos con coma decimal, se descartó el término "KPI"). El PET es la cifra titular que manda; el funcionario entra y ve lo importante sin clics previos.

Reference points: `Idea/Context/Panel de Decision - PMV interactivo.html` (referencia visual, no su código), `frontend/src/index.css` (paleta integrada a Bootstrap 5, D-19), `Idea/Context/ALCANCE_PANEL_DECISION.md`.

Sketch sessions wrapped: 2026-11-18, 2026-11-21, 2026-11-22, 2026-11-24
</context>

<design_direction>
## Overall Direction

- **Paleta:** tinta `#0F2340` (texto/encabezados), fondo `#F4F6F9`, superficie blanca, bordes `#DFE5EE`. Semáforo de severidad: rojo `#C7402F` (crítico < 1 s), naranja `#C2571A` (alto 1–3 s), amarillo oscurecido `#9A7B0A` (moderado 3–5 s, contraste AA). Teal `#146356` como color de acción primaria. Color SOLO donde significa severidad o acción — el resto en grises institucionales.
- **Tipografía:** Space Grotesk para cifras titulares y títulos, Inter para texto, IBM Plex Mono para IDs y datos técnicos.
- **Formas:** radios suaves (6/10/14 px), sombras amables de doble capa, foco visible azul `#1A73E8` en todos los controles.
- **Layout:** tabla densa ganadora (no tarjetas grandes ni lista híbrida); KPIs como fila de tarjetas arriba; explicación en panel centrado sobre máscara.
- **Interacción:** tooltips educativos en TODOS los encabezados de tabla, ayudas de clic en 3 niveles (coach-mark + flecha + texto), fijar con ★ persistente en localStorage, PET siempre con coma decimal.
- **Fase 4 (ejecución y seguimiento, sesión 2026-11-22):** la urgencia manda (vencido primero siempre visible), la tarea de ejecución se concentra en una tarjeta enfocada (nota obligatoria + mínimo 1 foto) y el impacto se demuestra con la cifra titular del PET mínimo — sin gráficos.
- **Fase 5 (roles y exportación, sesión 2026-11-24):** la puerta de acceso es discreta (tarjeta centrada, avisos como pie), cada rol solo ve lo suyo (lo prohibido ni aparece; chip de identidad siempre visible), la administración vive en tabla densa + modal con roles como tarjetas-radio descriptivas, y la exportación es una sección con 4 fichas y marca «DATOS SIMULADOS · PILOTO» en todo documento.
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
| Seguimiento por estados (Fase 4) | references/007-seguimiento-estados.md | Síntesis D: pestañas con contador + vista "Todas" agrupada con vencido primero + banda lateral naranja y "▲ N días vencido" en la fila |
| Registro de ejecución (Fase 4) | references/008-registro-ejecucion.md | Pantalla enfocada (tarjeta única desde el seguimiento); nota de ejecución OBLIGATORIA y mínimo 1 foto; al registrar el caso pasa a Seguimiento |
| Comparativo antes/después (Fase 4) | references/009-comparativo-antes-despues.md | Cifra titular sin gráfico: duelo "0,74 s → 1,8 s" en 44 px + frase llana del impacto + tabla de conteos por banda; gráfico semanal rechazado |
| Transversales | references/000-transversales.md | Tooltips en encabezados, ayudas de clic 1+2+3, Fijar última columna, estado vacío |
| Login institucional (Fase 5) | references/010-login-institucional.md | Tarjeta centrada discreta: marca arriba, avisos (datos simulados + Ley 1581) como pie bajo la tarjeta |
| Vistas por rol (Fase 5) | references/011-vistas-por-rol.md | Síntesis D: menú adaptado al rol + chip de identidad; panel de administración con 4 tarjetas navegable; lo prohibido ni aparece |
| Admin de usuarios (Fase 5) | references/012-admin-usuarios.md | Tabla densa + modal de alta/edición con roles como tarjetas-radio descriptivas; desactivar confirma y conserva historial |
| Exportación (Fase 5) | references/013-exportacion.md | Sección «Exportar» con 4 fichas (selector + descarga); todo documento con marca «DATOS SIMULADOS · PILOTO» |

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
- 007-seguimiento-estados (síntesis D)
- 008-registro-ejecucion (pantalla enfocada B, con reglas de la usuaria)
- 009-comparativo-antes-despues (cifra titular A)
- 010-login-institucional (tarjeta centrada B)
- 011-vistas-por-rol (síntesis D: A + panel admin de C)
- 012-admin-usuarios (tabla + modal A)
- 013-exportacion (sección con 4 fichas A)
</metadata>
