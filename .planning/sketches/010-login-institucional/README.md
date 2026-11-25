---
sketch: 010
name: login-institucional
question: "¿Cómo se ve y se siente la puerta de acceso institucional (ROLE-01): dónde vive la marca, el aviso de datos simulados y la nota de Ley 1581?"
winner: "B"
tags: [login, roles, institucional, fase-5]
---

# Sketch 010: Login institucional

## Design Question
¿Cómo se siente la puerta de acceso de Cali Previene para funcionarios de la Secretaría y personal de ENRUTA? Tres formas de resolver la misma obligación: presencia institucional sobria, marcación clara de **DATOS SIMULADOS · PILOTO** y nota de **Ley 1581 de 2012 (habeas data)**, sin contaminar la vista.

## How to View
open .planning/sketches/010-login-institucional/index.html

## Variants
- **A: Panel lateral tinta** — pantalla dividida: panel izquierdo en tinta `#0F2340` con marca, misión y avisos; formulario a la derecha sobre fondo nube. Máxima presencia institucional.
- **B: Tarjeta centrada** — tarjeta clásica centrada sobre fondo nube con marca arriba y avisos como pie bajo la tarjeta. El camino más discreto (y el más fácil con Bootstrap).
- **C: Banda institucional** — banda superior estilo portal de entidad (marca + aviso a la derecha), marca grande al centro y formulario debajo; avisos en pie de página fijo.

## What to Look For
- ¿Dónde queda mejor el aviso **DATOS SIMULADOS · PILOTO** sin parecer decoración?
- ¿La nota de Ley 1581 se lee como salvaguarda seria o como letra pequeña que nadie lee?
- ¿Cuál transmite "sistema oficial de la Secretaría" sin sentirse frío?
- Estados: validación de campos vacíos, credenciales incorrectas (escriba `error` como contraseña), carga y éxito.
- Probar las vistas Teléfono/Tablet de la barra de herramientas: la variante A colapsa a una sola columna.
