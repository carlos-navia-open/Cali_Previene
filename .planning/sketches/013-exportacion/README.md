---
sketch: 013
name: exportacion
question: "¿Dónde viven y cómo se piden los 4 documentos de salida: ficha PDF, informe del periodo, comparativo PDF y Excel crudo (EXPORT-01..04)?"
winner: "A"
tags: [exportación, documentos, fase-5]
---

# Sketch 013: Exportación de documentos

## Design Question
Los 4 documentos de salida para comités y análisis (ficha PDF del caso, informe de decisiones del periodo, comparativo antes/después y datos crudos en Excel): ¿se piden desde una sección propia, desde cada pantalla donde vive el dato, o ambas cosas?

## How to View
open .planning/sketches/013-exportacion/index.html

## Variants
- **A: Sección «Exportar» con 4 fichas** — un solo lugar (el menú «Exportar» y la tarjeta «📄 Exportar documentos» del sketch 011) con las 4 fichas, cada una con su selector (caso, periodo, intersección) y botón de descarga.
- **B: Exportar desde cada pantalla** — sin sección propia: la ficha se descarga en /evento/:id, el informe en /decisiones, el comparativo en /comparativo y el Excel crudo en /admin. Cada botón aparece donde ya está el dato.
- **C: Híbrido (hub + atajos)** — el hub de la A como lugar de descubrimiento, más atajos contextuales en cada pantalla (columna derecha muestra dónde vive cada atajo).

## What to Look For
- Pulse «Descargar»: estado de generación y mensaje de éxito con la marca «DATOS SIMULADOS · PILOTO» incluida.
- ¿Los selectores de la variante A (caso / periodo / intersección) son suficientes para pedir el documento correcto sin equivocarse?
- En B: recorra las 4 pantallas simuladas — ¿descubrir los 4 documentos sin un mapa exige demasiado recorrido?
- En C: ¿el hub + atajos justifica el costo de mantener dos puntos de entrada, o es redundante para un piloto de 4 semanas?
