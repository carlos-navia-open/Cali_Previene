# Lista y tarjeta (S-01, S-02)

## Design Decisions

- **Ganador: tabla densa estilo PMV (Variante A).** Descartadas las tarjetas grandes (B, protagonismo excesivo) y la tabla→tarjetas responsive (C, indiferenciada de A a ancho completo; el móvil se resuelve con contenedor desplazable en implementación).
- **La unidad es el evento** (D-01): cada fila = un casi-accidente con PET, fecha/hora, intersección y actores. NO tarjetas por intersección.
- **Mini-frase de criterio SIEMPRE visible** (S-02): bajo el nombre de la intersección, segunda línea — "Prioritario: **motociclista** · PET 0,74 s" o "Prioritario: PET 1,40 s (sin motociclista)". La usuaria la confirmó como obligatoria.
- **PET titular con color por bandas** (D-05): cifra en Space Grotesk, rojo crítico < 1 s, naranja alto 1–3 s, amarillo moderado 3–5 s. Siempre con coma decimal ("0,74 s").
- **Severidad como pill con texto + punto de color** (nunca solo color): "● Crítico".
- **La cascada se nota en el orden:** un evento de motociclista con PET 3,80 s va ANTES que uno de automovilistas con 1,40 s — el usuario debe aceptar ese orden como correcto.
- **Tooltips educativos en TODOS los encabezados** (patrón transversal, ver 000-transversales).

## CSS Patterns

```css
/* Semáforo de severidad: texto + color, nunca solo color */
.banda{display:inline-flex;align-items:center;gap:6px;font-size:11.5px;font-weight:700;
  padding:4px 10px;border-radius:9999px;letter-spacing:.02em;}
.b-critico{background:#fbeae7;color:#c7402f;}  .b-critico .dot{background:#c7402f;}
.b-alto{background:#fbeee2;color:#c2571a;}     .b-alto .dot{background:#c2571a;}
.b-moderado{background:#faf3d9;color:#9a7b0a;} .b-moderado .dot{background:#9a7b0a;}

/* PET titular */
.pet-num{font-family:'Space Grotesk',sans-serif;font-weight:700;line-height:1;white-space:nowrap;}
.p-critico{color:#c7402f;} .p-alto{color:#c2571a;} .p-moderado{color:#9a7b0a;}

/* Tabla densa */
thead th{font-size:11px;text-transform:uppercase;letter-spacing:.04em;color:#7a869e;
  font-weight:600;padding:12px 14px;border-bottom:1px solid #dfe5ee;background:#fafbfd;}
tbody tr.ev{cursor:pointer;transition:background .12s;}
tbody tr.ev:hover{background:#f7f9fc;}

/* Mini-frase de criterio (siempre visible) */
.mini-frase{font-size:12px;color:#445069;}
.mini-frase b{font-weight:600;color:#0f2340;}
```

## HTML Structures

```html
<!-- Fila de evento (columnas en orden; FIJAR SIEMPRE ÚLTIMA) -->
<tr class="ev">
  <td class="rank">1</td>
  <td><span class="pet-num p-critico">0,74 s</span></td>
  <td><span class="banda b-critico"><span class="dot"></span>Crítico</span></td>
  <td><b>Carrera 56 - Calle 9</b>
      <div class="mini-frase">Prioritario: <b>motociclista</b> · PET 0,74 s</div></td>
  <td>Motociclista vs Automóvil</td>
  <td>12 oct 2026 · 17:42</td>
  <!-- ... -->
  <td><button class="star">☆</button></td> <!-- FIJAR: última columna -->
</tr>
```

## What to Avoid

- **Tarjetas grandes por evento:** la usuaria las descartó explícitamente; la tabla densa comunica más por pantalla.
- **Tabla→tarjetas responsive como variante separada:** no aporta diferencia visible en escritorio; resolver móvil con la misma tabla.
- **Color sin texto:** la severidad lleva siempre el nombre de la banda junto al punto de color.
- **"near-miss" o jerga técnica:** "casi-accidente", PET explicado en tooltip.

## Origin

Synthesized from sketches: 001
Source files available in: sources/001-lista-y-tarjeta/
