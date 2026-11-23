---
phase: "03"
updated_at: 2026-11-23
review: 03-REVIEW.md
fix_report: 03-REVIEW-FIX.md
open: 0
fixed: 11
skipped: 0
deferred: 0
---

# Code Review Disposition — Fase 03

Registro por hallazgo de la revisión (`03-REVIEW.md`), conciliado contra el
reporte de corrección (`03-REVIEW-FIX.md`, iteración 1, fix_scope: all).
Los fixes quedaron SIN commit en el working tree — el usuario los revisa y
hace el commit manualmente.

## Warnings

| Finding | Title | Disposition | Source |
|---------|-------|-------------|--------|
| WR-01 | Cambio de causa roba el foco y lo manda al encabezado | fixed | 03-REVIEW-FIX.md |
| WR-02 | Carrera en cambiarCausa sin guard; backend acepta recomendación de otra causa | fixed | 03-REVIEW-FIX.md |
| WR-03 | Fallo del POST de decisión reemplaza toda la pantalla y pierde el formulario | fixed | 03-REVIEW-FIX.md |
| WR-04 | cargar_eventos() se consume dos veces por ingesta | fixed | 03-REVIEW-FIX.md |
| WR-05 | "Decisión registrada por" hace fallback silencioso al responsable de ejecución | fixed | 03-REVIEW-FIX.md |

## Info

| Finding | Title | Disposition | Source |
|---------|-------|-------------|--------|
| IN-01 | Detección de conflicto de versión acoplada al formato de mensaje de SQLite | fixed | 03-REVIEW-FIX.md |
| IN-02 | setTimeout(navigate, 1500) sin limpieza al desmontar | fixed | 03-REVIEW-FIX.md |
| IN-03 | recomendacion_id inexistente produce 500 en vez de 422 | fixed | 03-REVIEW-FIX.md |
| IN-04 | Historial muestra "Decisión del catálogo" en lugar del título | fixed | 03-REVIEW-FIX.md |
| IN-05 | Ids de Tooltip duplicados en los chips del tablero | fixed | 03-REVIEW-FIX.md |
| IN-06 | Copys visibles con valor crudo de enum y ternario redundante | fixed | 03-REVIEW-FIX.md |

---

Para editar a mano: la columna Disposition acepta `open`, `fixed`, `skipped`
o `deferred`; escribe el motivo en Source si aplazas un hallazgo.
