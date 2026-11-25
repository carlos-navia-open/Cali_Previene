# Exportación de documentos (Fase 5)

## Design Decisions

**Ganadora: A — sección «Exportar» con 4 fichas.** Un solo lugar de descubrimiento: el menú «Exportar» y la tarjeta «📄 Exportar documentos» del panel de administración (sketch 011-D) llevan a la misma pantalla. La exportación puramente contextual (B) exigía recorrer 4 pantallas para descubrir qué documentos existen; el híbrido (C) mantenía dos entradas completas — redundante para un piloto.

- **Las 4 fichas (EXPORT-01..04):**
  | Ficha | Formato | Selector |
  |---|---|---|
  | 🗂️ Ficha PDF del caso | PDF | evento (EV-1042 · intersección) |
  | 📊 Informe de decisiones del periodo | PDF · Excel | periodo (mes o trimestre) |
  | 📈 Comparativo antes/después | PDF | intersección o "Todas" |
  | 🗃️ Datos crudos | Excel | periodo |
- **Cada ficha:** icono en cajón gris + título + descripción llana del contenido y para qué sirve ("Para el comité mensual y la trazabilidad institucional") + formato en Plex Mono + selector + botón primario.
- **Estado de descarga:** el botón pasa a "Generando…" con girador (~1 s) y luego toast de éxito — nunca silencio ni navegación.
- **Marca de simulados obligatoria:** banner superior en `--color-accent-soft` ("Todos los documentos llevan la marca «DATOS SIMULADOS · PILOTO» en el encabezado") — la advertencia vive en el documento Y en la pantalla que lo pide.
- **Los selectores son el formulario completo:** no hay diálogos intermedios ni configuración avanzada; elegir y descargar.

## CSS Patterns

```css
/* Ficha de documento */
.grid-docs { display: grid; grid-template-columns: repeat(auto-fit, minmax(255px, 1fr)); gap: 14px; }
.doc { background: var(--color-surface); border: 1px solid var(--color-border);
  border-radius: 10px; padding: 18px; display: flex; flex-direction: column; gap: 10px; }
.doc .d-icono { width: 40px; height: 40px; border-radius: 10px; background: #f1f4f9;
  display: flex; align-items: center; justify-content: center; font-size: 19px; }
.doc .d-formato { font: 12px var(--font-mono); color: var(--color-text-muted);
  background: #f6f8fb; border: 1px solid var(--color-border);
  border-radius: 6px; padding: 2px 8px; align-self: flex-start; }

/* Botón con estado de generación */
.cargando .girador { display: inline-block; }  /* girador: border spinner 13px */
```

## HTML Structures

```html
<div class="doc">
  <div class="d-icono">📊</div>
  <div class="d-titulo">Informe de decisiones del periodo</div>
  <div class="d-desc">Qué se decidió, quién, cuándo y en qué estado…</div>
  <span class="d-formato">PDF · Excel</span>
  <div class="d-pie">
    <select><!-- periodo --></select>
    <button class="btn-a"><span class="girador"></span>Descargar</button>
  </div>
</div>
```

## What to Avoid

- **Exportación solo contextual (variante B):** descubrir los 4 documentos exigía conocer las 4 pantallas; el funcionario nuevo no sabe qué existe.
- **Diálogo de opciones al descargar:** si el selector de la ficha basta, no hay segundo paso.
- **Gráficos decorativos en las fichas:** la descripción llana + formato bastan; el documento ya contiene el contenido validado (cifra titular, tablas por banda).

## Origin
Synthesized from sketch: 013. Source: `sources/013-exportacion/`
(Pulse «Descargar» en la maqueta para ver el estado de generación y el toast de éxito.)
