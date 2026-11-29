---
phase: quick-261126-h15
verified: 2026-11-26T21:30:00Z
status: human_needed
score: 2/3 must-haves verified
covered_files:
  - ".planning/quick/261126-h15-ajuste-4-caso-vencido-demo-con-recomendaci-n-del-cat-logo-en/261126-h15-PLAN.md"
  - ".planning/quick/261126-h15-ajuste-4-caso-vencido-demo-con-recomendaci-n-del-cat-logo-en/261126-h15-SUMMARY.md"
  - "backend/app/services/ingesta.py"
  - "backend/tests/test_ingesta.py"
covered_digest: "v4:sha256:b27d8c2a453e9e598392dd91316e1f1c58064eac9871d0a11af822d3347f8100"
behavior_unverified: 1
overrides_applied: 0
behavior_unverified_items:
  - truth: "La decisión vencida del escenario demo (Carrera 56 - Calle 9) muestra un nombre de decisión válido —el título de una recomendación real del catálogo— en Seguimiento y en el detalle del evento, en lugar de '—'."
    test: "Con la BD demo cargada (y tras recargar una BD ya cargada), abrir Seguimiento y localizar la fila Carrera 56 - Calle 9 vencida; abrir también el detalle del evento."
    expected: "En Seguimiento la sub-línea de la fila muestra el título de la recomendación del catálogo (no '—'); en el detalle del evento el historial muestra un nombre de decisión válido (título de la recomendación o el texto final de la decisión, nunca '—' por falta de recomendación)."
    why_human: "La composición extremo a extremo (decisión sembrada → /api/seguimiento → render del título) no está ejercitada por ningún test en verde: el test de componente que afirmaría el título (Seguimiento.test.tsx Test 1, línea 134) aborta antes en una ambigüedad preexistente de getByText ('En curso'), y ningún test de backend consulta /api/seguimiento para el caso vencido sembrado."
human_verification:
  - test: "Con la BD demo cargada, abrir Seguimiento y verificar la fila vencida de Carrera 56 - Calle 9; repetir tras recargar sobre una BD ya cargada (parche)."
    expected: "La sub-línea de la fila muestra el título de una recomendación real del catálogo (p. ej. 'Ajustar el temporizador del semáforo') en lugar de '—'; el estado sigue 'Vencida' con su tag de días; el detalle del evento muestra un nombre de decisión válido en el historial."
    why_human: "Composición extremo a extremo no ejercitada por ningún test en verde (datos sembrados + endpoint + render); verificación visual de la UI, fuera del alcance de grep y de la suite backend."
---

# Quick 261126-h15: Ajuste 4 — caso vencido demo con recomendación del catálogo Verification Report

**Phase Goal:** Ajuste 4 (docs/ajustes-comparacion-plataforma-real-2026-11-26.md): el caso vencido del escenario demo (Carrera 56 - Calle 9, PET 3,30 s) nace con una recomendación real del catálogo coherente con la causa del evento, más un parche de idempotencia que actualiza (sin duplicar) la decisión vencida sin recomendación en bases ya cargadas al recargar; tests actualizados. NUNCA `git commit` ni `git add`.
**Verified:** 2026-11-26T21:30:00Z
**Status:** human_needed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | La decisión vencida del escenario demo (Carrera 56 - Calle 9) muestra un nombre de decisión válido —el título de una recomendación real del catálogo— en Seguimiento y en el detalle del evento, en lugar de "—" | ⚠️ PRESENT_BEHAVIOR_UNVERIFIED | Condición de datos probada: `test_escenario_demo_se_siembra_tras_cargar` afirma `vencido.recomendacion_id is not None` + recomendación existente (pasa). Derivación probada por enlace: `seguimiento.py` L122 (`recomendacion_titulo=rec.titulo`) → `Seguimiento.tsx` L301 (`{fila.recomendacion_titulo ?? "—"}`); detalle: `priorizacion.py` L793 → `Evento.tsx` L409. PERO la composición extremo a extremo no está ejercitada por ningún test en verde: ningún test de backend consulta `/api/seguimiento` para el caso vencido sembrado, y `Seguimiento.test.tsx` Test 1 (que afirmaría el título en L134) falla antes en L127 por una ambigüedad preexistente de `getByText("En curso")` — ver Human Verification |
| 2 | La recomendación asignada al caso vencido es coherente con la causa probable del evento (misma causa_probable_id); si el evento no tiene causa o no existe recomendación para ella, se usa la primera del catálogo | ✓ VERIFIED | `ingesta.py` L358-374: `_recomendacion_coherente` selecciona la primera `RecomendacionCatalogo` con `causa_probable_id == evento.causa_probable_id`; fallback `select(RecomendacionCatalogo).limit(1)` si evento None / causa None / sin recomendación para la causa; None solo con catálogo vacío. Ruta principal ejercitada por el test extendido (afirma `recomendacion_vencido.causa_probable_id == evento_vencido.causa_probable_id` cuando el evento tiene causa) — pasa |
| 3 | Recargar sobre una base ya cargada ACTUALIZA la decisión vencida existente sin recomendacion_id (no crea duplicados) y deja intacta la idempotencia del resto del escenario demo (1 ejecución, 1 evidencia) | ✓ VERIFIED | Parche en `ingesta.py` L415-426, CONFIRMADO ANTES del retorno temprano por `NOTA_EJECUCION_DEMO` (L428-429): busca por `texto_final == CASO_VENCIDO_DEMO`, solo si `recomendacion_id is None`, usa SU evento (`session.get(EventoNearness, vencida_parche.evento_id)`), commit, y luego el retorno temprano. Transición ejercitada por `test_parche_idempotencia_caso_vencido_sin_recomendacion` (mismo id, recomendacion_id no nulo, 1 decisión vencida, 1 `Ejecucion`, 1 `Evidencia`) — pasa. `test_escenario_demo_es_idempotente_en_recargar` intacto y en verde |

**Score:** 2/3 truths verified (1 present, behavior-unverified)

### Required Artifacts

| Artifact | Expected | Status | Details |
| -------- | -------- | ------ | ------- |
| `backend/app/services/ingesta.py` | sembrar_escenario_demo con recomendación coherente en la siembra del caso vencido + parche de idempotencia para BD ya cargadas | ✓ VERIFIED | Diff verificado: helper `_recomendacion_coherente` (L358), parche antes del retorno temprano (L415-426), siembra con `recomendacion_id=rec_vencido.id if rec_vencido else None` (L519), docstring actualizado. Solo cambios del ajuste 4 (las secciones `_guardar_decisiones`, `_purgar_sin_commit`, `recargar`, `cargar` intactas). Wired: `sembrar_escenario_demo` invocada por el flujo de carga/recarga |
| `backend/tests/test_ingesta.py` | test de siembra extendido con aserciones de recomendación + nuevo test del parche de idempotencia | ✓ VERIFIED | Diff verificado: aserciones de recomendación añadidas a `test_escenario_demo_se_siembra_tras_cargar` (L409-420) y `test_parche_idempotencia_caso_vencido_sin_recomendacion` nuevo (L429-465). Tests existentes (`test_escenario_demo_es_idempotente_en_recargar`, `test_comparativo_demo_muestra_mejora_visible`, guardias 409) intactos. Wired: 16/16 pasan |

### Key Link Verification

| From | To | Via | Status | Details |
| ---- | --- | --- | ------ | ------- |
| `Decision.recomendacion_id` (caso vencido) | `RecomendacionCatalogo.id` | `_recomendacion_coherente(session, evento)` con `RecomendacionCatalogo.causa_probable_id == EventoNearness.causa_probable_id` del evento vencido | WIRED | Siembra: `rec_vencido = _recomendacion_coherente(session, evento_vencido)` (L505). Parche: `evento_parche = session.get(EventoNearness, vencida_parche.evento_id)` → `rec_parche` (L421-422). Coherencia afirmada por el test extendido (pasa) |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
| -------- | ------- | ------ | ------ |
| Suite de ingesta completa (16 tests, incl. siembra extendida y parche) | `python -m pytest tests/test_ingesta.py -q` | 16 passed | ✓ PASS |
| Suite completa del backend (una sola corrida) | `python -m pytest -q` | 144 passed, 0 failed | ✓ PASS |
| Frontend completo (una sola corrida, para acotar el fallo preexistente) | `npx vitest run` | 95 passed, 1 failed (`Seguimiento.test.tsx` Test 1) | ⚠️ Ver Advisory |

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
| ----------- | ----------- | ----------- | ------ | -------- |
| AJUSTE-4 | 261126-h15-PLAN.md | Ajuste 4 del documento de ajustes: recomendación del catálogo en la siembra del caso vencido + parche de idempotencia para BD ya cargadas | ✓ SATISFIED | Siembra coherente con causa (truth 2), parche antes del retorno temprano sin duplicar (truth 3); el documento propone exactamente "la siembra le asigna una recomendación real del catálogo (coherente con la causa del evento) y … un parche de idempotencia para las bases ya cargadas" |

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
| ---- | ---- | ------- | -------- | ------ |
| (ninguno) | — | Los únicos grep positivos (TBD/TODO/XXX) son falsos positivos del español "todo" en docstrings ("todo-o-nada", "Todo nace…") | ℹ️ Info | Sin marcadores de deuda reales en los archivos del ajuste 4 |

### Human Verification Required

### 1. Rótulo de decisión visible en Seguimiento y detalle del evento (truth 1 — present, behavior-unverified)

**Test:** Con la BD demo cargada, abrir Seguimiento y localizar la fila vencida de Carrera 56 - Calle 9. Repetir tras recargar sobre una BD ya cargada (ejercicio del parche). Abrir también el detalle del evento desde la fila.
**Expected:** En Seguimiento, la sub-línea de la fila muestra el título de una recomendación real del catálogo (p. ej. "Ajustar el temporizador del semáforo") en lugar de "—", conservando el estado "Vencida" y el tag de días. En el detalle del evento, el historial muestra un nombre de decisión válido (título de la recomendación o texto final de la decisión — nunca "—" por falta de recomendación).
**Why human:** La composición extremo a extremo (decisión sembrada → `/api/seguimiento` → render del título) no está ejercitada por ningún test en verde: el test de componente que afirmaría el título (`Seguimiento.test.tsx` L134) aborta antes en L127 por una ambigüedad preexistente de `getByText("En curso")` (el grupo "● En curso", el tab "En curso" y el KPI "En curso" coinciden), y ningún test de backend consulta `/api/seguimiento` para el caso vencido sembrado. Verificación visual que el propio plan marca como "manual opcional".

### Advisory (New Scope, Unevidenced)

| # | Finding | Category | Why Advisory |
|---|---------|----------|--------------|
| 1 | `Seguimiento.test.tsx` Test 1 falla en el working tree: `TestingLibraryElementError: Found multiple elements with the text: En curso` (L127, `getByText` ambiguo entre KPI, tab y grupo "● En curso"). Falla igual en la corrida completa del frontend (95/96). Preexistente y ajeno al ajuste 4: h15 no tocó ningún archivo de frontend (diff verificado), y el mock del test no pasa por el backend | other | Fuera del alcance de este quick (archivos cubiertos: solo backend/ingesta); sin evidencia determinística de cuál tarea introdujo la ambigüedad (no hay commits — todo vive en el working tree compartido de h11–h15). Resolver con `getAllByText` o `within(kpis)` en una tarea posterior |

### Scope Verification

- **HEAD:** `165f1410e0243bf13c23c164d125d4adf6ba34f7` ✓ (sin commits nuevos)
- **Índice:** `git diff --cached --name-only` vacío ✓ — ningún `git add` ni `git commit` (commits: 0, REGLA ABSOLUTA respetada)
- **Alcance del diff:** `ingesta.py` (+43) contiene SOLO cambios del ajuste 4; `test_ingesta.py` (+52) contiene solo el test extendido y el test nuevo. `generador.py` aparece modificado en el working tree pero su diff corresponde a los ajustes 1 y 3 (tareas h12/h13 previas) — h15 no lo tocó, como exige el plan

### Gaps Summary

No hay gaps bloqueantes: los dos must-haves verificables por código y tests (coherencia de causa con fallback; parche de idempotencia antes del retorno temprano, sin duplicados y con idempotencia intacta) están implementados y probados en verde (16/16 ingesta, 144/144 backend). La truth 1 queda ⚠️ PRESENT_BEHAVIOR_UNVERIFIED: los datos y cada enlace de la cadena están probados individualmente, pero ningún test en verde ejercita la composición extremo a extremo (caso sembrado → Seguimiento/detalle mostrando el título), y el test de componente que la afirmaría falla por una ambigüedad preexistente ajena a este ajuste. Se requiere la verificación visual humana listada arriba para cerrar la truth 1; el estado del resto del ajuste permite continuar.

---

_Verified: 2026-11-26T21:30:00Z_
_Verifier: the agent (gsd-verifier)_
