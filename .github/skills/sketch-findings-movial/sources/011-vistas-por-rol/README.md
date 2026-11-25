---
sketch: 011
name: vistas-por-rol
question: "¿Cómo nota el usuario qué rol tiene y qué puede hacer en cada pantalla sin fricción (ROLE-02: operación solo ve sus casos y registra evidencia sin decidir)?"
winner: "D"
tags: [roles, permisos, tablero, fase-5]
---

# Sketch 011: Vistas por rol

## Design Question
El mismo sistema lo usan 4 roles (consulta, decisión, operación, administración). ¿Cómo se entera cada usuario de qué puede hacer — y qué NO puede hacer — sin fricción y sin sentirse castigado?

## How to View
open .planning/sketches/011-vistas-por-rol/index.html

**Interacción clave:** use los chips **«Ver como»** para cambiar de rol y ver cómo cambia la misma pantalla.

## Variants
- **A: Menú adaptado + chip de rol** — el menú solo muestra las secciones del rol (operación ni siquiera ve «Tablero»: ve «Mis casos»); el chip con nombre y rol vive siempre en la barra superior. Las acciones prohibidas ni aparecen.
- **B: Todo visible, deshabilitado** — todos ven el mismo menú; lo prohibido aparece 🔒 deshabilitado y al pasar el cursor explica por qué («Requiere rol decisión»). Descubre lo que existe, pero puede sentirse como puertas cerradas.
- **C: Aterrizaje propio por rol** — cada rol entra a su pantalla natural: operación a «Mis casos asignados», administración al panel de administración, consulta/decisión al tablero (con o sin acciones).
- **D: Síntesis A + panel admin (C)** — base de la A (menú adaptado al rol, chip de rol siempre visible, lo prohibido ni aparece) y, para el rol **administración**, el panel de tarjetas de la C (Usuarios y roles, Catálogo de recomendaciones, Parámetros y bandas, Exportar documentos) como su sección «Administración». El menú de la D navega de verdad entre Tablero / Seguimiento / Administración. Abre por defecto en Administración para ver las tarjetas.

## What to Look For
- Cambie a **Operación** en cada variante: ¿dónde se siente más claro que «solo puede registrar ejecución de SUS casos» sin leer un manual?
- El botón «Decidir» para operación: ¿mejor que no exista (A/C) o que aparezca deshabilitado con explicación (B)?
- ¿El chip de rol en la barra superior basta para saber «quién soy» en todo momento?
- En C: ¿el aterrizaje por rol (operación → sus casos) hace obvio el propósito de cada quien?
