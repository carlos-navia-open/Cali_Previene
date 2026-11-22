---
sketch: 005
name: chip-decision-tablero
question: "¿Qué forma y nomenclatura tiene el chip de estado de decisión en la fila del tablero (✓ / ✕ / ○ + leyenda al pie) y cómo se ven las pills del enum de estados? (S-06, S-08)"
winner: "B"
tags: [chip, estados, tablero, decision]
---

# Sketch 005: Chip de decisión en el tablero

## Design Question
- **S-06:** ¿Qué forma y nomenclatura tiene el chip de estado en la fila del tablero (sin añadir columnas) y qué dice la leyenda al pie? — D-16.
- **S-08:** ¿Cómo se ven las pills del enum de estados del caso (Decidida, En curso, Seguimiento, Cerrada, Anulada, Vencida) para cerrar la confirmación del enum? — D-08.

## How to View
open .planning/sketches/005-chip-decision-tablero/index.html

## Variants
- **A: Solo icono** — chip mínimo (✓ teal / ✕ gris / ○ punteado) pegado al nombre de la intersección; la leyenda al pie es imprescindible. Máxima densidad, tabla limpia.
- **B: Icono + palabra** — pill compacta "✓ Decidida / ✕ Anulada / ○ Sin decisión"; se entiende sin leyenda, pero añade peso visual por fila.
- **C: Punto de estado** — punto de color + texto plano ("● Decidida"), lenguaje de pill de estado moderna; sobrio, sin iconos.

Todas las variantes incluyen: filtro rápido "Solo sin decisión" funcional (D-17), leyenda al pie de la tabla y la sección **Estados del caso** (S-08) con el enum completo etiquetado Fase 3 vs Fase 4.

## What to Look For
- ¿El chip se entiende sin abrir el detalle del evento? (prueba A sin mirar la leyenda)
- ¿La leyenda al pie basta, o prefieres que cada fila se explique sola (B/C)?
- ¿"Sin decisión" en punteado (○) transmite "pendiente de trabajar" sin parecer un error?
- ¿La pill "Vencida" (Fase 4) merece color de alerta (naranja) o mejor gris hasta que exista ejecución?
- Nomenclatura: ¿"Decidida — pendiente de ejecución" o solo "Decidida"? ¿"Anulada" o "Registro anulado"?
