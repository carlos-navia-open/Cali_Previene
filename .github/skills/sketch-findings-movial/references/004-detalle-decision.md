# Pantalla del evento y entrada al flujo de decisión

## Design Decisions

- **Ganador: pantalla dedicada `/evento/:id`** (página completa, con scroll) para el flujo de decisión — validada con `opcion-1-pantalla-dedicada.html`. El panel de explicación de la Fase 2 (máscara + panel centrado, sin scroll) **queda intacto como vista previa rápida** y gana **un único elemento nuevo: el botón "Decidir este caso" al pie**, en color de acción teal. Es el único punto de entrada al flujo (D-01, D-02).
- **Encabezado del evento:** nombre de la intersección como título (Space Grotesk), PET titular como cifra destacada con su banda de severidad, pill **DATOS SIMULADOS** siempre visible, migas de regreso al tablero.
- **Reproductor de evidencia grande** con rótulo "CLIP DE DEMOSTRACIÓN — no corresponde al evento real" y controles de velocidad 1× / 0,5× / 0,25× sobre el video nativo (D-03). Sin clip → aviso "Video no disponible para este evento".
- **La pantalla repite la explicación completa** (fuente, periodo, criterio, recurrencia, limitación) en tamaño completo — consistencia con el panel del tablero (D-04).
- **Recorrido completo del usuario en 5 pasos** validado con `opcion-1b-entrada-desde-panel.html`: tablero → panel (vista rápida) → botón "Decidir este caso" → pantalla del evento (video + explicación + recomendaciones + registro) → confirmación "Decisión registrada ✓" y regreso al tablero con la fila marcada (D-05).

## HTML Structures

```html
<!-- Entrada al flujo: botón al pie del panel existente de Fase 2 -->
<div class="mc-foot">
  <button class="btn-decidir">Decidir este caso</button>
</div>

<!-- Pantalla dedicada: estructura general -->
<main class="evento-page">
  <nav class="crumb">← Tablero de prioridades</nav>
  <header class="ev-head">
    <h1>Carrera 56 - Calle 9</h1>
    <div class="ev-meta">
      <span class="pet-num p-critico">0,4 s</span>
      <span class="banda b-critico">Crítico</span>
      <span class="sim-tag">DATOS SIMULADOS</span>
    </div>
  </header>
  <section class="ev-video"><!-- reproductor + rótulo demo + velocidades --></section>
  <section class="ev-explicacion"><!-- explicación completa repetida --></section>
  <section class="ev-recomendaciones"><!-- causa probable + tarjetas (ver 006) --></section>
  <section class="ev-decision"><!-- registro de decisión --></section>
</main>
```

## CSS Patterns

```css
/* Botón de entrada al flujo (color de acción institucional) */
.btn-decidir{background:var(--color-primary);color:#fff;border:none;border-radius:10px;
  padding:10px 18px;font-weight:600;font-size:14px;cursor:pointer;transition:all .15s ease;}
.btn-decidir:hover{background:var(--color-primary-hover);}

/* Migas de regreso */
.crumb{font-size:12px;color:var(--color-text-soft);cursor:pointer;}
.crumb:hover{color:var(--color-primary);text-decoration:underline;}
```

## What to Avoid

- **Meter el flujo completo dentro del panel de Fase 2:** el panel es vista previa rápida; el flujo vive en la pantalla dedicada (D-02, decisión costosa de revertir).
- **Varios puntos de entrada al flujo:** solo el botón "Decidir este caso" al pie del panel.
- **Quitar el rótulo "CLIP DE DEMOSTRACIÓN":** permanece en toda superficie donde se muestre video (herencia D-10 de Fase 1).

## Origin

Synthesized from sketch: 004 (opción-1-pantalla-dedicada + opción-1b-entrada-desde-panel)
Source files available in: sources/004-detalle-decision/
Decisions de dominio: 03-CONTEXT.md D-01..D-05.
