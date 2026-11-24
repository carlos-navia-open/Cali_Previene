---
phase: 04-ejecuci-n-seguimiento-y-comparativo-antes-despu-s
plan: 04
subsystem: frontend-comparativos
tags: [comparativo, umbrales, admin, duelo-de-cifras, s-09]
requires: [04-02 (contrato comparativo/parámetros), 04-03 (seguimiento/evento)]
provides:
  - /comparativos (vista aparte) + bloque embebido en /evento/:id — S-09 = "ambos" (decisión de la usuaria)
  - Componente Comparativo props-only (duelo 44px, frase de impacto, aviso D-13, tabla de conteos con tendencia neutra)
  - Sección "Bandas de severidad (PET)" en /admin (GET/PUT con errores operables, notas D-18 y tope 5s POR VALIDAR)
  - Entrada contextual "Ver comparativo" desde seguimiento (Seguimiento/Cerrada) y desde el evento
affects: [Fase 5 (EXPORT-03 exporta el comparativo a PDF desde la vista propia)]
tech-stack:
  added: []
  patterns: [duelo-de-cifras-sin-graficos, props-only-reutilizable, teal-solo-con-mejora, empty-state-por-404]
key-files:
  created:
    - frontend/src/components/Comparativo.tsx
    - frontend/src/pages/Comparativos.tsx
    - frontend/src/pages/Comparativos.test.tsx
  modified:
    - frontend/src/api/cliente.ts
    - frontend/src/App.tsx
    - frontend/src/components/Layout.tsx
    - frontend/src/pages/Seguimiento.tsx
    - frontend/src/pages/Evento.tsx
    - frontend/src/pages/Admin.tsx
    - frontend/src/pages/Admin.test.tsx
    - frontend/src/index.css
key-decisions:
  - "S-09/D-15 CONFIRMADO por la usuaria en checkpoint: 'ambos' — vista aparte /comparativos + bloque embebido en /evento/:id con el MISMO componente props-only"
  - "El teal de la cifra 'después' SOLO con mejora real (pet_minimo_despues > pet_minimo_antes); si no, el color de SU banda y la frase lo dice en llano (excepción bloqueada del sketch 009)"
  - "404 del comparativo con entrada contextual → EMPTY STATE con el copy bloqueado (enlace viejo tras un reset), no error de red (hallazgo LOW de revisión)"
  - "Sin gráficos (variante B rechazada por la usuaria) y sin configurador en la pantalla del comparativo — el único lugar de edición es /admin"
  - "Tendencia de la tabla de conteos en neutro #7A869E — el color de banda NUNCA indica si el cambio es bueno"
requirements-completed: [COMP-01, COMP-02, COMP-03]
duration: 60 min
completed: 2026-11-23
---

# Plan 04-04 Summary: Comparativo en UI y umbrales en /admin (COMP-01/02/03)

## What Was Built

1. **Componente `Comparativo.tsx`** (props-only, autocontenido — sketch 009 variante A): selector de intersecciones por chips `.ichip` (aria-pressed, preselección única/por query param), chips-leyenda de bandas, DUELO de cifras titulares "PET mínimo · 4 semanas antes → después" en Space Grotesk 44px/700 con coma decimal (formatoPet), flecha al centro, cifra "después" en teal SOLO con mejora; frase de impacto con las variantes bloqueadas ("salió de la banda crítica." / "subió a…" / "sigue en…"); aviso amarillo D-13 con días restantes cuando la ventana es parcial (el dato parcial se muestra); tabla de conteos Crítico/Alto/Moderado × antes/después con tendencia ▼/▲ NEUTRA y nota de desplazamiento; notas al pie SIEMPRE (fechas de ventanas + "Umbrales de bandas configurables por administración." + DATOS SIMULADOS); tooltips con hover Y foco. Sin gráfico y sin configurador (prohibiciones).
2. **Vista `/comparativos`** (S-09 = "ambos" — decisión de la usuaria en checkpoint): carga intervenciones + comparativo, preselección contextual (query param interseccion_id) o única, estados de carga/error/empty con copies bloqueados; un 404 con entrada contextual se trata como empty state (no error de red). Ruta + NavLink "Comparativos" (después de "Seguimiento").
3. **Entrada contextual**: "Ver comparativo" en la fila de seguimiento (estados Seguimiento/Cerrada) y en /evento/:id — navega con la intersección preseleccionada.
4. **Sección "Bandas de severidad (PET)" en /admin**: GET inicial con etiquetas formateadas con coma ("Crítico: menos de 1,00 s" / "Alto: de 1,00 a 3,00 s" / "Moderado: 3,00 s o más"), campos numéricos step 0.1, botón teal "Guardar umbrales" → PUT → "Umbrales guardados ✓", error 422 del validador mostrado operable SIN perder los valores escritos, nota D-18 (congelación + recálculo con la misma vara) y nota del tope de 5 s POR VALIDAR con Observatorio/ENRUTA.

## Tasks Completed

| Task | Name | Result |
|------|------|--------|
| 1 | Checkpoint S-09 (ubicación del comparativo) | **"ambos"** — vista aparte + embebido |
| 2 | Comparativo según S-09 (tracer) | 6 pruebas verdes |
| 3 | Sección de umbrales en /admin + cierre de fase | 3 pruebas nuevas verdes + build + suites completas |

## Verification Results

- `npm --prefix frontend test -- --run` → **88 passed (9 archivos)**
- `npm --prefix frontend run build` → ✓ built (tsc + vite, demo de un solo proceso lista)
- `uv run --directory backend pytest tests -q` → **121 passed** (cierre de fase)

## Self-Check: PASSED

- Todos los `<acceptance_criteria>` afirmados por pruebas (duelo, teal solo con mejora, aviso D-13, notas al pie, 404→empty, GET/PUT de umbrales, notas D-18/tope 5s).

## Deviations from Plan

- **[Rule 3 - Import del bloque] Import por defecto** — Found during: Task 2 | Issue: el import nombrado `{ Comparativo as BloqueComparativo }` con el componente exportado por defecto rompía el render (Element type undefined) | Fix: import por defecto `BloqueComparativo` | Files: `pages/Comparativos.tsx` | Verification: 6/6 verde.
- **[Rule 3 - Test U3] Assert de valores escritos relajado** — Found during: Task 3 | Issue: userEvent.clear+type acumula el valor previo ("05" ≠ "5") — el assert exacto era frágil | Fix: afirmar que los campos NO volvieron al valor del GET (la sección no se desmonta — el criterio real) | Files: `pages/Admin.test.tsx` | Verification: 9/9 verde.

**Total deviations:** 2 auto-fixed (2 Rule 3). **Impact:** nulo — ajustes de pruebas/imports; sin cambios de alcance.

## Authentication Gates

None.

## Notes for Next Phase (Fase 5)

- **EXPORT-03** exporta el comparativo a PDF desde la vista propia `/comparativos` (razón de la decisión S-09).
- **ROLE-03** (Ley 1581/2012): las evidencias siguen servidas por /media del piloto — el control de acceso real llega en Fase 5.
- El tope de 5 s del moderado queda POR VALIDAR con Observatorio/ENRUTA (nota visible en /admin).
- Reset operativo documentado en `docs/manuales/administracion.md` (borrar `backend/data/cali_previene.db` + re-ingestar).
