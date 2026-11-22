# Explicación de la prioridad (S-03, S-05)

## Design Decisions

- **Ganador: Variante D — síntesis A+C** pedida por la usuaria: la tabla queda limpia como en A; al hacer **clic en el registro**, una **máscara de pantalla** aparece y el panel con la explicación completa se muestra **centrado** (la usuaria pidió explícitamente centrado, tras probar también "sale por la derecha").
- **El panel cabe completo SIN scroll** (requisito de la usuaria): el video va **al costado** de la explicación en dos columnas (210px + 1fr) para compactar; verificado: 359 px de contenido, todo en viewport.
- **Contenido completo de la explicación (D-13, PRIOR-02):** etiqueta **"DATOS SIMULADOS"** (D-12 — sustituye a cualquier "nivel de confianza"; desaparece sola con la BD real) + Fuente + Periodo + Criterio aplicado en lenguaje llano + Recurrencia + Limitaciones.
- **Cierre triple:** tecla **Esc**, botón ✕ y clic sobre la capa exterior. Los tres funcionando.
- **La máscara bloquea la tabla de fondo** (modal ligero): mientras está abierta no se puede interactuar con las filas.
- **Franja crítica como banda destacada (S-05):** chip cálido arriba del tablero — "🕐 Franja más crítica: tarde (14–18 h)" — cambia con el mes/filtros y lleva tooltip explicativo.

## CSS Patterns

```css
/* Máscara de pantalla + panel centrado */
.mask-table{position:fixed;inset:0;z-index:20;background:rgba(15,35,64,.5);
  backdrop-filter:blur(2px);display:none;align-items:center;justify-content:center;padding:20px;}
.mask-table.open{display:flex;}
.mask-card{background:#fff;border-radius:14px;box-shadow:0 8px 28px rgba(15,35,64,.14);
  width:min(680px,94vw);max-height:92vh;padding:18px 22px;overflow-y:auto;
  animation:maskIn .18s ease;display:flex;flex-direction:column;gap:10px;}
@keyframes maskIn{from{opacity:0;transform:translateY(10px) scale(.98);}to{opacity:1;transform:none;}}

/* Video al costado de la explicación (cabe sin scroll) */
.mc-body{display:grid;grid-template-columns:210px 1fr;gap:14px;align-items:start;}
@media (max-width:640px){.mc-body{grid-template-columns:1fr;}}

/* Etiqueta de honestidad (D-12) */
.sim-tag{display:inline-block;font-family:'IBM Plex Mono',monospace;font-size:10.5px;
  color:#9a7b0a;border:1px solid #ecd9a0;background:#faf3d9;border-radius:9999px;padding:3px 9px;}

/* Franja crítica destacada (S-05) */
.franja-strip{display:inline-flex;align-items:center;gap:8px;background:#faf3d9;color:#9a7b0a;
  border:1px solid #ecd9a0;border-radius:10px;padding:8px 14px;font-size:13px;font-weight:600;}
```

## HTML Structures

```html
<!-- Panel centrado: video al costado de la explicación -->
<div class="mask-table" id="mask">
  <div class="mask-card" role="dialog" aria-modal="true">
    <div class="mc-head">
      <div><span class="mc-id">EV-2026-0912</span><h3>Carrera 56 - Calle 9</h3></div>
      <button class="mask-close" aria-label="Cerrar">✕</button>
    </div>
    <div class="mc-pet"><span class="pet-num p-critico">0,74 s</span>
      <span class="banda b-critico"><span class="dot"></span>Crítico</span></div>
    <div class="mc-body">
      <div class="sp-video"><div class="play">▶</div><div class="wm">CLIP DE DEMOSTRACIÓN</div></div>
      <div class="exp-grid">
        <div class="full"><span class="sim-tag">DATOS SIMULADOS</span></div>
        <div><b>Fuente:</b> Plataforma central CGM Cali y analítica de tráfico (simulada)</div>
        <div><b>Periodo:</b> Octubre 2026</div>
        <div class="full"><b>Criterio aplicado:</b> motociclista prioritario → PET ascendente → recurrencia</div>
        <div><b>Recurrencia:</b> 3 evento(s) en el periodo</div>
        <div><b>Limitación:</b> cobertura de cámaras limitada al piloto</div>
      </div>
    </div>
    <div class="mask-hint">Cierre con la ✕, la tecla Esc o haciendo clic sobre la capa.</div>
  </div>
</div>
```

## What to Avoid

- **Panel por la derecha:** probado y reemplazado por panel centrado (petición explícita de la usuaria).
- **Scroll dentro del panel:** la usuaria lo pidió sin scroll; compacter con video al costado.
- **Acordeón por fila (A) o explicación siempre visible (B):** quedaron como variantes de referencia, no ganadoras.
- **"Nivel de confianza" Alto/Medio/Bajo:** sustituido por el mensaje "DATOS SIMULADOS" (decisión D-12 del usuario).

## Origin

Synthesized from sketches: 002 (incluye 002b ayudas-clic)
Source files available in: sources/002-explicacion-prioridad/
