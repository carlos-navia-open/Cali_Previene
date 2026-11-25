# Login institucional (Fase 5)

## Design Decisions

**Ganadora: B — tarjeta centrada discreta.** La puerta de acceso no necesita un panel dramático: la variante A (panel lateral en tinta con marca grande) y la C (banda estilo portal de entidad) transmitían presencia institucional pero robaban atención al formulario. La B gana por discreción y por ser el camino de menor resistencia con Bootstrap 5.

- **Marca:** escudo (SVG inline: contorno + 3 puntos del semáforo de severidad) + "Secretaría de Movilidad · Santiago de Cali" en mayúsculas pequeñas (`text-transform: uppercase; letter-spacing: 0.07em`) + "Cali Previene" en Space Grotesk 700. Todo centrado sobre la tarjeta.
- **Avisos como pie:** el badge **"DATOS SIMULADOS · PILOTO"** (fondo `--color-accent-soft`, texto `--color-accent`, punto de color) y la nota de **Ley 1581 de 2012 (habeas data)** viven BAJO la tarjeta, en texto pequeño centrado — no dentro del formulario ni como banner. Se leen como salvaguarda, no como decoración ni letra pequeña de alerta.
- **Formulario:** usuario institucional (`nombre.apellido`) + contraseña con botón mostrar/ocultar (👁/🙈). Foco visible azul `#1A73E8` con halo. Botón primario teal a ancho completo.
- **Estados:** campos vacíos → borde rojo + mensaje bajo el campo; credenciales incorrectas → aviso en `--color-danger-soft` sobre el formulario; carga → girador dentro del botón con texto "Verificando…"; éxito → nota verde "Ingresando al tablero…".
- **Nota de roles:** bajo el formulario, una línea explica que el rol (consulta/decisión/operación/administración) determina lo que cada quien puede hacer — anticipa el sketch 011.
- **"¿Olvidó su contraseña?"** → toast: la restablece el administrador (no hay flujo de auto-recuperación en el piloto).

## CSS Patterns

```css
/* Tarjeta centrada con marca arriba */
.vb { min-height: 100vh; display: flex; flex-direction: column;
      align-items: center; justify-content: center; padding: 40px 20px; }
.vb .tarjeta { max-width: 420px; background: var(--color-surface);
  border: 1px solid var(--color-border); border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md); padding: 34px 36px 28px; text-align: center; }

/* Badge de datos simulados (sobre fondo claro) */
.badge-demo.papel { background: var(--color-accent-soft); color: var(--color-accent);
  border: 1px solid #eadfa8; }  /* punto de color + texto en 0.75rem/700 */
```

## HTML Structures

```html
<div class="vb">
  <div class="tarjeta">
    <div class="inst"><!-- escudo SVG + nombre institución + h1 Cali Previene --></div>
    <form><!-- usuario + contraseña + botón Ingresar --></form>
    <button class="olvido">¿Olvidó su contraseña?</button>
    <p class="ayuda-rol">Su rol determina lo que puede hacer…</p>
  </div>
  <div class="pie">
    <span class="badge-demo papel">DATOS SIMULADOS · PILOTO</span>
    <p class="ley-1581">…Ley 1581 de 2012 (habeas data)…</p>
  </div>
</div>
```

## What to Avoid

- **Panel lateral en tinta para el login (variante A):** impresionante pero innecesaria para un piloto; además obliga a reorganizar los avisos dentro del panel oscuro.
- **Avisos dentro del formulario:** el badge de simulados compite con los campos y parece error de validación.
- **Términos técnicos:** "credenciales", "autenticación" — se usa "usuario institucional", "ingreso al sistema".

## Origin
Synthesized from sketch: 010. Source: `sources/010-login-institucional/`
(Escreva `error` como contraseña en la maqueta para ver el estado de credenciales incorrectas.)
