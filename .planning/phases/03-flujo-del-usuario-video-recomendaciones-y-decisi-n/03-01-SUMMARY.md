# Plan 03-01: Camino vertical de decisión + catálogo semilla

**Fase:** 03 — Flujo del usuario: video, recomendaciones y decisión
**Ejecutado:** 2026-11-22 (ejecución inline secuencial — runtime Copilot)
**Requisitos:** REC-01, REC-02, REC-04 (D-06..D-14)

## Resumen

Modelo de decisión persistente con historial append-only (D-06/D-07), anulación por herencia (contrato C-1), memoria consultable con datos resueltos por el backend (contrato C-2), cerradura compartida con la ingesta (C-3) y catálogo semilla aprobado por la usuaria (D-12) sembrado de forma idempotente en el lifespan.

## Tasks Completed

| Task | Name | Result |
|------|------|--------|
| 1 | Camino vertical de decisión (tracer TDD) | 8 pruebas nuevas en `tests/test_decisiones.py` — RED confirmado (ImportError) antes de implementar; GREEN 8/8 |
| 2 | Checkpoint D-12 (catálogo semilla) | APROBADO por la usuaria: 8 causas × 2–3 recomendaciones (18 ítems) |
| 3 | Seed idempotente en el lifespan | 5 pruebas nuevas en `tests/test_recomendaciones.py`; asserts estructurales OK |

## Files Created

- `backend/app/models/decision.py` — `Decision` append-only + `ESTADOS_DECISION`/`ETIQUETAS_ESTADO`; UniqueConstraint(evento_id, version)
- `backend/app/models/recomendacion.py` — `CausaProbable`, `RecomendacionCatalogo` (6 campos REC-02 + causa, D-14)
- `backend/app/models/persona.py` — `Persona` (roles decision/ejecucion, D-09)
- `backend/app/schemas/decisiones.py` — DTOs con validador condicionado (C-1) y `DecisionFilaDTO` espejo de 03-05 (C-2)
- `backend/app/services/decisiones.py` — `ServicioDecisiones` bajo `cerradura_ingesta` (C-3); mapeo 409 por ORIGEN de la excepción
- `backend/app/services/seed_catalogos.py` — `sembrar_catalogos` idempotente + constantes `CAUSE_*` + `CAUSAS_SEMILLA`
- `backend/app/routers/decisiones.py` — POST `/api/eventos/{id}/decisiones` (201/404/409/422) + GET `/api/decisiones` (JOIN evento→intersección, alias de persona)
- `backend/tests/test_decisiones.py`, `backend/tests/test_recomendaciones.py`

## Files Modified

- `backend/app/models/evento.py` — columna `causa_probable_id` (FK nullable, RESEARCH Pattern 3)
- `backend/app/models/__init__.py` — exports de los 4 modelos nuevos
- `backend/app/services/ingesta.py` — alias público `cerradura_ingesta` (C-3)
- `backend/app/main.py` — router de decisiones + `sembrar_catalogos` en el lifespan tras create_all

## Verification

- `uv run --directory backend pytest tests/test_decisiones.py -q` → 8 passed
- `uv run --directory backend pytest tests/test_recomendaciones.py tests/test_decisiones.py -q` → 13 passed
- `uv run --directory backend pytest tests -q` → **68 passed** (suite completa verde)
- Asserts estructurales de Task 1 y Task 3: OK (constraint única presente, sin versionado optimista del ORM, cerradura tomada, router inmutable, seed en lifespan sin mecanismo deprecado)

## Checkpoints

- **Task 2 (checkpoint:decision, D-12):** la usuaria APROBÓ el catálogo propuesto (opción "aprobar"). Congelado como constantes en `seed_catalogos.py`: 8 causas (Semáforo, Señalización, Separador vial, Velocidad, Prioridad de vía, Estado de la vía, Iluminación, Visibilidad) con 2–3 recomendaciones cada una, campos REC-02 completos en lenguaje no técnico y marca de apoyo externo (D-09). 4 personas semilla (2 por rol).

## Deviations from Plan

- **[Rule 1 - prueba] Fixture `catalogo` de test_decisiones con get-or-create:** al activarse el seed (Task 3), la causa "Semáforo" ya existe y el INSERT directo de la fixture violaba la unicidad. Fix: get-or-create en la fixture (el plan ya lo anticipaba: "sus casos filtran por las filas que crean"). Verificado: 13/13.
- **[Rule 1 - prueba] Tests de seed sin tablas:** `test_integridad_referencial_del_seed` y `test_personas_sembradas_con_roles_validos` usaban `sesion_prueba` sin `cliente` → sin `create_all`. Fix: inyectar la fixture `cliente`. Verificado: 13/13.
- **[Cosmético] Mención literal "version_id" en el docstring de Decision:** el verify de Task 1 exige `'version_id' not in m` sobre todo el archivo; se reformuló el docstring sin el token. Verificado: asserts OK.

**Total deviations:** 3 auto-fixed (2 de pruebas, 1 cosmético). **Impact:** ninguno sobre el contrato — los tres detectados y cerrados por los propios gates del plan.

## Nota de proceso (commits)

Por regla global del usuario, NO se ejecutan `git commit` ni `git add` durante la ejecución de GSD: todos los cambios quedan en el working tree para revisión y commit manual. El protocolo de commit por tarea se omite en consecuencia.

## Issues Encountered

Ninguno pendiente.

## Next Phase Readiness

Contratos fijados para los planes siguientes:
- **C-1 (para 03-04):** anulación = POST `/api/eventos/{id}/decisiones` con `{estado: "anulada"}` — hereda contenido y responsables; 409 operable si no hay vigente o ya está anulada.
- **C-2 (para 03-05):** `DecisionFilaDTO` con id, evento_id (navegación 'Ver'), interseccion_id/nombre, evento_fecha_hora, recomendacion_titulo, responsable/registrado_por nombres resueltos.
- **Para 03-02:** constantes `CAUSE_*`/`CAUSAS_SEMILLA` en `services/seed_catalogos.py` (fuente única para la regla demostrativa del generador); columna `EventoNearness.causa_probable_id` lista para llenarse.
