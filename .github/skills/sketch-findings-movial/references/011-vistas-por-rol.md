# Vistas por rol (Fase 5)

## Design Decisions

**Ganadora: D — síntesis propuesta por la usuaria.** Base de la variante A (menú adaptado al rol + chip de identidad) + el panel de tarjetas de administración de la variante C como sección «Administración».

- **Lo prohibido ni aparece:** el menú solo muestra las secciones del rol. El rol operación ni siquiera ve «Tablero» — ve «Mis casos». No hay menús bloqueados ni candados (la variante B con 🔒 + tooltip se rechazó: sensación de "puertas cerradas").
- **Chip de identidad siempre visible** en la barra superior: avatar con iniciales (fondo tinta, texto blanco) + nombre + tag de rol (`--color-primary-soft` fondo, `--color-primary` texto). Responde "¿quién soy y qué puedo hacer?" sin clics.
- **Aterrizaje natural por rol:** consulta/decisión → Tablero (decisión con acciones, consulta solo lectura); operación → «Mis casos»; administración → panel de Administración (con Tablero/Seguimiento igualmente alcanzables del menú).
- **Panel de administración = 4 tarjetas:** 👥 Usuarios y roles · 📋 Catálogo de recomendaciones · 🎚️ Parámetros y bandas · 📄 Exportar documentos. Cada tarjeta: icono + título + descripción de una línea; hover con borde teal y elevación. Es la única superficie de "tarjetas grandes" del sistema — se justifica como menú de secciones, no como lista de datos.
- **«Mis casos» (operación):** nota explicativa ("Ves solo los casos de ejecución asignados a tu usuario…") + tabla densa con estado y plazo. Botones: "Registrar ejecución" (caso propio) / "Ver evidencia" (ya ejecutado).
- **Menú real, no decorativo:** Tablero ↔ Seguimiento ↔ Administración navegan de verdad; secciones de fase futura muestran toast.

## CSS Patterns

```css
/* Barra superior con chip de identidad */
.topbar { display: flex; align-items: center; gap: 18px; padding: 12px 20px;
  border-bottom: 1px solid var(--color-border); }
.quien { margin-left: auto; display: flex; align-items: center; gap: 9px; }
.avatar { width: 30px; height: 30px; border-radius: 9999px; background: var(--color-text);
  color: #fff; font: 700 12px var(--font-display); display: flex;
  align-items: center; justify-content: center; }
.rol-tag { font-size: 12px; color: var(--color-primary); background: var(--color-primary-soft);
  border-radius: 9999px; padding: 1px 8px; font-weight: 700; }

/* Tarjetas del panel de administración */
.tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; }
.tile { border: 1px solid var(--color-border); border-radius: 10px; padding: 16px;
  cursor: pointer; transition: all .15s ease; }
.tile:hover { border-color: var(--color-primary); box-shadow: var(--shadow-sm); transform: translateY(-1px); }
```

## HTML Structures

```html
<div class="topbar">
  <span class="marca">Cali Previene</span>
  <nav class="menu"><!-- SOLO las secciones del rol --></nav>
  <div class="quien"><div class="avatar">SM</div>
    <div><div class="nombre">Sofía Márquez</div><span class="rol-tag">Administración</span></div></div>
</div>
```

## What to Avoid

- **Menús bloqueados con candado (variante B):** el usuario de rol operación ve 4 secciones que no puede usar; genera frustración y consultas al admin.
- **Ocultar el chip de rol:** sin él, tras cambiar de contexto el usuario pierde la noción de qué puede hacer.
- **Acciones deshabilitadas tachadas en tablas:** el botón "Decidir" para operación simplemente no se renderiza en su vista.

## Origin
Synthesized from sketch: 011. Source: `sources/011-vistas-por-rol/`
(Use los chips «Ver como» de la maqueta para cambiar de rol.)
