---
sketch: 012
name: admin-usuarios
question: "¿Cómo administra el rol administración usuarios y roles (crear/desactivar, asignar rol) con la tabla densa heredada?"
winner: "A"
tags: [admin, usuarios, roles, fase-5]
---

# Sketch 012: Administración de usuarios y roles

## Design Question
La pantalla que vive detrás de la tarjeta «👥 Usuarios y roles» del sketch 011: ¿cómo crea, edita y desactiva el rol administración usuarios y sus 4 roles, sin tocar código y sin romper la trazabilidad (desactivar nunca borra el historial)?

## How to View
open .planning/sketches/012-admin-usuarios/index.html

## Variants
- **A: Tabla + formulario en modal** — tabla densa heredada del tablero; el alta/edición vive en un modal con selector de rol como tarjetas-radio con descripción de qué puede hacer cada rol. La fila lleva estado, último ingreso y acciones (Editar / Restablecer / Desactivar).
- **B: Tabla + edición en línea** — el rol se cambia con un desplegable en la misma fila y se guarda solo con destello verde de confirmación. Cero clics de más; riesgo de cambios accidentales.
- **C: Tarjeta por usuario** — una tarjeta por persona con rol, estado y acciones. Más aire y contexto, pero rompe con el estándar de tabla densa del sistema.

## What to Look For
- Pruebe **«+ Nuevo usuario»** en A: validación de campos y selector de rol como tarjetas-radio — ¿la descripción de cada rol evita asignar el rol equivocado?
- En B: cambie el rol de un usuario con el desplegable — ¿el guardado automático con destello inspira confianza o desconfianza?
- **Desactivar** pide confirmación y explica que el historial se conserva — ¿es suficiente garantía para una administración pública?
- La columna «Último ingreso» ayuda a detectar cuentas muertas — ¿vale la pena el espacio?
