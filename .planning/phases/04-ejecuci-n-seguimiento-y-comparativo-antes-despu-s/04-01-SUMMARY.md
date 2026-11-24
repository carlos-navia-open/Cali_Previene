---
phase: 04-ejecuci-n-seguimiento-y-comparativo-antes-despu-s
plan: 01
subsystem: backend-ejecucion
tags: [ejecucion, evidencia, seguimiento, maquina-de-estados, multipart]
requires: [03 flujo del usuario (decisión vigente, catálogo de personas, cerradura_ingesta)]
provides:
  - POST /api/decisiones/{decision_id}/ejecucion (multipart, ≥1 foto + nota + fecha real)
  - POST /api/decisiones/{decision_id}/cierre (auditoría D-06/D-08, guard no juez y parte)
  - GET /api/seguimiento (vigente por evento, es_vencida/dias_vencido computados, filtros, KPI)
  - DetalleEventoDTO.ejecucion con evidencias y URLs servidas /media/evidencias/
  - Modelos Ejecucion/Evidencia + columnas de cierre en Decision
affects: [04-02 (fecha real = ancla del comparativo), 04-03 (pantallas de ejecución/seguimiento)]
tech-stack:
  added: [python-multipart 0.0.34]
  patterns: [upload-multipart-por-referencia, maquina-de-estados-in-place, magic-bytes-whitelist, computados-server-side]
key-files:
  created:
    - backend/app/models/ejecucion.py
    - backend/app/schemas/ejecucion.py
    - backend/app/services/ejecucion.py
    - backend/app/routers/ejecucion.py
    - backend/app/routers/seguimiento.py
    - backend/tests/test_ejecucion.py
  modified:
    - backend/pyproject.toml
    - backend/app/config.py
    - backend/app/models/decision.py
    - backend/app/models/__init__.py
    - backend/app/services/decisiones.py
    - backend/app/services/priorizacion.py
    - backend/app/schemas/decisiones.py
    - backend/app/main.py
    - backend/tests/conftest.py
    - backend/tests/test_decisiones.py
    - backend/tests/test_priorizacion.py
    - backend/tests/test_recomendaciones.py
    - backend/tests/test_ingesta.py
key-decisions:
  - "Enmienda D-05 aplicada: las decisiones NUEVAS nacen 'en_curso' (default del DTO + validador 422 para decidida/seguimiento/cerrada); 'decidida' queda para filas históricas"
  - "Anulación ampliada a estados ('decidida','en_curso') — sin esto la enmienda dejaría la anulación sin uso (desviación Rule 2 documentada)"
  - "Guard server-side D-06: cerrada_por_id == responsable de la última ejecución → 409 'no juez y parte' (la UI lo pide, el backend lo fuerza)"
  - "Validación de evidencia: magic bytes (JPEG/PNG/WebP/PDF) + extensión derivada del prefijo + content-type whitelist; nombre del archivo SIEMPRE uuid4().hex server-side (T-04-01/02/03)"
  - "es_vencida computada por fila (D-09): true SOLO para decidida/en_curso con fecha objetivo pasada sin ejecución; una ANULADA con fecha pasada NO es vencida"
  - "Evidencias en pruebas vía env var EVIDENCIAS_DIR + get_settings.cache_clear() (get_settings es @lru_cache) — ningún binario entra al repo"
requirements-completed: [EXEC-01, EXEC-02, EXEC-03]
duration: 55 min
completed: 2026-11-23
---

# Plan 04-01 Summary: Camino vertical de ejecución, cierre y seguimiento (EXEC-01/02/03)

## What Was Built

Backend completo de la máquina de estados del caso (D-01..D-11):

1. **POST /api/decisiones/{decision_id}/ejecucion** (multipart, 201): ≥1 foto obligatoria + documento opcional + nota y fecha real obligatorias (D-01/D-02). Binarios validados (magic bytes + content-type, 10 MB máx., 10 archivos máx.) y guardados con nombre UUID en `static/evidencias/`; la BD guarda la ruta relativa servida por `/media/evidencias/...` (D-03). La decisión vigente pasa a `seguimiento` IN-PLACE sin versión nueva (D-05, Pitfall 2). `proxima_revision` sugerida a +28 días y editable (D-11). Responsable sugerido de la decisión y editable (D-04). Un decision_id de versión histórica → 409 operable.
2. **POST /api/decisiones/{decision_id}/cierre** (200): solo desde `seguimiento`; exige `cerrada_por_id` existente (422) y DISTINTA del ejecutor de la última ejecución (409 "no juez y parte" — guard server-side D-06). Auditoría: cerrada_por_id + fecha_cierre + observaciones opcionales (D-08). "Requiere nueva intervención" (D-07) sigue siendo el POST de decisión de Fase 3 — v{n+1} nace `en_curso`.
3. **GET /api/seguimiento**: decisión vigente por evento con nombres resueltos (C-2), estado_etiqueta servida, es_vencida/dias_vencido COMPUTADOS (D-09 — matriz completa: una ANULADA con fecha pasada NO es vencida), filtros estado/solo_vencidos (D-10), paginación total/offset/limit y conteos KPI (en_curso/seguimiento/vencidos/cerrados). Orden: fecha objetivo ascendente, nulos al final, luego id.
4. **Detalle del evento ampliado**: `DetalleEventoDTO.ejecucion` con nota, fecha real, próxima revisión, responsable y evidencias con `url_servida` computada server-side.
5. **Enmienda D-05**: decisiones nuevas nacen `en_curso`; crear con `decidida`/`seguimiento`/`cerrada` → 422 operable.
6. **python-multipart 0.0.34** instalada tras el checkpoint de legitimidad (T-04-SC) aprobado por la usuaria.

Todo el ciclo leer-validar-escribir-confirmar ocurre bajo `cerradura_ingesta` (C-3).

## Tasks Completed

| Task | Name | Result |
|------|------|--------|
| 1 | Checkpoint legitimidad python-multipart (T-04-SC) | APROBADO por la usuaria — `uv add python-multipart` (0.0.34) |
| 2 | Camino vertical de ejecución (tracer) | 10 pruebas nuevas verdes + asserts de fuente OK |
| 3 | Cierre, enmienda en_curso y detalle con evidencia | 8 pruebas nuevas verdes + asserts de fuente OK |

## Verification Results

- `uv run --directory backend pytest tests/test_ejecucion.py -q` → **18 passed**
- `uv run --directory backend pytest tests/test_ejecucion.py tests/test_decisiones.py -q` → **verde** (26 passed)
- `uv run --directory backend pytest tests -q` → **107 passed** (suite completa de Fases 1–4)
- Asserts de fuente de ambos `<verify>` (cerradura, uuid sin filename en guardar_evidencia, magic bytes, transición, multipart, es_vencida, "vencida" fuera de ESTADOS_DECISION, columnas de cierre, nacimiento en_curso) → **OK**

## Self-Check: PASSED

- Archivos creados verificados en disco (`models/ejecucion.py`, `schemas/ejecucion.py`, `services/ejecucion.py`, `routers/ejecucion.py`, `routers/seguimiento.py`, `tests/test_ejecucion.py`).
- Todos los `<acceptance_criteria>` de Tasks 2 y 3 ejecutados y PASS (cada criterio tiene al menos una prueba que lo afirma).
- Criterio "ninguna prueba escribe binarios dentro del repo": fixture `evidencias_tmp` redirige a tmp_path con `monkeypatch.setenv("EVIDENCIAS_DIR", ...)` + `get_settings.cache_clear()` antes y `monkeypatch.undo()` + `cache_clear()` al final.

## Deviations from Plan

- **[Rule 2 - Coherencia con la enmienda] Anulación ampliada a "en_curso"** — Found during: Task 3 | Issue: la regla de Fase 3 "Solo se puede anular una decisión decidida" dejaría la anulación SIN USO con decisiones que nacen "en_curso" (y rompería test_anulacion_crea_version_nueva_que_hereda) | Fix: `vigente.estado not in ("decidida", "en_curso")` → 409 con mensaje "Solo se puede anular una decisión decidida o en curso." | Files: `services/decisiones.py` | Verification: suite completa verde | (sin commit — ver nota)
- **[Rule 2 - copies operables] Nota/fecha/fotos se validan en el servicio** — Found during: Task 2 | Issue: los campos `Form` obligatorios de FastAPI responderían 422 genérico (sin el copy del UI-SPEC) | Fix: campos Form opcionales + validación en el servicio con los copies bloqueados ("Adjunte al menos una fotografía…", "Escriba la nota de ejecución…", "Indique la fecha real de ejecución.") | Files: `routers/ejecucion.py`, `services/ejecucion.py`, `schemas/ejecucion.py` | Verification: test_ejecucion_incompleta_422_con_copy_operable
- **[Rule 3 - Enmienda en cascada] Asserts de 4 suites actualizados** — Found during: Task 3 | Issue: el plan pedía actualizar los asserts de `test_decisiones.py`; la enmienda de nacimiento también afectaba `test_priorizacion.py`, `test_recomendaciones.py` y `test_ingesta.py` (el `<verification>` del plan exige "la suite completa de Fases 1–3 sigue verde con la enmienda") | Fix: `_cuerpo_decision`/helpers y asserts cambiados a "en_curso"/"En curso" | Files: los 4 archivos de pruebas | Verification: 107 passed

**Total deviations:** 3 auto-fixed (2 Rule 2, 1 Rule 3). **Impact:** bajo — coherencia de la enmienda D-05 y copies operables; sin cambios de alcance.

## Authentication Gates

None — sin servicios externos.

## Notes for Next Plans

- **04-02** puede consumir `Ejecucion.fecha_real` como ancla de las ventanas del comparativo (contrato fijado).
- **04-03** consume `GET /api/seguimiento` (fila completa C-2), `DetalleEventoDTO.ejecucion` (bloque de evidencia del cierre) y el POST multipart (FormData sin Content-Type manual).
- El cierre responde 200 con `DecisionDTO` ampliado (cerrada_por_id/nombre, fecha_cierre, observaciones_cierre) — el chip de cierre puede mostrar quién validó.
- Tras sembrar la demo (04-02), la purga de /admin queda bloqueada por diseño (guard de Fase 3) — documentar en el manual.
