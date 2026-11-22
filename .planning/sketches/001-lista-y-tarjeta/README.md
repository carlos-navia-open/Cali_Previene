---
sketch: 001
name: lista-y-tarjeta
question: "¿Cómo se ve la lista priorizada del tablero: tabla densa, tarjetas grandes o tabla→tarjetas responsive? ¿La tarjeta lleva mini-frase de criterio? (S-01, S-02)"
winner: "A"
tags: [layout, lista, tarjeta]
---

# Sketch 001: Lista y tarjeta

## Design Question
S-01 — ¿Layout de la lista priorizada: tabla densa (tipo PMV), tarjetas grandes con PET titular, o tabla→tarjetas en móvil (responsive)?
S-02 — ¿La tarjeta lleva la mini-frase de criterio ("Prioritario: motociclista · PET 0,74 s")? ¿En qué forma?

## How to View
Abrir `.planning/sketches/001-lista-y-tarjeta/index.html` en el navegador.

## Variants

- **A: Tabla densa (PMV)** — Máxima información por pantalla, escaneo rápido en escritorio; la mini-frase va como segunda línea bajo la intersección.
- **B: Tarjetas grandes** — El PET manda como cifra titular de 34 px con banda de color y borde lateral por severidad; la mini-frase aparece como chip destacado teal.
- **C: Tabla→tarjetas (responsive)** — Tabla densa en escritorio que se transforma en tarjetas bajo 900 px (usar los botones de viewport de la barra inferior para verlo).

## Decisiones tomadas en la revisión (2026-11-18)

- **S-01 resuelto — GANADOR: Variante A (tabla densa).** La usuaria descartó B (tarjetas grandes) y C (indiferenciada de A a ancho completo); el móvil se resolverá con la tabla dentro de un contenedor desplazable u otro mecanismo en implementación.
- **S-02 resuelto:** la tarjeta lleva **siempre** la mini-frase de criterio ("Sí, siempre").
- **Tooltips educativos pedidos por la usuaria:** los encabezados de columna (PET, Severidad, Franja, Video, Fijar, #) muestran ayuda al pasar el cursor — implementado en todas las variantes (PET = "tiempo en segundos que faltó para una colisión; entre más pequeño, más cerca estuvo el accidente"). Patrón a conservar en la implementación real (D-14, lenguaje no técnico).
- **Observación A vs C:** se ven iguales a ancho completo porque C *es* la tabla de A con transformación a tarjetas bajo 900 px; se agregó botón "Ver transformación (768 px)" en la variante C.

## What to Look For

1. **La cascada se entiende sin ayuda:** el evento de motociclista con PET 3,80 s va ANTES que el de automovilistas con 1,40 s (motociclista primero). ¿Se nota y se acepta, o parece un error de orden?
2. **El PET titular:** ¿la cifra grande con color por bandas (crítico <1 s / alto 1–3 s / moderado 3–5 s) comunica "qué tan cerca estuvo el accidente" de un vistazo?
3. **Jerarquía sin contaminar:** el color aparece solo en severidad y fijadas; ¿queda limpio o siente que falta/más color?
4. **Mini-frase de criterio:** alternar con el botón de demo "Mini-frase de criterio: SÍ/NO" — ¿ayuda a explicar el orden o es ruido?
5. **Fijar intersección:** la estrella ☆/★ persiste en localStorage y alimenta el filtro "Solo fijadas" (D-17/D-18).
6. **Estado vacío:** el botón de demo "Ver estado vacío" muestra el mensaje de BD sin cargar (D-08); aplicar filtros sin resultados muestra el otro vacío.
7. **Panel de detalle:** clic en cualquier fila/tarjeta abre la vista previa con video marcado "CLIP DE DEMOSTRACIÓN" y el aviso "Video no disponible" en el evento sin video (D-07).
8. **Temperatura:** probar el conmutador de temas (institucional cálido vs PMV original) — el ajuste pedido fue "no muy fría".
