---
phase: 04-ejecuci-n-seguimiento-y-comparativo-antes-despu-s
plan: 02
subsystem: backend-comparativos
tags: [comparativo, parametros, bandas, congelacion, escenario-demo]
requires: [04-01 (modelo Ejecucion — ancla del comparativo), Fase 2 (banda_de)]
provides:
  - GET /api/comparativos + GET /api/comparativos/{interseccion_id} (ventanas 4+4, recálculo con vara vigente, PET mínimo)
  - GET/PUT /api/parametros/bandas (umbrales en BD, validación 0 < crítico < alto)
  - Columna congelada EventoNearness.banda escrita por la ingesta (D-18)
  - banda_de(pet, critico_max, alto_max) parametrizada + recurrencia por banda congelada
  - sembrar_escenario_demo idempotente (D-19/D-20) + manual de administración actualizado
affects: [04-04 (duelo de cifras en UI + sección de umbrales en /admin)]
tech-stack:
  added: []
  patterns: [ventanas-semiabiertas, reciclado-de-umbrales-en-bd, congelacion-por-evento, seed-idempotente-por-marca]
key-files:
  created:
    - backend/app/models/parametros.py
    - backend/app/schemas/parametros.py
    - backend/app/services/parametros.py
    - backend/app/services/comparativos.py
    - backend/app/services/cerradura.py
    - backend/app/routers/comparativos.py
    - backend/app/routers/parametros.py
    - backend/tests/test_comparativos.py
    - backend/tests/test_parametros_bandas.py
  modified:
    - backend/app/models/evento.py
    - backend/app/models/__init__.py
    - backend/app/schemas/ejecucion.py
    - backend/app/services/priorizacion.py
    - backend/app/services/ingesta.py
    - backend/app/services/generador.py
    - backend/app/main.py
    - backend/tests/test_priorizacion.py
    - backend/tests/test_decisiones.py
    - backend/tests/test_ingesta.py
    - backend/tests/test_recomendaciones.py
    - backend/tests/test_ejecucion.py
    - docs/manuales/administracion.md
key-decisions:
  - "Recurrencia del tablero cuenta por la banda CONGELADA del evento (coherencia tablero↔ranking — decisión del planner sobre la pregunta abierta 2 del RESEARCH)"
  - "Constantes únicas CRITICO_MAX_DEFECTO/ALTO_MAX_DEFECTO en priorizacion.py compartidas por defaults de banda_de y el seed — sin duplicación de umbrales"
  - "Estrategia ÚNICA para la columna banda NOT NULL: fixtures actualizados con banda=banda_de(pet), NO default ORM (un default enmascararía inserciones que olvidan la banda)"
  - "Cerradura compartida movida a services/cerradura.py (módulo hoja) para romper el ciclo ingesta→parametros→cerradura"
  - "El CLI sin lifespan congela bandas con los defaults del producto si la fila de parámetros no existe (fallback documentado)"
  - "Las pruebas de purga exitosa retiran las decisiones demo por sesión ('gestione esas decisiones' — el flujo del manual); la guardia 409 se prueba aparte"
requirements-completed: [COMP-01, COMP-02, COMP-03]
duration: 70 min
completed: 2026-11-23
---

# Plan 04-02 Summary: Comparativo, parámetros de bandas y escenario demo (COMP-01/02/03)

## What Was Built

1. **GET /api/comparativos/{interseccion_id}** (COMP-01/02): ancla = última fecha real de ejecución; ventanas semiabiertas ±28 días con las 4 fechas SIEMPRE declaradas (D-12, sketch 009); conteos por banda RECALCULADOS con los umbrales vigentes para AMBAS ventanas (D-18 — misma vara, ignorando la congelada); PET mínimo por lado como cifra titular (D-14); `ventana_completa`/`dias_restantes` con datos parciales que viajan igual (D-13). Sin ejecuciones → 404 operable. `GET /api/comparativos` lista las intersecciones intervenidas.
2. **GET/PUT /api/parametros/bandas** (COMP-03): fila única en BD sembrada en el lifespan (1.0/3.0, get-or-create idempotente); validación `0 < crítico < alto` en Pydantic → 422 operable; escritura bajo la cerradura compartida.
3. **Congelación (D-18)**: columna `EventoNearness.banda` NOT NULL escrita por la ingesta con los umbrales vigentes del momento (leídos UNA vez por carga); cambiar umbrales NO reescribe PET ni banda de eventos existentes (probado). La recurrencia del tablero cuenta por banda congelada (coherencia tablero↔ranking).
4. **banda_de parametrizada** con defaults compatibles (1.0/3.0) — la suite de Fase 2 sigue verde sin tocar llamadas; constantes únicas `CRITICO_MAX_DEFECTO`/`ALTO_MAX_DEFECTO` compartidas con el seed.
5. **Escenario demo idempotente (D-19/D-20)**: tras cada carga/recarga se siembran una intervención ejecutada (fecha real 2026-08-15, ventanas completas, foto demo, próxima revisión +28d) y un caso vencido (fecha objetivo pasada sin ejecución); get-or-create por marca determinista (nota fija) — recargar dos veces deja los mismos conteos; la purga responde 409 con decisiones demo (por diseño) y el manual lo documenta junto al reset completo de la BD.

## Tasks Completed

| Task | Name | Result |
|------|------|--------|
| 1 | Camino vertical del comparativo (tracer) | 5 pruebas verdes + VERIFY-T1 OK |
| 2 | Congelación, banda_de parametrizada y umbrales por API | 5 pruebas nuevas + regresión 4 suites verdes + VERIFY-T2 OK |
| 3 | Escenario demo idempotente + manual | 4 pruebas nuevas verdes + VERIFY-T3 OK |

## Verification Results

- `uv run --directory backend pytest tests/test_comparativos.py -q` → 5 passed
- `uv run --directory backend pytest tests/test_parametros_bandas.py tests/test_priorizacion.py tests/test_decisiones.py tests/test_ingesta.py tests/test_recomendaciones.py -q` → 72 passed
- `uv run --directory backend pytest tests/test_ingesta.py tests/test_comparativos.py -q` → 20 passed
- `uv run --directory backend pytest tests -q` → **121 passed** (suite completa Fases 1–4)
- Asserts de fuente de los 3 `<verify>` → OK

## Self-Check: PASSED

- Archivos creados verificados en disco; todos los `<acceptance_criteria>` tienen pruebas que los afirman (congelación, recálculo con vara vigente, aviso D-13, idempotencia Pitfall 6, purga 409).

## Deviations from Plan

- **[Rule 2 - Ciclo de imports] Cerradura movida a services/cerradura.py** — Found during: Task 2 | Issue: `services/parametros.py` importa `cerradura_ingesta` de `ingesta.py` y la ingesta importa `leer_parametros` de `parametros.py` → ImportError circular al colecionar las pruebas | Fix: la cerradura vive ahora en `services/cerradura.py` (módulo hoja sin dependencias); los 4 servicios importan de ahí; la ingesta importa `leer_parametros`/`banda_de` perezosamente dentro de `_persistir_fuente` | Files: `services/cerradura.py` (nuevo), `ingesta.py`, `decisiones.py`, `ejecucion.py`, `parametros.py` | Verification: suite completa verde.
- **[Rule 2 - CLI sin lifespan] Fallback de parámetros en la ingesta** — Found during: Task 2 | Issue: el CLI (`cli_ingesta`) corre sin lifespan y `leer_parametros` lanzaba `ParametrosNoSembrados` al congelar bandas | Fix: fallback a `CRITICO_MAX_DEFECTO`/`ALTO_MAX_DEFECTO` con comentario (la fila se siembra al arrancar la app) | Files: `services/ingesta.py` | Verification: `test_cli_ejecuta_cargar_purgar_recargar` verde.
- **[Rule 3 - Tests de purga vs demo] Purga exitosa retira decisiones demo por sesión** — Found during: Task 3 | Issue: los 3 tests de purga/recarga exitosas (Fase 3) asumían un mundo sin decisiones; ahora la demo SIEMPRE siembra decisiones (por diseño) y la guardia 409 las bloquea | Fix: esos tests borran las decisiones demo por sesión antes de purgar (el flujo "gestione esas decisiones" del manual); el 409 tiene su propia prueba (`test_purga_con_decisiones_demo_responde_409`) | Files: `tests/test_ingesta.py` | Verification: 20 passed en inesta+comparativos.
- **[Rule 3 - Import faltante] banda_de en test_ejecucion.py** — Found during: verificación final | Issue: la columna congelada NOT NULL exigía `banda=banda_de(pet)` también en el fixture de test_ejecucion.py (fuera de los 8 originales porque el plan es de la misma fase) | Fix: import + uso en `_crear_evento` | Files: `tests/test_ejecucion.py` | Verification: suite completa 121 passed.

**Total deviations:** 4 auto-fixed (3 Rule 2, 1 Rule 3). **Impact:** bajo — coherencia estructural y del escenario demo; sin cambios de alcance.

## Authentication Gates

None — sin servicios externos.

## Notes for Next Plans

- **04-04** consume `GET /api/comparativos` (chips), `GET /api/comparativos/{id}` (duelo PET + tabla de conteos + aviso D-13) y `GET/PUT /api/parametros/bandas` (sección de umbrales en /admin).
- Reset operativo documentado: borrar `backend/data/cali_previene.db` y re-ingestar (aplica el esquema nuevo — columna banda).
- La nota "tope de 5 s POR VALIDAR con Observatorio/ENRUTA" se muestra en /admin en 04-04.
