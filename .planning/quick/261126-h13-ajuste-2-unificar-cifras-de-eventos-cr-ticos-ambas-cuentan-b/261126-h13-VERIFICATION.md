---
phase: quick-261126-h13
verified: 2026-11-26T21:20:00Z
status: passed
score: 4/4 must-haves verified
covered_files: [".planning/quick/261126-h13-ajuste-2-unificar-cifras-de-eventos-cr-ticos-ambas-cuentan-b/261126-h13-PLAN.md", ".planning/quick/261126-h13-ajuste-2-unificar-cifras-de-eventos-cr-ticos-ambas-cuentan-b/261126-h13-SUMMARY.md", "backend/app/services/priorizacion.py", "backend/tests/test_priorizacion.py", "frontend/src/components/IndicadoresMes.tsx", "frontend/src/pages/Evento.test.tsx", "frontend/src/pages/Evento.tsx", "frontend/src/pages/Tablero.test.tsx", "frontend/src/pages/Tablero.tsx"]
covered_digest: "v4:sha256:af9bdd1eaf7ff172ec7b7857a39949bb53c6c902ce10915201d79181e582dd9b"
behavior_unverified: 0
overrides_applied: 0
---

# Quick 261126-h13: Ajuste 2 — Unificar cifras de eventos críticos — Verification Report

**Item Goal:** Unificar cifras de eventos críticos — ambas cuentan banda congelada "critico", recurrencia del detalle acotada al mes del evento, rótulos exactos en Inicio y detalle del evento; actualizar tests (plan: docs/ajustes-comparacion-plataforma-real-2026-11-26.md, Ajuste 2). Sin git add ni git commit.
**Verified:** 2026-11-26T21:20:00Z
**Status:** passed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
| --- | ------- | ---------- | -------------- |
| 1 | Inicio y recurrencia del detalle usan el MISMO criterio: banda congelada "critico" (cambiar el umbral en Administración ya no diverge las cifras) | ✓ VERIFIED | `indicadores()` cuenta por `evento.banda == "critico"` en AMBOS conteos: variable `criticos` (priorizacion.py:448) y where de `fila_critica` (priorizacion.py:460) — el criterio en vivo contra `PET_CRITICO_SEGUNDOS` desapareció de indicadores (solo queda en `_franja_critica`, región fuera del ajuste, línea 519). La recurrencia ya contaba banda congelada (`_recurrencia_critica`, línea 215). Test conductual `test_indicadores_cuentan_por_la_banda_congelada_no_por_pet_en_vivo` (PET 1,2 s + banda "critico" SÍ suma; PET 0,8 s + banda "alto" NO suma) — ejecutado por nombre: **2 passed** |
| 2 | La recurrencia del detalle solo cuenta críticos de la intersección del evento DENTRO del mes del evento | ✓ VERIFIED | `detalle_evento()` pasa `*rango_mes(evento.fecha_hora.year, evento.fecha_hora.month)` a `_recurrencia_critica` (priorizacion.py:755); comentario actualizado a la semántica nueva (Ajuste 2, 2026-11-26) y el comentario del bug del producto cruzado (10.917.765) se conserva. Test conductual `test_recurrencia_del_detalle_acotada_al_mes_del_evento` (crítico misma intersección en mes distinto → no cambia; mismo mes → sube exactamente en 1) — ejecutado por nombre: **passed** |
| 3 | Inicio rotula exactamente "Eventos críticos del mes (banda crítica, PET < 1 s)" con cola "· todas las intersecciones" o "· según filtros" según filtros activos | ✓ VERIFIED | `IndicadoresMes.tsx`: `TITULOS.criticos = "Eventos críticos del mes (banda crítica, PET < 1 s)"` + ternario `filtrosActivos ? "· según filtros" : "· todas las intersecciones"` (prop con default false). `Tablero.tsx:296-301` pasa `filtrosActivos={interseccionId !== null \|\| actorId !== null \|\| franja !== null \|\| soloSinDecision}` (el mes NO cuenta — verificado que `soloSinDecision` existe en el estado, línea 31/42). Tests: Tablero.test.tsx:171-172 (con filtro de franja → "según filtros" presente, "todas las intersecciones" ausente) y :184 (sin filtros → "todas las intersecciones") — suite Tablero+Evento: **50/50 passed** |
| 4 | El detalle rotula exactamente "Casi-accidentes críticos de esta intersección en {mes} (PET < 1 s)" y el valor ya no dice "en el periodo" | ✓ VERIFIED | `Evento.tsx:334`: `<dt>Casi-accidentes críticos de esta intersección en {detalle.periodo \|\| "—"} (PET &lt; 1 s)</dt>`; `Evento.tsx:336`: `<dd>{detalle.recurrencia_critica} eventos críticos</dd>`. Gates g5/g5b: "en el periodo" y "Casi-accidentes cr.ticos en el periodo" → **0 coincidencias** en Evento.tsx. Test: Evento.test.tsx:326-328 aserta dt completo y dd — suite: **passed** |

**Score:** 4/4 truths verified (0 present, behavior-unverified)

### Required Artifacts

| Artifact | Expected | Status | Details |
| -------- | -------- | ------ | ------- |
| `backend/app/services/priorizacion.py` | Criterio único en indicadores() + recurrencia acotada en detalle_evento() | ✓ VERIFIED | Sustantivo (código real, no stub) y cableado (servicio usado por routers/prioridades.py y routers/detalle_evento.py) |
| `backend/tests/test_priorizacion.py` | Tests nuevos de banda congelada y recurrencia acotada | ✓ VERIFIED | `_insertar_evento` acepta `banda: str \| None = None` (compatibilidad: None → `banda_de`); 2 tests nuevos presentes y en verde |
| `frontend/src/components/IndicadoresMes.tsx` | Rótulo de críticos con cola según filtrosActivos | ✓ VERIFIED | Cableado: importado y renderizado por Tablero.tsx:292 con la prop |
| `frontend/src/pages/Tablero.tsx` | Pasa filtrosActivos a IndicadoresMes | ✓ VERIFIED | Líneas 292-301; expresión booleana sobre los 4 filtros, mes excluido |
| `frontend/src/pages/Evento.tsx` | dt/dd con rótulo exacto, sin "en el periodo" | ✓ VERIFIED | Líneas 333-336; comentario de Ajuste 2 presente |
| `frontend/src/pages/Evento.test.tsx` | Aserciones del dt completo y dd nuevo | ✓ VERIFIED | Líneas 326-328; suite en verde. La aserción adyacente del criterio (región h12) intacta |
| `frontend/src/pages/Tablero.test.tsx` | Aserciones de las dos colas del rótulo | ✓ VERIFIED | Líneas 170-172 (con filtro) y 183-184 (sin filtros); suites en verde |

### Key Link Verification

| From | To | Via | Status | Details |
| ---- | --- | --- | ------ | ------- |
| `indicadores()` (priorizacion.py) | EventoNearness.banda | `evento.banda == "critico"` en los 2 conteos | ✓ WIRED | Gate g1 = 4 coincidencias del patrón sin prefijo (2 nuevas de indicadores con alias `evento.` + 2 preexistentes de recurrencia/ranking con `EventoNearness.`); test conductual pasa |
| `detalle_evento()` (priorizacion.py) | `_recurrencia_critica` con mes del evento | `*rango_mes(evento.fecha_hora.year, evento.fecha_hora.month)` | ✓ WIRED | Gate g2 = exactamente 1 coincidencia (la llamada del detalle); test de acotación pasa |
| `Tablero.tsx` | `IndicadoresMes` | prop `filtrosActivos` | ✓ WIRED | Render en Tablero.tsx:292-301; tests de Tablero ejercitan las dos colas con filtro de franja real |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
| -------- | ------- | ------ | ------ |
| Tests nuevos del ajuste 2 (banda congelada + recurrencia acotada) | `uv run pytest tests/test_priorizacion.py::test_indicadores_cuentan_por_la_banda_congelada_no_por_pet_en_vivo tests/test_priorizacion.py::test_recurrencia_del_detalle_acotada_al_mes_del_evento -q` | 2 passed | ✓ PASS |
| Suite backend del alcance (priorización + recomendaciones) | `uv run pytest tests/test_priorizacion.py tests/test_recomendaciones.py -q` | 50 passed | ✓ PASS |
| Suites frontend de los archivos tocados (Tablero + Evento) | `npx vitest run src/pages/Tablero.test.tsx src/pages/Evento.test.tsx` | 50/50 passed | ✓ PASS |
| Suite frontend completa | `npm run test -- --run` | 94/96 passed — los 2 fallos son PREEXISTENTES de Fase 5 pausada (App.test.tsx "/admin muestra la carga de datos de demostración" y Seguimiento.test.tsx "Test 1: KPIs y filas con los valores SERVIDOS"), en archivos NO tocados por este plan (App.test.tsx y Seguimiento.test.tsx no están en files_modified de h13); reproducidos en aislamiento para confirmar | ✓ PASS (dentro del alcance) |

### Gates (Task 3 del plan)

| Gate | Patrón | Esperado | Medido | Status |
| ---- | ------ | -------- | ------ | ------ |
| g1 criterio único | `banda == "critico"` en priorizacion.py | ≥ 4 | 4 | ✓ PASS |
| g2 alcance del detalle | `rango_mes\(evento\.fecha_hora\.year` | ≥ 1 | 1 | ✓ PASS |
| g3 cola sin filtros | `todas las intersecciones` en IndicadoresMes.tsx | ≥ 1 | 2 | ✓ PASS |
| g4 cola con filtros | `seg.n filtros` (punto comodín, corrección documentada en SUMMARY Deviation 1 — `\.` en .NET regex es punto literal y el patrón original era insatisfacible) | ≥ 1 | 3 | ✓ PASS |
| g5 rótulo antiguo ausente | `en el periodo` y `Casi-accidentes cr.ticos en el periodo` en Evento.tsx | 0 | 0 / 0 | ✓ PASS |

**Resultado: GATES OK** (re-ejecutados por el verificador, no heredados del SUMMARY).

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
| ----------- | ---------- | ----------- | ------ | -------- |
| AJUSTE-2 | 261126-h13-PLAN.md | Criterio único (banda congelada), alcance del detalle acotado al mes, rótulos exactos en Inicio y detalle, pruebas actualizadas | ✓ SATISFIED | Verdades 1-4 verificadas; los 3 puntos del plan aprobado (docs/ajustes…md, sección Ajuste 2) implementados y probados |

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
| ---- | ---- | ------- | -------- | ------ |
| (ninguno) | — | — | — | Sin marcadores de deuda (TBD/FIXME/XXX/TODO/HACK/PLACEHOLDER) en los 7 archivos del plan — las 3 coincidencias de "TODO/TODOS" son palabras en español de comentarios ("TODOS los eventos", "todo resuelto"), no marcadores de deuda |

### Coordination with 261126-h12 (regiones compartidas)

- `ACTOR_PRIORITARIO`/`_actor_prioritario()` en priorizacion.py: intactos (h12) — indicadores() los consume sin modificarlos.
- `TITULOS.motociclistas = "Eventos con actor prioritario"` en IndicadoresMes.tsx: intacto (h12).
- Cadenas de criterio en `_dto`/`detalle_evento`: intactas por h13 (h12).
- h14/h15 se ejecutaron después y tocan otros archivos/regiones (comparativos, generador, simulado_cgm, Seguimiento): no se atribuyen aquí.

### Git State (regla máxima: sin commits)

- HEAD: `165f141` — SIN CAMBIOS por este plan (coincide con el esperado).
- Índice (staging): **0 archivos** — no se ejecutó `git add`.
- Todos los cambios del plan viven en el working tree (`git status --porcelain` muestra los 7 archivos como modificados sin stage).
- `git stash list` vacío; sin commits del plan.

### Human Verification Required

Ninguno. Las 4 verdades son conductuales y están ejercitadas por tests que pasan: los dos tests backend nuevos cubren las transiciones de estado (conteo por banda congelada con PET inconsistente; acotación de recurrencia al mes del evento) y los tests de componente cubren los rótulos exactos con ambas colas. Los strings exactos de los rótulos están asertados por regex en los tests.

### Gaps Summary

Ningún gap. Las 4 verdades del plan están verificadas con evidencia conductual (tests ejecutados por el verificador, no heredados del SUMMARY), los 5 gates pasan, los 7 artefactos existen, son sustantivos y están cableados, las regiones de h12 quedaron intactas y el estado git cumple la regla del proyecto (HEAD 165f141, índice vacío, todo en el working tree).

Nota (fuera del alcance, no bloquea): la suite frontend completa reporta 2 fallos preexistentes de Fase 5 pausada (App.test.tsx /admin y Seguimiento.test.tsx Test 1), en archivos no tocados por este plan y ya documentados en el plan aprobado del lote ("hay un test rojo pendiente de Fase 5; se deja intacto").

---

_Verified: 2026-11-26T21:20:00Z_
_Verifier: the agent (gsd-verifier)_
