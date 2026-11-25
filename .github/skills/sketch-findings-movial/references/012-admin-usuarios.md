# Administración de usuarios y roles (Fase 5)

## Design Decisions

**Ganadora: A — tabla densa + formulario en modal.** Mantiene el estándar de tabla densa del sistema; el alta/edición vive en modal para no mezclar lectura y escritura. La edición en línea (B, desplegable con guardado automático) se rechazó por riesgo de cambios accidentales en una administración pública; las tarjetas por usuario (C) rompen la densidad ganadora del sketch 001.

- **Tabla:** Usuario (avatar iniciales + nombre + correo en Plex Mono) · Rol (tag de color por rol) · Estado (Activo/Inactivo) · Último ingreso · Acciones.
- **Tags de rol con color semántico suave:** consulta gris neutro, decisión teal (`--color-primary-soft`), operación naranja (`--color-warning-soft`), administración rojo (`--color-danger-soft`) — el color aquí comunica nivel de privilegio, coherente con "el color solo significa".
- **Selector de rol como tarjetas-radio (clave de la ganadora):** en el modal, cada rol es una tarjeta clicable con **nombre + descripción de qué puede hacer** ("Operación — Registra ejecución con evidencia de sus casos"). Evita asignar el rol equivocado sin necesidad de documentación externa. Grid 2×2.
- **Desactivar ≠ borrar:** confirmación que explica explícitamente "No podrá ingresar; su historial (decisiones y ejecuciones) se conserva". El usuario inactivo se ve tachado y gris con acción "Reactivar". Trazabilidad institucional intacta.
- **Restablecer contraseña:** acción por fila ("Se envía un enlace…"); conecta con el toast del login ("la restablece el administrador").
- **Columna "Último ingreso":** detecta cuentas muertas — valiosa para la salvaguarda Ley 1581 (mínimo dato necesario).

## CSS Patterns

```css
/* Tag de rol por privilegio */
.rol-tag { display: inline-flex; align-items: center; gap: 6px; font-size: 12px;
  font-weight: 700; padding: 3px 10px; border-radius: 9999px; }
.rol-tag.consulta { background: #f1f3f7; color: var(--color-text-muted); }
.rol-tag.decision { background: var(--color-primary-soft); color: var(--color-primary); }
.rol-tag.operacion { background: var(--color-warning-soft); color: var(--color-warning); }
.rol-tag.administracion { background: var(--color-danger-soft); color: var(--color-danger); }

/* Usuario inactivo: tachado, no desaparece */
.persona.inactivo .nombre { color: var(--color-text-soft); text-decoration: line-through; }
.persona.inactivo .avatar { background: #a7b0c2; }

/* Tarjetas-radio de rol en el modal */
.roles-radio { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.rol-op.on { border-color: var(--color-primary); background: var(--color-primary-soft);
  box-shadow: 0 0 0 1px var(--color-primary); }
```

## HTML Structures

```html
<div class="velo"> <!-- fixed, rgba(15,35,64,.42) -->
  <div class="modal">
    <h2>Nuevo usuario</h2>
    <!-- nombre + correo institucional -->
    <div class="roles-radio">
      <button class="rol-op"><span class="r-nombre">…</span><span class="r-desc">qué puede hacer</span></button>
      × 4 roles
    </div>
    <div class="pie-modal"><button>Cancelar</button><button class="btn-a">Crear usuario</button></div>
  </div>
</div>
```

## What to Avoid

- **Edición de rol en línea con autoguardado (variante B):** un clic accidental cambia privilegios sin fricción; en roles, la fricción es una característica.
- **Tarjetas por usuario (variante C):** desperdicia densidad; la tabla ya es el patrón validado del sistema.
- **Borrar usuarios:** nunca; solo desactivar preservando historial (decisiones y ejecuciones quedan asociadas a la persona).

## Origin
Synthesized from sketch: 012. Source: `sources/012-admin-usuarios/`
(Pruebe «+ Nuevo usuario» y la validación del modal en la maqueta.)
