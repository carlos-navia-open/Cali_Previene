# Sketch Wrap-Up Summary

**Date:** 2026-11-18
**Sketches processed:** 3 (001, 002 con 002b, 003) — 3 incluidos, 0 excluidos
**Design areas:** Por sketch (3 referencias) + 1 transversal
**Skill output:** `./.github/skills/sketch-findings-movial/`

## Included Sketches
| # | Name | Winner | Design Area |
|---|------|--------|-------------|
| 001 | lista-y-tarjeta | A — tabla densa | 001-lista-y-tarjeta.md |
| 002 | explicacion-prioridad | D — máscara + panel centrado + ayudas 1+2+3 | 002-explicacion-prioridad.md |
| 003 | kpis-encabezado | A — fila de tarjetas | 003-kpis-encabezado.md |
| — | Transversales (tooltips, ayudas de clic, Fijar última, estados vacíos) | — | 000-transversales.md |

## Excluded Sketches
| # | Name | Reason |
|---|------|--------|
| (ninguno) | | |

## Design Direction
Tablero institucional sobrio heredado del PMV, ajustado a "no fría": neutrales cálidos, sombras amables, semáforo de severidad (rojo/naranja/amarillo) como único color portador de significado. Space Grotesk para cifras titulares. Lenguaje no técnico ("casi-accidente", "Resumen de indicadores del mes" — se descartó "KPI"). El PET manda; cero clics hasta la lista priorizada.

## Key Decisions
- **Lista:** tabla densa; mini-frase de criterio siempre; PET titular con color por bandas.
- **Explicación:** máscara de pantalla + panel centrado (video al costado, sin scroll); cierre Esc/✕/capa; mensaje "DATOS SIMULADOS".
- **Indicadores:** 4 tarjetas con título "Resumen de indicadores del mes"; del periodo, se recalculan con el mes.
- **Transversales:** tooltips educativos en encabezados; ayudas de clic 1+2+3 (coach-mark + flecha Ver + texto); **Fijar siempre ÚLTIMA columna** (★ en localStorage); estados vacíos; franja crítica como banda destacada.

---

## Sesión 2026-11-21 — Sketches 004/005/006 (Fase 3)

**Sketches procesados:** 3 (004, 005, 006) — 3 incluidos, 0 excluidos

| # | Name | Winner | Design Area |
|---|------|--------|-------------|
| 004 | detalle-decision | Pantalla dedicada + botón "Decidir este caso" | 004-detalle-decision.md |
| 005 | chip-decision-tablero | B — pill "✓ Decidida / ✕ Anulada / ○ Sin decisión" | 005-chip-decision-tablero.md |
| 006 | selector-causa | D — chips: sugerida resaltada + palabra en el mismo chip | 006-selector-causa.md |

## Key Decisions (Fase 3)
- **Pantalla del evento:** `/evento/:id` dedicada con video grande (velocidades 1×/0,5×/0,25×), explicación completa repetida y registro de decisión; el panel de Fase 2 queda intacto y gana solo el botón "Decidir este caso" (D-01..D-05).
- **Chip de decisión:** junto a la intersección, sin columnas nuevas; sub-línea con decisión vigente + versión; leyenda al pie de refuerzo; filtro "Solo sin decisión" funcional (D-16/D-17).
- **Estados del caso (S-08):** enum completo en pills — hoy Decidida/Anulada; En curso, Seguimiento, Cerrada, Vencida etiquetadas Fase 4 (D-08).
- **Selector de causa (S-07):** un solo chip resaltado a la vez; la sugerida llega resaltada + palabra "Sugerida" en el mismo chip; al cambiar la causa, las recomendaciones cambian automáticamente y la referencia queda en nota de texto; sin conteos en chips (confundían) (D-11).
- **Iteraciones con la usuaria:** la confusión "dos señalados" (sugerida punteada + elegida en verde) y la pregunta por los números de los chips moldearon la variante ganadora — validación en 3 rondas.

---

## Sesión 2026-11-22 — Sketches 007/008/009 (Fase 4, adelanto visual)

**Sketches procesados:** 3 (007, 008, 009) — 3 incluidos, 0 excluidos

| # | Name | Winner | Design Area |
|---|------|--------|-------------|
| 007 | seguimiento-estados | D — síntesis: pestañas + grupos con vencido primero + banda lateral | 007-seguimiento-estados.md |
| 008 | registro-ejecucion | B — pantalla enfocada (nota obligatoria + mínimo 1 foto) | 008-registro-ejecucion.md |
| 009 | comparativo-antes-despues | A — cifra titular sin gráfico | 009-comparativo-antes-despues.md |

## Key Decisions (Fase 4)
- **Seguimiento por estados (D-08, EXEC-02/03):** síntesis de las 3 variantes — pestañas de estado con contador navegan sobre la tabla densa; la vista "Todas" agrupa por estado con el **vencido primero** (fondo naranja suave); la fila vencida lleva banda lateral naranja + tag "▲ N días vencido". Kanban descartado (comprime información, ajeno a la tabla validada).
- **Registro de ejecución (EXEC-01/02):** tarjeta única y enfocada desde el seguimiento. **Reglas de la usuaria:** nota de ejecución OBLIGATORIA y **mínimo 1 foto** — sin ellas no se envía; documento oficial complementario; fecha real de ejecución obligatoria y próxima revisión opcional. Al registrar, el caso pasa a ● Seguimiento y arranca la ventana "después" del comparativo.
- **Comparativo (COMP-01/02/03):** cifra titular sin gráfico — duelo "0,74 s → 1,8 s" en Space Grotesk 44 px con banda por lado, frase llana del impacto ("salió de la banda crítica") y tabla de conteos por banda con nota que explica el desplazamiento. El gráfico semanal (B) se probó y se rechazó por ruido visual; queda preservado en sources. Umbrales como nota configurable (COMP-03), sin control en pantalla.
- **Transversal:** selector de intersección intervenida por chips; pill DATOS SIMULADOS en toda superficie con datos no autorizados; ventanas de 4 semanas declaradas al pie.
- **Nota:** sketches hechos como adelanto visual de Fase 4 durante la ejecución de Fase 3; la planificación formal de Fase 4 los consume vía este skill.
