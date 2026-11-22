---
sketch: 003
name: kpis-encabezado
question: "¿Cómo se presentan los 4 KPIs del periodo (críticos, PET mínimo, intersección más crítica, con motociclista) junto al selector de mes y la franja crítica? (S-04)"
winner: "A + título 'Resumen de indicadores del mes'"
tags: [kpis, encabezado, filtros]
---

# Sketch 003: KPIs y encabezado

## Design Question
S-04 — ¿Qué forma visual toman los 4 KPIs candidatos (D-16): eventos críticos del mes (PET < 1 s), PET mínimo del mes, intersección más crítica y eventos con motociclista? ¿Dónde viven respecto al selector de mes (D-09) y la franja crítica (D-11)?

## How to View
Abrir `.planning/sketches/003-kpis-encabezado/index.html` en el navegador.

## Variants

- **A: Fila de tarjetas (estilo PMV)** — 4 tarjetas independientes sobre la tabla, cifras grandes con icono discreto; mes arriba a la derecha; franja crítica como banda.
- **B: Banda compacta integrada** — Los 4 KPIs + mes + franja crítica en UNA sola banda horizontal unida sobre la tabla. Máximo contexto, mínimo protagonismo.
- **C: Columna lateral sticky** — Los KPIs en una tarjeta lateral derecha fija que acompaña el scroll; la tabla gana ancho.

## What to Look For

1. **Los 4 KPIs de D-16** están en las tres variantes con tooltips que los explican en lenguaje llano.
2. **El mes manda:** pruebe "Cambiar mes" — los 4 KPIs y la franja crítica se recalculan en todas las variantes (los KPIs son del periodo, no globales).
3. **Densidad vs. protagonismo:** A celebra las cifras (estilo PMV); B las integra sin robar protagonismo a la lista; C libera ancho horizontal para la tabla.
4. **Franja crítica:** banda suelta (A), integrada a la banda de KPIs (B) o junto al selector de mes (C) — coherente con la decisión del sketch 002.
5. La tabla hereda las decisiones de los sketches 001–002: tabla densa, mini-frase de criterio, flecha "Ver", estrella de fijar.

## Decisiones tomadas en la revisión (2026-11-18)

- **S-04 resuelto — GANADOR: Variante A (fila de tarjetas).** La C se descartó por ocupar mucho espacio.
- **Ajuste de la usuaria:** título pequeño sobre las tarjetas: **"Resumen de indicadores del mes"** + etiqueta con el mes activo — se descarta el término "KPI" por no ser conocido por todos los usuarios (coherente con D-14, lenguaje no técnico).
- Validado en navegador: título dinámico con el mes, 0 errores de consola.
- **Cierre del sketch:** la usuaria confirmó "sketch 003 también listo con la opción A elegida" (2026-11-18).
- **Recordatorio aplicado:** tooltips educativos en los encabezados de columna de las 3 variantes (#, PET, Severidad, Fijar, Ver — 5 por tabla), mismos textos validados en los sketches 001/002. Verificado en navegador: tooltip visible al pasar el cursor, 0 errores de consola.
- **Orden de columnas (recordatorio de la usuaria):** `… · Fecha · hora → Ver → Fijar` — **Fijar es la ÚLTIMA columna**, igual que en el sketch 002. Verificado en las 3 variantes: estrella bajo "Fijar", flecha bajo "Ver", 0 errores de consola.
