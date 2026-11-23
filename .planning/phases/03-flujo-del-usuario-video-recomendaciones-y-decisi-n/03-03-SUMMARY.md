# Plan 03-03: Chip embebido, filtro de pendientes y purga segura

**Fase:** 03 — Flujo del usuario: video, recomendaciones y decisión
**Ejecutado:** 2026-11-22 (ejecución inline secuencial — runtime Copilot)
**Requisitos:** REC-04 (D-16, D-17; hallazgos C-3 y de conteo)

## Resumen

El tablero recibe el chip de decisión (D-16) embebido en `/api/prioridades` — estado/version/resumen de la decisión VIGENTE con UNA sola consulta por página (LEFT JOIN a la vigente + LEFT JOIN al catálogo para el resumen COALESCE, sin N+1 ni segunda query) — más el filtro rápido `solo_sin_decision` (D-17) aplicado a filas Y conteo (paginación honesta). La purga/recarga con decisiones sobre eventos simulados responde 409 y no borra nada (Pitfall 2); la carrera guardia↔registro queda cerrada por la cerradura compartida (C-3, implementada en 03-01).

## Tasks Completed

| Task | Name | Result |
|------|------|--------|
| 1 | Chip embebido + filtro solo_sin_decision (TDD) | 6 pruebas nuevas en `test_priorizacion.py` (chip null/decidida-texto/decidida-recomendación/anulada, filtro combinado + conteo honesto, cascada inalterada) |
| 2 | Purga segura 409 (TDD) | 4 pruebas nuevas en `test_ingesta.py` (recargar/purgar con decisiones → 409 e intactos, catálogo sobrevive recarga, memoria de decisión intacta tras el 409) |

## Files Modified

- `backend/app/services/priorizacion.py` — subconsulta de vigente (max version correlacionada) + 2 LEFT JOINs en `prioridades()`; parámetro `solo_sin_decision` con `.where()` espejado en filas y conteo (FUERA de `_aplicar_filtros`, cuyo contrato no cambia)
- `backend/app/schemas/api.py` — `PrioridadDTO` con `estado_decision`/`decision_version`/`decision_resumen` opcionales
- `backend/app/routers/prioridades.py` — query param `solo_sin_decision: bool = False`
- `backend/app/services/ingesta.py` — `DecisionesBloqueanPurga` + `_guardar_decisiones()` invocada ANTES de borrar en `purgar()` y `recargar()` (ambas bajo `_cerradura_ingesta`)
- `backend/app/routers/admin_ingesta.py` — traducción `DecisionesBloqueanPurga` → 409 (patrón `FuenteYaCargada`)
- `backend/tests/test_priorizacion.py`, `backend/tests/test_ingesta.py` — 10 pruebas nuevas

## Verification

- `uv run --directory backend pytest tests/test_priorizacion.py -q -k "chip or solo_sin or reordena"` → 6 passed
- `uv run --directory backend pytest tests/test_priorizacion.py tests/test_ingesta.py -q` → 43 passed
- `uv run --directory backend pytest tests -q` → 89 passed (suite completa verde)

## Deviations from Plan

- **[Rule 1 - código] FROM ambiguo en el SELECT de prioridades:** al añadir los LEFT JOINs, SQLAlchemy ya no podía resolver el FROM inicial — `select_from(evento_ext)` explícito. Verificado: 6/6.

**Total deviations:** 1 auto-fixed. **Impact:** ninguno sobre el contrato.

## Nota de proceso (commits)

Por regla global del usuario, NO se ejecutan `git commit` ni `git add`: los cambios quedan en el working tree para revisión y commit manual.

## Issues Encountered

Ninguno pendiente.

## Next Phase Readiness

- **Para 03-04:** backend completo para la pantalla `/evento/:id` (detalle de 03-02 + POST de decisiones de 03-01).
- **Para 03-05:** `PrioridadDTO` ya trae el chip embebido y `solo_sin_decision` funciona con paginación honesta; `GET /api/decisiones` (C-2) lista la memoria.
