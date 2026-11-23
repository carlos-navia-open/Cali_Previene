# Seguimiento por estados (pantalla 6 de Fase 4)

## Design Decisions

**Ganadora: Variante D — síntesis A+B+C** (validada con la usuaria, 2026-11-22).

Tres capas que trabajan juntas sobre la tabla densa ganadora (001) — la tabla nunca cambia de forma:

1. **Pestañas de estado con contador** (de A): navegación por estado (D-08) sobre la misma tabla. "Vencida" va SEGUNDA (no sigue el orden del enum) — es la vista operativa que manda; su contador va naranja. Los contadores van en IBM Plex Mono.
2. **Vista "Todas" agrupada por estado** (de C): filas de encabezado de grupo ordenadas por URGENCIA — vencido primero con fondo naranja suave; así el vencido nunca se pierde al hacer scroll. "Anulada" vive al final (estado no operativo).
3. **Fila vencida destacada** (de B): banda lateral naranja (inset box-shadow) + tag "▲ N días vencido" bajo la fecha objetivo.

- Columnas de EXEC-03 siempre visibles: intersección (+ recomendación · versión), PET, responsable, fecha objetivo, próxima revisión, estado.
- KPIs de encabezado con contador de vencidos en naranja (`.kpi.alerta`).
- Al hacer clic en un caso se abre su pantalla del evento.
- La leyenda al pie explica "Vencida = fecha objetivo pasada sin registrar ejecución".

## CSS Patterns

```css
/* Pestañas de estado con contador */
.tab-est { display:inline-flex; align-items:center; gap:7px; font-size:var(--text-sm);
  padding:7px 14px; border-radius:var(--radius-md); border:1px solid var(--color-border);
  background:var(--color-surface); color:var(--color-text-muted); cursor:pointer; }
.tab-est.on { background:var(--color-text); border-color:var(--color-text); color:#fff; font-weight:600; }
.tab-est .cnt { font-family:var(--font-mono); font-size:var(--text-xs);
  background:#eef1f6; border-radius:var(--radius-full); padding:1px 7px; }
.tab-est .cnt.alerta { background:var(--color-warning-soft); color:var(--color-warning); font-weight:700; }

/* Filas de grupo por estado (vista "Todas") */
.grupo-estado td { padding:8px 14px; font-size:var(--text-xs); font-weight:700;
  text-transform:uppercase; letter-spacing:0.05em; background:#fafbfd;
  border-top:1px solid var(--color-border); }
.grupo-estado.venc-grupo td { background:var(--color-warning-soft); color:var(--color-warning); }

/* Fila vencida: banda lateral naranja */
tr.fila-venc { box-shadow: inset 3px 0 0 var(--color-warning); }
tr.fila-venc td:first-child { padding-left:11px; }

/* Fecha vencida + tag de días */
.fecha.vencida { color:var(--color-warning); font-weight:600; }
.fecha .tag-venc { display:block; font-size:var(--text-xs); font-weight:700; }
```

Pills del enum completo (la ampliación de Fase 4 sobre las de 005): **En curso** azul `#e8eef8`/`#1d4f9c`, **Seguimiento** success-soft, **Vencida** warning-soft, **Cerrada** gris `#eef1f6`, **Anulada** borde punteado gris.

## HTML Structures

```html
<div class="tabs-estado">
  <button class="tab-est on">Todas <span class="cnt">8</span></button>
  <button class="tab-est venc">● Vencida <span class="cnt alerta">1</span></button>
  <button class="tab-est">Decidida <span class="cnt">2</span></button>
  <!-- ... -->
</div>
<table>
  <tr class="grupo-estado venc-grupo"><td colspan="6">● Vencida — exige atención hoy <span class="cnt">1 caso</span></td></tr>
  <tr class="fila-venc">
    <td class="inter">Calle 5 - Carrera 70<span class="sub">Señalización v. y h. · v1</span></td>
    <td class="pet">0,74<small>s</small></td>
    <td>Sgto. L. Caicedo</td>
    <td class="fecha vencida">18 nov 2026<span class="tag-venc">▲ 4 días vencido</span></td>
    <td class="fecha">—</td>
    <td><span class="pill venc"><span class="d"></span>Vencida</span></td>
  </tr>
</table>
```

## What to Avoid

- **Kanban de columnas por estado (B pura):** comprime la información (sin responsable ni revisión a la vista), "Anulada" no tiene lugar natural y el patrón es ajeno a la tabla densa validada.
- **Grupos sin jerarquía de urgencia:** el vencido debe ir PRIMERO en "Todas", no mezclado por orden alfabético o del enum.
- **Ocultar el vencido solo tras su pestaña:** en la vista operativa "Todas" debe verse sin navegar.

## Origin

Synthesized from sketch: 007 (variantes A: pestañas, B: kanban, C: agrupada, D: síntesis ganadora)
Source files available in: sources/007-seguimiento-estados/
