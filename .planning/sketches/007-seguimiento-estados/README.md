---
sketch: 007
name: seguimiento-estados
question: "¿Cómo se ven y navegan las vistas por estado (en curso, vencidas, cerradas, anuladas) de la pantalla de seguimiento — D-08, EXEC-02/03?"
winner: "D"
tags: [seguimiento, estados, tabla, fase-4]
---

# Sketch 007: Seguimiento por estados

## Design Question
La usuaria pidió "los que están en proceso, los que están vencidos, los cerrados, los anulados" como **vistas por estado** (D-08). ¿Cómo se navegan esos estados y cómo se destaca lo vencido, manteniendo la tabla densa (001) y las pills del enum validadas (005)?

## How to View
open .planning/sketches/007-seguimiento-estados/index.html

## Variants
- **A: Pestañas de estado + tabla** — pestañas con contador sobre la misma tabla densa; "Vencida" segunda con contador naranja; el vencido ordena primero en "Todas".
- **B: Columnas por estado (kanban)** — columnas por estado con tarjetas; lo vencido se marca con banda naranja dentro de su columna.
- **C: Tabla única agrupada** — una sola tabla con filas de encabezado por estado; todo visible de un vistazo, sin navegación.
- **D: Síntesis A+B+C** — pestañas de A + grupos por estado de C (vencido primero) + banda lateral naranja de B en la fila vencida.

## What to Look For
- ¿Se entiende sin leyenda qué caso exige atención HOY (el vencido)?
- ¿La vista por estado conserva las columnas de EXEC-03 (responsable, fecha objetivo, próxima revisión)?
- ¿Qué patrón escala mejor cuando haya cientos de casos (Fase 4 completa)?
- ¿El "Anulado" tiene lugar natural sin contaminar la vista operativa?
