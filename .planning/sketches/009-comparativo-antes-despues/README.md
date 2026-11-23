---
sketch: 009
name: comparativo-antes-despues
question: "¿Cómo se presenta el impacto por intersección: bandas de severidad PET y PET mínimo titular (COMP-01/02) — cifra titular sin gráfico o gráfico semanal?"
winner: "A — cifra titular: duelo 0,74 s → 1,8 s con banda por lado + frase llana + tabla de conteos por banda; sin gráfico"
tags: [comparativo, bandas, pet, fase-4]
---

# Sketch 009: Comparativo antes/después

## Design Question
COMP-01 pide bandas de severidad (Crítico < 1 s, Alto 1–3 s, Moderado 3–5 s) en ventanas de 4 semanas antes vs. 4 después; COMP-02 pide el PET mínimo como cifra titular ("0,74 s → 1,8 s"). ¿Cifra titular sin gráfico o gráfico semanal con cifras de apoyo?

## How to View
open .planning/sketches/009-comparativo-antes-despues/index.html

## Variants
- **A: Cifra titular** — duelo "0,74 s → 1,8 s" en 44 px con banda por lado, frase llana del impacto y tabla de conteos por banda debajo. Sin gráfico.
- **B: Gráfico semanal** — barras del PET mínimo por semana sobre zonas sombreadas de banda, con divisor "Ejecución"; la cifra titular queda como apoyo.

## What to Look For
- ¿La cifra titular de COMP-02 se lee primero y se entiende sola?
- ¿El desplazamiento de eventos entre bandas (COMP-01) se explica bien con conteos + texto (A) o pide tendencia (B)?
- ¿El gráfico de B "contamina la vista" o aporta lo que la cifra no cuenta?
- Ambas llevan selector de intersección intervenida, nota de limitación y pill DATOS SIMULADOS; los umbrales (COMP-03) aparecen como nota configurable, no como control.
