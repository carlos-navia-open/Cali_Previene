# Causa probable y recomendaciones (S-07)

## Design Decisions

- **Ganador: Variante D — chips de causa con sugerida resaltada + palabra.** La sección "¿Qué provocó el casi-accidente?" presenta las causas como **chips**; la causa sugerida por el análisis llega **resaltada (teal relleno) y con la palabra "Sugerida" sobre el mismo chip** (rótulo claro legible sobre el teal).
- **Regla de oro validada con la usuaria: un solo elemento marcado a la vez.** La palabra "Sugerida" **nunca** aparece en un chip sin resaltar, y ningún otro chip lleva énfasis: al marcar otra causa, el resaltado pasa a la elección y la palabra desaparece. (El intento intermedio —borde punteado en la sugerida + verde en la elegida— generó la confusión de "dos señalados"; el intento sin palabra dejó a la sugerida sin explicación.)
- **La referencia de la sugerencia queda en texto:** bajo los chips, una nota conserva la traza — "Marcaste Estado de la vía. El sistema había sugerido Semáforo — queda como referencia en el registro de la decisión" — o "El sistema sugiere Semáforo según el patrón del evento — ya está marcada".
- **Las recomendaciones cambian automáticamente** al cambiar la causa (D-11): el agente de tránsito decide por experiencia y las tarjetas se reemplazan solas. Validado explícitamente por la usuaria.
- **Sin conteos en los chips:** los números de recomendaciones por causa (2, 1…) no se entendieron — los chips ganadores llevan solo el nombre de la causa.
- **Tarjetas de recomendación (REC-02 + D-14):** título, tipo de intervención (etiqueta), descripción clara, responsable típico, plazo típico, prerrequisitos, marca de **apoyo externo** ("Requiere apoyo externo — se registra nombre/cargo/institución al decidir", D-09) y botón "Elegir esta recomendación" que marca la selección y recuerda que **el formulario no llega prellenado** (D-10).
- **Escala del catálogo (D-12):** 6–8 causas con 2–3 ítems cada una; el desplegable (B) y el expander "Otras causas" (C) quedaron como alternativas de referencia si la lista crece.

## CSS Patterns

```css
/* Chips de causa: un solo resaltado */
.cchip{font-size:14px;padding:7px 14px;border-radius:9999px;border:1px solid var(--color-border);
  background:var(--color-bg);color:var(--color-text-muted);cursor:pointer;transition:all .15s ease;}
.cchip:hover{border-color:var(--color-primary);color:var(--color-primary);}
.cchip.on{background:var(--color-primary);border-color:var(--color-primary);color:#fff;font-weight:600;}

/* Rótulo "Sugerida" SOLO sobre el chip resaltado — legible sobre el teal */
.tag-sug-on{font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;
  color:#0e4d43;background:#e4f2ee;border-radius:6px;padding:1px 6px;margin-left:6px;}

/* Nota de referencia de la sugerencia */
.nota-sug{font-size:12px;color:var(--color-text-muted);margin-top:12px;}

/* Tarjeta de recomendación con selección */
.sugcard{background:var(--color-surface);border:1px solid var(--color-border);border-radius:14px;
  box-shadow:var(--shadow-sm);padding:16px;transition:all .15s ease;}
.sugcard.sel{border-color:var(--color-primary);box-shadow:0 0 0 1px var(--color-primary);background:#fbfdfc;}
```

## HTML Structures

```html
<!-- Zona de causa: un chip resaltado + palabra "Sugerida" sobre él -->
<div class="causas">
  <button class="cchip on" data-causa="semaforo">Semáforo <span class="tag-sug-on">Sugerida</span></button>
  <button class="cchip" data-causa="senalizacion">Señalización</button>
  <button class="cchip" data-causa="via">Estado de la vía</button>
  <!-- ... -->
</div>
<p class="nota-sug">El sistema sugirió <b>Semáforo</b> según el patrón del evento — ya está marcada.</p>

<!-- Tarjeta de recomendación (REC-02) -->
<div class="sugcard">
  <div class="top"><h4>Mejorar el temporizador del semáforo</h4><span class="tipo">Operación</span></div>
  <p>Ajustar los tiempos de fase semafórica…</p>
  <div class="datos">
    <span><b>Responsable típico:</b> Secretaría de Movilidad</span>
    <span><b>Plazo típico:</b> Corto (semanas)</span>
    <span><b>Prerrequisitos:</b> Estudio de tiempos de fase</span>
  </div>
  <button class="btn-elegir">Elegir esta recomendación</button>
</div>
```

## What to Avoid

- **Dos elementos marcados a la vez** (sugerida punteada + elegida en verde): la usuaria no supo cuál era la causa del evento — la causa del evento es SIEMPRE el único chip resaltado.
- **Rótulo de sugerencia sobre un chip no resaltado:** la palabra "Sugerida" sin resaltado se lee como segunda marca.
- **Conteos numéricos en los chips:** no se entendieron; fuera.
- **Desplegable (B):** más sobrio pero esconde que hay varias causas posibles — quedó de referencia.
- **Prellenar el formulario de decisión:** el catálogo solo referencia responsable/plazo típicos (D-10); la elección es explícita.

## Origin

Synthesized from sketch: 006
Source files available in: sources/006-selector-causa/
Decisions de dominio: 03-CONTEXT.md D-09, D-10, D-11, D-12, D-14.
