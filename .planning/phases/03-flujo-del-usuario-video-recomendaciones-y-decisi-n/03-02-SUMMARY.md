# Plan 03-02: Pipeline de causa + detalle del evento + catálogos

**Fase:** 03 — Flujo del usuario: video, recomendaciones y decisión
**Ejecutado:** 2026-11-22 (ejecución inline secuencial — runtime Copilot)
**Requisitos:** REC-01, REC-02, VIDEO-03 (D-04, D-09, D-11, D-14)

## Resumen

Camino de datos completo de la causa probable: regla demostrativa determinista del generador (actor/franja → causa, con las fronteras de FRANJAS del contrato y nombres importados del seed) → get-or-create en la ingesta → FK íntegra en `evento_nearness.causa_probable_id` → endpoint de detalle con recomendaciones filtradas en el backend (sugerida o `?causa_id`) + `GET /api/causas` y `GET /api/personas?rol=`.

## Tasks Completed

| Task | Name | Result |
|------|------|--------|
| 1 | Pipeline de causa (tracer TDD) | 4 pruebas nuevas (causa poblada con ≥2 causas distintas, get-or-create sin duplicar seed, fronteras de franja, coherencia regla↔seed); RED confirmado antes de implementar |
| 2 | Detalle del evento + catálogos (auto TDD) | 7 pruebas nuevas (detalle con causa_sugerida, ?causa_id, evento sin causa, 404 operables, personas/causas, explicación + historial, franja/actores resueltos) |

## Files Created

- `backend/app/routers/detalle_evento.py` — GET `/api/eventos/{evento_id}[?causa_id=X]` → `DetalleEventoDTO` (404 en español; patrón delgado)

## Files Modified

- `backend/app/schemas/proveedor.py` — `EventoDTO.causa_probable` (por nombre, el proveedor no conoce IDs)
- `backend/app/services/generador.py` — `causa_para(actor, hora)` determinista; importa constantes `CAUSE_*`/`CAUSAS_SEMILLA` de seed_catalogos y llama a `franja_de_hora` (cero strings duplicados, cero particiones de franja propias)
- `backend/app/services/priorizacion.py` — función pura `franja_de_hora` (fuente única de las fronteras para Python puro) + `EventoNoEncontrado` + `ServicioPriorizacion.detalle_evento` (JOIN a catálogos, franja vía `franja_de_hora`, recomendaciones filtradas en backend, historial por versión)
- `backend/app/services/ingesta.py` — get-or-create de causas en `_persistir_fuente` + `causa_probable_id` en la inserción masiva
- `backend/app/routers/catalogos.py` — `GET /api/personas?rol=decision|ejecucion` y `GET /api/causas`
- `backend/app/schemas/decisiones.py` — `DetalleEventoDTO` (evento con interseccion_nombre/actores/franja resueltos en backend + explicación + causa_sugerida + recomendaciones + decisiones)
- `backend/app/main.py` — router de detalle registrado
- `docs/datos/generador.md` — sección "7. Causa probable sugerida — regla demostrativa (D-11)" con el mapeo hora→franja citando las fronteras de FRANJAS
- `backend/tests/test_recomendaciones.py` — 11 pruebas nuevas

## Verification

- `uv run --directory backend pytest tests/test_recomendaciones.py -q` → 15 passed
- `uv run --directory backend pytest tests/test_recomendaciones.py tests/test_api.py -q` → 21 passed (guardia del contrato cronológico verde)
- `uv run --directory backend pytest tests -q` → **79 passed** (suite completa verde)
- Asserts estructurales de Task 1 y Task 2: OK (`franja_de_hora` + import del seed en el generador, `FRANJAS` citado en la documentación, ruta/query param/404 en el router de detalle)

## Deviations from Plan

- **[Rule 1 - prueba] Import faltante de `EventoNearness` en test_recomendaciones.py:** los tests nuevos referencian el modelo sin importarlo (NameError). Fix: import agregado.
- **[Rule 1 - código] `_recurrencia_critica` espera un alias como FROM (no una entidad ORM):** la llamada directa con la fila ORM lanzaba `ArgumentError`. Fix: correlacionar con `aliased(EventoNearness)` y evaluar con `select(...)` — mismo resultado (recurrencia sin acotar periodo).
- **[Rule 1 - prueba] Fixture de intersección duplicada en Test 7:** "Calle 9 - Carrera 50" puede existir por la ingesta → get-or-create en la prueba.

**Total deviations:** 3 auto-fixed (2 de pruebas, 1 de código). **Impact:** ninguno sobre el contrato — detectados y cerrados por los propios gates del plan.

## Nota de proceso (commits)

Por regla global del usuario, NO se ejecutan `git commit` ni `git add`: los cambios quedan en el working tree para revisión y commit manual.

## Issues Encountered

Ninguno pendiente.

## Next Phase Readiness

- **Para 03-03:** `/api/prioridades` y `ServicioPriorizacion` operan sin cambios (el chip embebido llega en 03-03); `Decision` y su servicio ya existen.
- **Para 03-04:** `DetalleEventoDTO` sirve el encabezado bloqueado del UI-SPEC (fecha · hora · franja · actores; pill "según patrón"), `causa_sugerida`, recomendaciones por causa y `decisiones`; `GET /api/causas` alimenta los chips.
- **Para 03-05:** `GET /api/decisiones` (C-2) ya resuelve nombres y datos del evento.
