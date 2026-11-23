# Registro de ejecución con evidencia (EXEC-01/02)

## Design Decisions

- **Ganador: Variante B — pantalla enfocada.** Una **tarjeta única y compacta** a la que se llega desde el seguimiento con el botón **"Registrar ejecución"** de la fila. Máxima concentración en la tarea — para quien está en campo con la evidencia en la mano.
- **Reglas de la usuaria (ajustes sobre EXEC-01):**
  - La **nota de ejecución es OBLIGATORIA** (no opcional).
  - Debe cargarse **MÍNIMO 1 foto** — el formulario no se envía sin ella.
  - El **documento oficial es complementario** (adjunto opcional).
- **Campos del formulario:** nota de ejecución (textarea, obligatoria), fecha real de ejecución (`type=date`, obligatoria), próxima revisión (`type=date`, opcional — EXEC-03), zona de arrastre para fotos + documento oficial.
- **Transición de estado (EXEC-02):** al registrar, el caso pasa a **● Seguimiento**; el bloque de éxito lo dice en llano y añade que **la ventana "después" del comparativo arranca desde hoy**. La tarjeta muestra el estado destino ANTES de registrar ("● Seguimiento al registrar").
- La zona de arrastre nombra lo que se espera: **"Arrastra aquí las fotos de la intervención (mínimo 1) y el documento oficial si aplica"**.
- Los archivos adjuntos se muestran como **chips con miniatura** (imagen o PDF) y se quitan con ✕.

## CSS Patterns

```css
/* Tarjeta enfocada centrada */
.foco-wrap { max-width: 620px; margin: 0 auto; }
.foco-head { padding: 16px 22px; border-bottom: 1px solid var(--color-border); background: #fafbfd; }

/* Zona de arrastre */
.dropzone {
  border: 1.5px dashed #b6c0d2; border-radius: var(--radius-md);
  background: #fafbfd; padding: 18px 16px; text-align: center;
  font-size: var(--text-sm); color: var(--color-text-muted); cursor: pointer;
}
.dropzone:hover { border-color: var(--color-primary); color: var(--color-primary); background: var(--color-primary-soft); }

/* Chips de archivos adjuntos */
.archivo {
  display: inline-flex; align-items: center; gap: 7px;
  font-size: var(--text-xs); font-weight: 600;
  background: #eef1f6; border: 1px solid var(--color-border);
  border-radius: var(--radius-full); padding: 4px 10px;
}
.archivo .thumb {
  width: 22px; height: 22px; border-radius: 4px;
  background: linear-gradient(135deg, #c5ded7, #8fb8ae);  /* imagen */
  display: inline-flex; align-items: center; justify-content: center;
  font-size: 10px; color: #fff;
}
.archivo.pdf .thumb { background: linear-gradient(135deg, #c7402f, #9a3527); }  /* documento oficial */
.archivo .quitar:hover { color: var(--color-danger); }

/* Campos: grid 2 columnas, foco visible */
.campos { display: grid; grid-template-columns: 1fr 1fr; gap: 12px 16px; }
.campo label { font-size: var(--text-xs); font-weight: 700; color: var(--color-text-muted); margin-bottom: 4px; }
.campo input:focus-visible, .campo textarea:focus-visible {
  border-color: var(--color-focus); box-shadow: 0 0 0 3px rgba(26, 115, 232, 0.18);
}

/* Bloque de éxito (EXEC-02) */
.exito .ico {
  width: 44px; height: 44px; border-radius: var(--radius-full);
  background: var(--color-success-soft); color: var(--color-success);
  font-size: 20px; font-weight: 700; display: inline-flex; align-items: center; justify-content: center;
}
```

## HTML Structures

```html
<div class="foco-head">
  <h2>Registrar ejecución</h2>
  <div class="sub">Carrera 56 - Calle 9 · Mejorar temporizador del semáforo · v1</div>
  <span class="pill dec"><span class="d"></span>Decidida</span> Objetivo: 5 dic 2026
</div>
<!-- dropzone (mínimo 1 foto, doc oficial si aplica) + chips de archivos -->
<label>Nota de ejecución <span style="color:var(--color-danger)">*</span></label>
<label>Fecha real de ejecución <span style="color:var(--color-danger)">*</span></label>
<!-- pie: <span class="pill seguim">Seguimiento</span> al registrar | [Registrar ejecución] -->
<!-- tras el POST: .exito con "El caso pasó a ● Seguimiento. La ventana 'después' del comparativo arranca desde hoy." -->
```

## What to Avoid

- **Paso 4 dentro de la pantalla del evento (A):** la página del evento crece con el tiempo y el ejecutor debe hacer scroll hasta su formulario; rompe la separación decide/ejecuta.
- **Panel lateral junto a la tabla (C):** panel estrecho incomodo para revisar fotos grandes y colapsa mal en móvil (misma familia del "no tarjetas" que la usuaria ya descartó).
- **NO prellenar ni marcar como opcional la nota:** la usuaria fue explícita — nota obligatoria y ≥1 foto, sin excepciones.
- Nunca registrar sin fecha real de ejecución (es la que abre la ventana "después" del comparativo).

## Origin
Synthesized from sketch: 008
Source files available in: sources/008-registro-ejecucion/
