# Sketch Manifest

## Design Direction

Tablero institucional sobrio heredado del PMV: tinta azul `#0F2340` sobre fondo nube, con el **semáforo de severidad (rojo / naranja / amarillo) como único color portador de significado**. Ajuste de la usuaria al validar la dirección: *"me gusta la 1 pero tampoco quiero que sea muy fría; que tenga jerarquía visual sin ir a contaminar la vista del usuario"* — calidez por neutrales suaves, sombras amables y jerarquía tipográfica clara (Space Grotesk para cifras titulares); el color aparece solo donde significa severidad, todo lo demás en grises institucionales. Lenguaje no técnico ("casi-accidente", PET en segundos con coma decimal). El PET es la cifra titular que manda; el funcionario entra y ve lo importante sin clics previos.

Las decisiones de dominio ya están fijadas en `.planning/phases/02-motor-de-priorizaci-n-y-tablero/02-CONTEXT.md` (D-01..D-18). Los sketches deciden SOLO lo visual pendiente: S-01 (layout de lista), S-02 (tarjeta y mini-frase de criterio), S-03 (ubicación de la explicación), S-04 (KPIs), S-05 (forma del mini-resumen de franja crítica).

## Reference Points

- `Idea/Context/Panel de Decision - PMV interactivo.html` — referencia visual y de lenguaje (no su código).
- `frontend/src/index.css` — paleta ya integrada a Bootstrap 5 (D-19).
- `Idea/Context/ALCANCE_PANEL_DECISION.md` — documento maestro del producto.

## Sketches

| # | Name | Design Question | Winner | Tags |
|---|------|-----------------|--------|------|
| 001 | lista-y-tarjeta | ¿Cómo se ve la lista priorizada: tabla densa (PMV), tarjetas grandes o tabla→tarjetas responsive? ¿La tarjeta lleva mini-frase de criterio? (S-01, S-02) | **A** — tabla densa; mini-frase de criterio siempre; tooltips educativos en encabezados | layout, lista, tarjeta |
| 002 | explicacion-prioridad | ¿Dónde vive la explicación completa (fuente, periodo, criterio, "Datos simulados") y qué forma toma el mini-resumen de franja crítica? (S-03, S-05) | **D** — máscara + panel centrado sin scroll (cierre con Esc/✕/capa) + ayudas de clic 1+2+3 combinadas; franja crítica = banda destacada | explicación, detalle |
| 003 | kpis-encabezado | ¿Cómo se presentan los KPIs del periodo junto a los controles (mes, franja) en el encabezado del tablero? (S-04) | **A** — fila de tarjetas con título "Resumen de indicadores del mes" (sin el término KPI) | kpis, filtros, encabezado |
| 005 | chip-decision-tablero | ¿Qué forma y nomenclatura tiene el chip de estado de decisión en la fila del tablero (✓ / ✕ / ○ + leyenda) y cómo se ven las pills del enum de estados? (S-06, S-08) | **B** — pill "✓ Decidida / ✕ Anulada / ○ Sin decisión" pegada a la intersección; se entiende sin leyenda | chip, estados, tablero, decisión |
| 006 | selector-causa | ¿Cómo se elige/filtra la causa probable sobre las recomendaciones en la pantalla del evento: chips de causa o desplegable? (S-07) | **D** — chips: la causa sugerida llega resaltada + palabra "Sugerida" en el mismo chip; al marcar otra causa el resaltado pasa a ella y las recomendaciones cambian solos; sin conteos en los chips (confundían) | causa, recomendaciones, pantalla evento |
| 007 | seguimiento-estados | ¿Cómo se ven/navegan las vistas por estado del seguimiento (en curso, vencidas, cerradas, anuladas — D-08, EXEC-02/03) en la pantalla 6 de Fase 4? | **D** — síntesis: pestañas con contador (A) + vista "Todas" agrupada por estado con vencido primero (C) + banda lateral naranja y tag "▲ N días vencido" en la fila vencida (B) | seguimiento, estados, tabla, fase-4 |
| 008 | registro-ejecucion | ¿Dónde y cómo se registra la ejecución con evidencia (fotos, documento oficial, nota + fecha real — EXEC-01) y el paso a Seguimiento (EXEC-02)? | **B** — pantalla enfocada (tarjeta única desde el seguimiento); ajuste de la usuaria: nota de ejecución OBLIGATORIA + mínimo 1 foto; documento oficial complementario | ejecución, evidencia, formulario, fase-4 |
| 009 | comparativo-antes-despues | ¿Cómo se presenta el impacto por intersección: bandas de severidad PET y PET mínimo titular (COMP-01/02) — cifra titular sin gráfico, gráfico semanal, o ambas para comparar? | **A** — cifra titular: duelo "0,74 s → 1,8 s" en 44 px con banda por lado, frase llana del impacto y tabla de conteos por banda debajo; sin gráfico | comparativo, bandas, pet, fase-4 |
