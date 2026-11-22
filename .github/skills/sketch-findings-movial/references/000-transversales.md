# Transversales (aplican a todo el tablero)

## Design Decisions

### Tooltips educativos en encabezados (patrón pedido explícitamente por la usuaria)

- TODOS los encabezados de columna que puedan confundir llevan tooltip al hover: **#** ("Posición según la regla de priorización: motociclista primero, luego PET de menor a mayor"), **PET** ("tiempo en segundos que faltó para una colisión. Entre más pequeño el número, más cerca estuvo el accidente. Ej.: 0,74 s"), **Severidad** ("Bandas según el PET — Crítico: menos de 1 s · Alto: 1 a 3 s · Moderado: 3 a 5 s"), **Fijar** ("el tablero muestra solo esta intersección. Se guarda en este navegador"), **Ver** ("Haga clic en la fila para ver la explicación completa y el video"), **Franja** ("mañana 6–12 h, tarde 12–18 h, noche 18–6 h. Útil para programar operativos").
- Estilo: caja oscura `#0F2340`, texto blanco 12 px, aparece bajo el elemento; el encabezado con tooltip lleva subrayado punteado y cursor `help`.
- Los encabezados autoexplicativos (Intersección, Actores, Fecha · hora) NO llevan tooltip.

### Ayudas de clic — combinación 1+2+3 (decisión del sketch 002b)

1. **Coach-mark de primera visita:** aviso 💡 con flecha apuntando a la tabla — "Haga clic en cualquier evento para ver por qué es prioritaria y el video" + botón "Entendido". Se muestra UNA sola vez (localStorage) — en los sketches se muestra en cada carga para evaluarlo.
2. **Flecha "Ver" en cada fila:** columna con chevron › que se anima al hover (translateX(2px)), con tooltip.
3. **Texto de ayuda bajo el título:** "Haga clic en cualquier evento para ver por qué es prioritaria y su video."
- La usuaria confirmó las TRES combinadas: el coach enseña una vez, la flecha recuerda en cada fila, el texto es red de seguridad.

### Fijar intersección (D-17/D-18)

- **FIJAR es SIEMPRE la ÚLTIMA columna** (recordatorio repetido de la usuaria, verificado en los 3 sketches).
- Estrella ☆/★ que alterna; al fijar, el tablero muestra solo esa intersección; persistencia en **localStorage** (sin login en Fase 2).
- Orden de columnas final del tablero: `# · PET · Severidad · Intersección · Actores · Fecha · hora → [¿Por qué?/acción] → Ver → Fijar`.

### Estados vacíos (D-08)

- **BD sin cargar:** "No se han presentado eventos en las intersecciones. Verifique que la base de datos esté correctamente enlazada y cargada." + botón "Ir a administración".
- **Filtros sin resultados:** "Ningún evento coincide con los filtros" + botón "Limpiar filtros".

### Honestidad de datos (D-12/D-14)

- Mensaje **"DATOS SIMULADOS"** en la explicación de cada prioridad (lee `es_simulado`); desaparece solo con la BD real.
- Lenguaje no técnico: "casi-accidente" (no "near-miss"), PET con coma decimal, bandas "crítico/alto/moderado", NUNCA el término "KPI".
- Clips marcados **"CLIP DE DEMOSTRACIÓN"** (marca de agua roja sobre el video); evento sin video: "Video no disponible para este evento" en el lugar del video (D-07).

## CSS Patterns

```css
/* Tooltip educativo (caja oscura bajo el encabezado) */
[data-tip]{cursor:help;}
thead th[data-tip]{text-decoration:underline dotted #7a869e;text-underline-offset:3px;}
#tipbox{position:fixed;z-index:9997;background:#0f2340;color:#fff;font-size:12px;line-height:1.5;
  padding:10px 12px;border-radius:8px;box-shadow:0 8px 28px rgba(15,35,64,.14);max-width:280px;}

/* Flecha Ver con animación al hover */
.ver-cell{text-align:center;color:#146356;font-weight:700;font-size:15px;}
.ver-cell span{display:inline-block;transition:transform .15s ease;}
tr.ev:hover .ver-cell span{transform:translateX(2px);}

/* Coach-mark de primera visita */
#coachmark{display:none;align-items:flex-start;gap:10px;background:#e4f2ee;
  border:1px solid #146356;border-radius:10px;padding:10px 14px;margin-bottom:12px;
  font-size:13px;color:#146356;position:relative;}
#coachmark.visible{display:flex;}
#coachmark .cm-arrow{position:absolute;top:100%;left:64px;border:9px solid transparent;
  border-top-color:#146356;}
```

## HTML Structures

```html
<!-- Encabezados con tooltip (Fijar SIEMPRE última) -->
<thead><tr>
  <th data-tip="Posición según la regla de priorización: motociclista primero, luego PET de menor a mayor.">#</th>
  <th data-tip="PET — tiempo en segundos que faltó para una colisión. Entre más pequeño el número, más cerca estuvo el accidente. Ej.: 0,74 s.">PET</th>
  <th data-tip="Bandas según el PET — Crítico: menos de 1 s · Alto: 1 a 3 s · Moderado: 3 a 5 s.">Severidad</th>
  <th>Intersección</th><th>Actores</th><th>Fecha · hora</th>
  <th data-tip="Haga clic en la fila para ver la explicación completa y el video.">Ver</th>
  <th data-tip="Fijar: el tablero muestra solo esta intersección. La fijación se guarda en este navegador.">Fijar</th>
</tr></thead>

<!-- Estado vacío BD sin cargar (D-08) -->
<div class="empty">
  <div class="icon">📡</div>
  <h3>No se han presentado eventos en las intersecciones</h3>
  <p>Verifique que la base de datos esté correctamente enlazada y cargada.</p>
  <button>Ir a administración</button>
</div>
```

## What to Avoid

- **Encabezados sin ayuda:** PET/Severidad/Fijar/Ver sin tooltip confunden al usuario no técnico.
- **Fijar en posición intermedia:** la usuaria lo corrigió dos veces; siempre última columna.
- **Solo un mecanismo de ayuda al clic:** la combinación 1+2+3 es la validada.
- **Jerga técnica en tooltips o estados:** lenguaje de funcionario, no de desarrollador.

## Origin

Synthesized from sketches: 001, 002, 002b (ayudas-clic), 003
Source files available in: sources/001-lista-y-tarjeta/, sources/002-explicacion-prioridad/, sources/003-kpis-encabezado/
