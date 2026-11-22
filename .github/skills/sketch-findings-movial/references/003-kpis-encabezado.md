# KPIs y encabezado (S-04)

## Design Decisions

- **Ganador: Variante A — fila de tarjetas** (estilo PMV): 4 tarjetas independientes sobre la tabla, cifra grande en Space Grotesk (27 px) con icono discreto arriba a la derecha.
- **Título obligatorio sobre las tarjetas:** **"Resumen de indicadores del mes"** + etiqueta pill con el mes activo. La usuaria pidió explícitamente NO usar el término "KPI" ("no es muy conocido por todos") — coherente con D-14.
- **Los 4 indicadores (D-16):** eventos críticos del mes (PET < 1 s, en rojo) · PET mínimo del mes (cifra titular, ej. 0,74 s, en rojo) · intersección más crítica (texto, no número) · eventos con motociclista (foco del piloto).
- **Los indicadores son del periodo:** al cambiar el mes se recalculan los 4 y la franja crítica — nunca cifras globales.
- **Selector de mes destacado** (D-09): borde teal de 2 px, texto teal, siempre visible arriba a la derecha.
- **Descartada la columna lateral sticky (C):** la usuaria: "ocupa mucho espacio".

## CSS Patterns

```css
/* Título del resumen (NUNCA "KPIs") */
.kpi-title{font-family:'Space Grotesk',sans-serif;font-size:13.5px;font-weight:600;
  color:#445069;margin:0 0 8px;display:flex;align-items:center;gap:6px;}
.kpi-title .mes-tag{font-family:'IBM Plex Mono',monospace;font-size:10.5px;color:#146356;
  background:#e4f2ee;border-radius:9999px;padding:2px 9px;font-weight:500;}

/* Fila de tarjetas */
.kpi-row{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:18px;}
.kpi{background:#fff;border:1px solid #dfe5ee;border-radius:10px;padding:14px 16px;
  box-shadow:0 1px 2px rgba(15,35,64,.05);position:relative;transition:all .15s ease;}
.kpi .num{font-family:'Space Grotesk',sans-serif;font-size:27px;font-weight:700;line-height:1;}
.kpi .label{font-size:11.5px;color:#445069;margin-top:5px;}
.kpi .ico{position:absolute;top:12px;right:14px;font-size:16px;opacity:.55;}
.kpi.k-crit .num{color:#c7402f;}

/* Selector de mes destacado (D-09) */
select.mes{border:2px solid #146356;background:#fff;border-radius:10px;padding:9px 12px;
  font-size:14px;font-weight:600;color:#146356;cursor:pointer;}
```

## HTML Structures

```html
<div class="kpi-title">Resumen de indicadores del mes <span class="mes-tag">octubre 2026</span></div>
<div class="kpi-row">
  <div class="kpi k-crit" data-tip="Casi-accidentes con PET menor a 1 segundo en el mes seleccionado.">
    <span class="ico">🚨</span><div class="num">3</div>
    <div class="label">Eventos críticos del mes (PET &lt; 1 s)</div></div>
  <div class="kpi k-pet" data-tip="El PET más pequeño del mes: el momento en que más cerca estuvo un accidente.">
    <span class="ico">⏱️</span><div class="num">0,74<span class="unit"> s</span></div>
    <div class="label">PET mínimo del mes</div></div>
  <div class="kpi" data-tip="La intersección con más eventos críticos en el mes.">
    <span class="ico">📍</span><div class="num" style="font-size:17px;">Carrera 56 - Calle 9</div>
    <div class="label">Intersección más crítica</div></div>
  <div class="kpi" data-tip="Eventos del mes donde participó un motociclista, actor prioritario del piloto.">
    <span class="ico">🏍️</span><div class="num">5</div>
    <div class="label">Eventos con motociclista</div></div>
</div>
```

## What to Avoid

- **El término "KPI"** en la interfaz: la usuaria lo descartó; usar "Resumen de indicadores del mes" / "indicadores".
- **Columna lateral sticky de cifras:** descartada por ocupar espacio.
- **Banda compacta integrada (B):** quedó como referencia, no ganadora.
- **Cifras globales sin periodo:** todo indicador pertenece al mes seleccionado y se recalcula con él.

## Origin

Synthesized from sketches: 003
Source files available in: sources/003-kpis-encabezado/
