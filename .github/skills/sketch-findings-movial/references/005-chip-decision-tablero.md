# Estados de decisión en tablero (S-06, S-08)

## Design Decisions

- **Ganador: Variante B — chip "icono + palabra"** pegado al nombre de la intersección, **sin añadir columnas** a la tabla (D-16): pill compacta `✓ Decidida` (teal suave), `✕ Anulada` (gris) y `○ Sin decisión` (borde punteado). Se entiende sin leyenda; la leyenda al pie se mantiene como refuerzo.
- **Colocación:** el chip va **dentro de la celda Intersección**, antes del nombre; debajo puede llevar una sub-línea con la decisión vigente y su versión ("Mejorar temporizador del semáforo · v1") — el historial de versiones (D-07) asoma en la fila.
- **"Sin decisión" en punteado:** transmite "pendiente de trabajar" sin parecer un error; es el estado sobre el que opera el filtro rápido "Solo sin decisión" (D-17, chip funcional sobre la tabla).
- **Enum de estados (S-08) cerrado visualmente:** pills del enum completo — Decidida (teal, "— pendiente de ejecución"), En curso, Seguimiento, Cerrada, Anulada, Vencida (naranja, "— fecha objetivo pasada"). En Fase 3 la UI solo muestra **Decidida** y **Anulada**; las demás quedan etiquetadas "Fase 4" (D-08).
- **Color con significado, no decoración:** teal solo para "Decidida" (estado bueno/acción), grises para lo neutro/anulado; el naranja de "Vencida" es el único alerta y aparece solo con ejecución (Fase 4).

## CSS Patterns

```css
/* Chip de estado en la fila: icono + palabra (ganador B) */
.chipB{display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;
  padding:3px 9px;border-radius:9999px;margin-right:8px;border:1px solid transparent;
  white-space:nowrap;cursor:help;transition:all .15s ease;}
.chipB.dec{background:var(--color-primary-soft);color:var(--color-primary);border-color:#c5ded7;}
.chipB.anu{background:#eef1f6;color:var(--color-text-soft);border-color:var(--color-border);}
.chipB.sin{background:transparent;color:var(--color-text-soft);border:1.5px dashed #b6c0d2;}

/* Pills del enum de estados (fondo suave) */
.pill{display:inline-flex;align-items:center;gap:8px;padding:8px 14px;border-radius:9999px;
  font-size:14px;font-weight:600;border:1px solid transparent;}
.pill.dec{background:var(--color-primary-soft);color:var(--color-primary);}
.pill.ven{background:var(--color-warning-soft);color:var(--color-warning);}
.pill.anu{background:transparent;color:var(--color-text-soft);border:1.5px dashed #b6c0d2;}

/* Etiqueta de fase para pills aún no activas */
.fase-tag{font-size:10px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;
  background:#eef1f6;color:var(--color-text-soft);border-radius:6px;padding:2px 6px;}
```

## HTML Structures

```html
<!-- Chip dentro de la celda Intersección (sin columnas nuevas) -->
<td class="inter">
  <span class="chipB dec">✓ Decidida</span>Carrera 56 - Calle 9
  <span class="sub">Mejorar temporizador del semáforo · v1</span>
</td>

<!-- Leyenda al pie de la tabla (refuerzo) -->
<div class="leyenda">
  <span class="it"><span class="chipB dec">✓ Decidida</span></span>
  <span class="it"><span class="chipB anu">✕ Anulada</span></span>
  <span class="it"><span class="chipB sin">○ Sin decisión</span></span>
  <span style="margin-left:auto">El estado se registra desde el detalle del evento.</span>
</div>

<!-- Enum de estados: etiqueta Fase 3 vs Fase 4 -->
<span class="pill dec">● Decidida <small>— pendiente de ejecución</small></span>
<span class="pill cur">● En curso <span class="fase-tag">Fase 4</span></span>
```

## What to Avoid

- **Chip solo-icono (A):** obliga a leer la leyenda para entender la fila; la usuaria prefirió que cada fila se explique sola.
- **Punto de estado sin iconos (C):** válido pero menos explícito; quedó como referencia.
- **Añadir una columna "Estado":** D-16 pide chip en la fila, sin columnas nuevas.
- **Resaltar "Sin decisión" con color de alerta:** es estado normal de trabajo, no error — punteado gris.

## Origin

Synthesized from sketch: 005
Source files available in: sources/005-chip-decision-tablero/
Decisions de dominio: 03-CONTEXT.md D-05, D-07, D-08, D-16, D-17.
