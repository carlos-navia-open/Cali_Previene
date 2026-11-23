# Comparativo antes/después (COMP-01/02/03)

## Design Decisions

- **Ganador: Variante A — cifra titular, sin gráfico.** El impacto se demuestra con el **duelo "0,74 s → 1,8 s"** en Space Grotesk 44 px: el "antes" en rojo (banda Crítica), el "después" en teal (banda Alta), flecha al centro.
- **Frase llana del impacto** bajo el duelo, en banda success-soft: *"El evento más peligroso pasó de 0,74 s a 1,8 s — salió de la banda crítica."* (COMP-02: el PET mínimo como cifra titular, contada sin jerga).
- **Tabla de conteos por banda (COMP-01)** debajo del duelo: Crítico < 1 s, Alto 1–3 s, Moderado 3–5 s × columnas "4 sem antes" / "4 sem después", con ▼/▲ de tendencia y **una nota que explica el desplazamiento entre bandas** ("los eventos siguen ocurriendo, pero con más margen de reacción; la subida a Moderado refleja ese desplazamiento").
- **Bandas como chips-leyenda** arriba del duelo (Crítico rojo / Alto naranja / Moderado amarillo) — el semáforo sigue siendo el único color portador de significado.
- **Selector de intersección intervenida por chips** sobre el comparativo (una intersección a la vez).
- **COMP-03 como nota, no como control:** los umbrales se mencionan configurables ("Umbrales de bandas configurables por administración") — el configurador es de Fase 5/admin, no vive en esta pantalla.
- **Ventanas comparables declaradas** en nota al pie: "27 sep – 24 oct 2026 (antes) vs. 25 oct – 21 nov 2026 (después), alrededor de la fecha real de ejecución".
- **Pill DATOS SIMULADOS** en el encabezado y en la nota — obligatoria mientras no haya datos autorizados.

## CSS Patterns

```css
/* Duelo de cifras titulares */
.duelo { display: flex; align-items: center; justify-content: center; gap: 28px; padding: 18px 0 8px; flex-wrap: wrap; }
.lado .etq { font-size: var(--text-xs); font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: var(--color-text-soft); }
.lado .pet { font-family: var(--font-display); font-weight: 700; font-size: 44px; line-height: 1.1; }
.lado .pet small { font-size: 20px; font-weight: 600; color: var(--color-text-soft); }
.lado.antes .pet   { color: var(--color-danger); }   /* banda Crítica */
.lado.despues .pet { color: var(--color-success); }  /* banda mejorada */
.flecha { font-size: 30px; color: var(--color-text-soft); }

/* Frase llana del impacto */
.frase-impacto {
  text-align: center; font-size: var(--text-base);
  background: var(--color-success-soft); border-radius: var(--radius-md);
  padding: 10px 16px; margin: 8px auto 18px; max-width: 640px;
}

/* Chips de banda de severidad */
.banda.crit  { background: var(--color-danger-soft);  color: var(--color-danger); }
.banda.alto  { background: var(--color-warning-soft); color: var(--color-warning); }
.banda.moder { background: var(--color-accent-soft);  color: var(--color-accent); }

/* Conteos por banda */
.tabla-bandas .num { font-family: var(--font-display); font-weight: 700; font-size: var(--text-base); }
.dot.crit { background: var(--color-danger); }
.dot.alto { background: var(--color-warning); }
.dot.moder { background: var(--color-accent); }

/* Selector de intersección intervenida */
.ichip.on { background: var(--color-text); border-color: var(--color-text); color: #fff; font-weight: 600; }
```

## HTML Structures

```html
<div class="duelo">
  <div class="lado antes">
    <div class="etq">PET mínimo · 4 semanas antes</div>
    <div class="pet">0,74<small>s</small></div>
    <span class="banda crit"><span class="dot crit"></span>Crítico</span>
  </div>
  <div class="flecha">→</div>
  <div class="lado despues">
    <div class="etq">PET mínimo · 4 semanas después</div>
    <div class="pet">1,8<small>s</small></div>
    <span class="banda alto"><span class="dot alto"></span>Alto</span>
  </div>
</div>
<div class="frase-impacto">El evento más peligroso pasó de <b>0,74 s</b> a <b>1,8 s</b> — salió de la banda crítica.</div>
<!-- tabla de conteos por banda + nota de ventanas comparables + pill DATOS SIMULADOS -->
```

## What to Avoid

- **Gráfico semanal con bandas sombreadas (B):** probado y rechazado — la tendencia semana a semana no justificaba el ruido de ejes, zonas y leyenda en un producto para usuarios no técnicos; contradecía "jerarquía sin contaminar la vista". Quedó preservado en `sources/009-comparativo-antes-despues/` (variante B) por si Fase 4+ lo reabre.
- No poner el configurador de umbrales (COMP-03) en esta pantalla: solo la nota de que son configurables.
- No comparar ventanas de distinto tamaño ni ocultar las fechas de las ventanas: siempre declaradas al pie.
- Nunca presentar estos datos sin la pill DATOS SIMULADOS mientras no haya acceso autorizado.

## Origin
Synthesized from sketch: 009
Source files available in: sources/009-comparativo-antes-despues/
