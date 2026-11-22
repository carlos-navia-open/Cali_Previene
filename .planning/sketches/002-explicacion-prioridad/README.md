---
sketch: 002
name: explicacion-prioridad
question: "¿Dónde vive la explicación completa de cada prioridad (fuente, periodo, criterio, Datos simulados) y qué forma toma el mini-resumen de franja crítica? (S-03, S-05)"
winner: "D + ayudas 1+2+3"
tags: [explicación, detalle, transparencia]
---

# Sketch 002: Explicación de la prioridad

## Design Question
S-03 — ¿Dónde aparece la explicación completa (D-13: fuente + periodo + criterio + "Datos simulados" + limitaciones)?
S-05 — ¿Qué forma toma el mini-resumen de franja crítica (D-11)?

## How to View
Abrir `.planning/sketches/002-explicacion-prioridad/index.html` en el navegador.

**Al abrir se muestra directamente la GANADORA (D)** con la combinación ganadora de ayudas de clic (1+2+3) activa: texto de ayuda, flecha "Ver" en cada fila y coach-mark de bienvenida. Las variantes A, B y C quedan accesibles por las pestañas para referencia.

## Variants

- **A: Acordeón por fila** — Tabla limpia; cada fila tiene el botón "¿Por qué es prioritaria?" que despliega la explicación debajo. Solo una abierta a la vez (clic en la fila también funciona).
- **B: Siempre visible** — Cada evento lleva su explicación desplegada, sin clics. Máxima transparencia (PRIOR-02 a la vista), menor densidad.
- **C: Panel lateral fijo** — Tabla pura; al hacer clic, el panel derecho muestra la explicación completa + vista previa del video. El panel es sticky (acompaña el scroll).
- **D: Síntesis A+C (máscara + panel centrado)** — Tabla limpia como en A; al hacer clic en el registro, una capa cubre la pantalla y aparece **centrado** el panel con la explicación completa de C (video al costado de la explicación), **cabe completo en pantalla sin scroll**. Cierra con clic en la capa, ✕ o Esc.

## What to Look For

1. **PRIOR-02 completo:** la explicación muestra fuente, periodo, criterio aplicado en lenguaje llano, mensaje **DATOS SIMULADOS** (D-12), recurrencia y limitaciones.
2. **Costo/beneficio:** A equilibra densidad y transparencia; B lo muestra todo pero ocupa ~el doble; C mantiene la tabla intacta y añade el video.
3. **Franja crítica (S-05):** banda destacada arriba con "Franja más crítica: …" — pruebe el botón "Cambiar mes" para ver cómo cambia. Pase el cursor por la banda: hay tooltip que la explica.
4. **Coherencia:** al cambiar de mes, el periodo dentro de cada explicación se actualiza.
5. En C, el clic en la estrella ☆ no abre el panel; solo el clic en el evento.
6. En D, la máscara bloquea la tabla de fondo: mientras está abierta no se puede interactuar con las filas (comportamiento de modal ligero).
7. **Ayudas para indicar el clic** (botones de demo arriba, combinables):
   - **1 · Texto de ayuda:** línea bajo el título "Haga clic en cualquier evento para ver por qué es prioritaria y su video".
   - **2 · Flecha en la fila:** columna "Ver" con chevron › en C y D (con tooltip), que se anima al pasar el cursor.
   - **3 · Coach-mark primera visita:** aviso 💡 con flecha sobre la tabla, se cierra con "Entendido" y no vuelve a aparecer (localStorage). El botón de demo lo re-muestra.

## Decisiones tomadas en la revisión (2026-11-18)

- **S-03 resuelto — GANADOR: Variante D (síntesis A+C):** máscara de pantalla + panel centrado con la explicación completa de C (video al costado), cabe completo sin scroll; cierre con ✕, Esc o clic en la capa. A y C se conservan en el sketch para referencia.
- **S-05 resuelto:** franja crítica como **banda destacada** arriba del tablero (opción confirmada por la usuaria).
- **Ayudas de clic — COMBINACIÓN 1+2+3 confirmada** (vista comparativa en `ayudas-clic.html`): coach-mark de primera visita + flecha "Ver" en cada fila + texto de ayuda bajo el título. **En el sketch, la D abre por defecto con las tres ayudas activas** (el coach-mark se muestra en cada carga para poder evaluarlo; en la aplicación real aparecerá solo la primera vez).
- **Tooltips de encabezados:** presentes en las 4 variantes (patrón validado en sketch 001, recordatorio explícito de la usuaria).
- **Orden de columnas final (confirmado por la usuaria):** `# · PET · Severidad · Intersección · Actores · Fecha · hora → [¿Por qué?] → Ver → Fijar` — **Fijar siempre es la ÚLTIMA columna**; "Ver" (flecha ›) la precede cuando está activa. Al ocultar la flecha, Fijar sigue siendo la última.
- **Cierre del sketch:** la usuaria confirmó "listo el sketch 002 quedó listo" (2026-11-18).
- Validación previa de cada presentación: 0 errores de consola; panel medido (359 px, sin scroll); cierres con Esc/✕/capa verificados.

## Capturas de referencia

- `captura-A.png`, `captura-B.png`, `captura-C.png`, `captura-D.png` (panel centrado), `captura-D-inicial.png` (estado inicial: D + ayudas activas), `captura-D-ayudas.png` (coach-mark + flechas).
