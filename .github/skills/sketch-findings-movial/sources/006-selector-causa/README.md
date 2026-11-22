---
sketch: 006
name: selector-causa
question: "¿Cómo marca el funcionario la causa probable sobre las recomendaciones en la pantalla del evento: chips de causa o desplegable? (S-07)"
winner: "D"
tags: [causa, recomendaciones, pantalla-evento]
---

# Sketch 006: Selector de causa probable

## Design Question
¿Qué forma toma el selector de causa probable en la pantalla dedicada del evento (sketch 004) para que las recomendaciones sugeridas sean lógicas según la causa (D-11)? El sistema pre-marcará la causa sugerida como referencia; el funcionario la confirma o cambia tras ver el video.

## How to View
open .planning/sketches/006-selector-causa/index.html

## Variants
- **A: Chips de causa** — fila de chips (Semáforo · Señalización · Estado de la vía · Velocidad · Iluminación · Separador vial) con conteo de recomendaciones; la causa sugerida lleva borde punteado y rótulo "· sugerida". Un clic re-filtra las tarjetas.
- **B: Desplegable** — un solo control "Semáforo — sugerida por el sistema ▾" con conteos en las opciones. Compacto, sin competir con las tarjetas.
- **C: Chips + otras causas** — chips solo para las causas más frecuentes + expander "Otras causas (3)". Punto medio cuando el catálogo crezca a 8 causas (D-12).
- **D: Chips (marcada + sugerida)** — refinamiento de A tras las observaciones de la usuaria: la causa sugerida llega **resaltada y con la palabra "Sugerida" sobre el mismo chip** (rótulo claro, legible sobre el teal). La palabra nunca vive en un chip sin resaltar: al marcar otra causa, el resaltado pasa a la elección y la palabra desaparece — la referencia queda en la nota de texto ("El sistema había sugerido Semáforo"). Siempre hay exactamente un chip resaltado, y "Sugerida" solo se ve junto a él cuando la sugerencia es la marcada.

Todas las variantes usan tarjetas de recomendación con los campos REC-02 (tipo, descripción, responsable típico, plazo típico, prerrequisitos) y la marca de apoyo externo (D-09). El botón "Elegir" muestra el estado seleccionado y recuerda que el formulario no llega prellenado (D-10).

## What to Look For
- ¿Los chips hacen visible el catálogo de causas (educan sobre qué causas existen) o distraen de las recomendaciones?
- ¿El desplegable (B) es más sobrio pero esconde que hay varias causas posibles?
- ¿La causa "sugerida" se distingue bien de una causa ya confirmada por el funcionario?
- ¿Qué pasa mentalmente al cambiar de causa: espera que las tarjetas cambien todas? (probar clic en varias causas)
- Escala: con 8 causas en el catálogo (D-12), ¿cuál de las tres formas envejece mejor?
