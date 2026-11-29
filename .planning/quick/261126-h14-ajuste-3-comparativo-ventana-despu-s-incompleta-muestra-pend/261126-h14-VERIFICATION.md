---
phase: quick-261126-h14
verified: 2026-11-26T21:07:11Z
status: passed
score: 5/5 must-haves verified
covered_files:
  - ".planning/quick/261126-h14-ajuste-3-comparativo-ventana-despu-s-incompleta-muestra-pend/261126-h14-PLAN.md"
  - ".planning/quick/261126-h14-ajuste-3-comparativo-ventana-despu-s-incompleta-muestra-pend/261126-h14-SUMMARY.md"
  - "backend/app/schemas/ejecucion.py"
  - "backend/app/services/comparativos.py"
  - "backend/app/services/generador.py"
  - "backend/tests/test_calibracion.py"
  - "backend/tests/test_comparativos.py"
  - "docs/datos/generador.md"
  - "frontend/src/api/cliente.ts"
  - "frontend/src/components/Comparativo.tsx"
  - "frontend/src/index.css"
  - "frontend/src/pages/Comparativos.test.tsx"
covered_digest: "v4:sha256:e5ade7ab75f98f0fd52fe674c507019baa09c806a078001be0858ec4f8b6b45d"
behavior_unverified: 0
overrides_applied: 0
---

# Quick 261126-h14: Ajuste 3 — comparativo ventana después incompleta muestra "Pendiente" Verification Report

**Phase Goal:** Ajuste 3 del plan docs/ajustes-comparacion-plataforma-real-2026-11-26.md — con la ventana "después" incompleta el comparativo muestra "Pendiente" (sin conteos parciales, sin tendencia, sin frase de impacto); efecto de intervención simulado en el generador (−35 % eventos, PET medio ×2 desde la fecha real en la intersección demo, documentado); nueva cifra backend de críticos antes/después y % de disminución mostrada solo con ventana completa; tests actualizados.
**Verified:** 2026-11-26T21:07:11Z
**Status:** passed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | Con ventana "después" incompleta, la tabla muestra "Pendiente" en "4 sem después" y "—" en tendencia — sin conteos parciales ni flechas | ✓ VERIFIED | `Comparativo.tsx` L203-204: `{ventanaIncompleta ? "Pendiente" : (datos.conteos_despues[banda.clave] ?? 0)}` y `{ventanaIncompleta ? "—" : tendencia(banda.clave)}`; columna antes sigue mostrando conteos (L202). Ejercitado por Test 3 de `Comparativos.test.tsx` (6/6 passed) |
| 2 | Con ventana incompleta, el duelo muestra "Pendiente" en PET mínimo después y la frase de impacto se reemplaza por el texto neutro con días restantes; aviso-parcial conservado | ✓ VERIFIED | `Comparativo.tsx` L157-161 (duelo: `"Pendiente"` sin clase `pet-mejora` ni `formatoPet`), L177-181 (frase neutra con `dias_restantes`, mismo data-testid), L184-190 (aviso-parcial intacto). Test 3 afirma frase "faltan 5 días" y aviso presente |
| 3 | Con ventana completa, línea destacada "Eventos críticos: X → Y (−Z %)" con cifras del backend — el cliente nunca deriva conteos | ✓ VERIFIED | `Comparativo.tsx` L195-199 (`linea-criticos`: con % / sin paréntesis si null / "Pendiente" si incompleta); cifras servidas por `ComparativoDTO` (`ejecucion.py` L161-163) calculadas en `ServicioComparativos.comparativo` (`comparativos.py` L127-133, desde la query real de `EventoNearness`). Test 1 afirma "Eventos críticos: 3 → 0 (−100 %)" |
| 4 | El generador aplica el efecto simulado (−35 % eventos, PET ×2) solo en la intersección demo dentro de [FECHA_REAL_DEMO, +28 d), documentado en docs/datos/generador.md | ✓ VERIFIED | `generador.py` L92-103 (constantes nombradas + decisión de alcance) y L358-369 (`_generar_eventos_actor`: gate `interseccion == INTERSECCION_DEMO and FECHA_REAL_DEMO <= fecha_hora.date() < _VENTANA_DESPUES_DEMO_FIN`, descarte consumiendo el mismo rng, `pet *= 2.0`). `docs/datos/generador.md` §8 L149-176 con marca DATOS SIMULADOS, alcance [15-ago, 12-sep 2026) y rationale. Ejercitado por `test_efecto_intervencion_simulado_solo_en_ventana_despues_de_la_demo` (pasa) |
| 5 | La marca DATOS SIMULADOS del comparativo sigue presente en todos los estados | ✓ VERIFIED | `Comparativo.tsx` L127 (pill junto al título, fuera de todo gating) y L236 (pill en notas al pie, incondicional); aviso-parcial y notas intactos. Test 3 verifica presencia con ventana parcial |

**Score:** 5/5 truths verified (0 present, behavior-unverified)

### Required Artifacts

| Artifact | Expected | Status | Details |
| -------- | -------- | ------ | ------- |
| `backend/app/services/generador.py` | Constantes y aplicación del efecto en la ventana después de la demo | ✓ VERIFIED | Constantes `EFECTO_INTERVENCION_REDUCCION_EVENTOS=0.35` / `EFECTO_INTERVENCION_FACTOR_PET=2.0` con comentario de supuesto; aplicado en `_generar_eventos_actor`; regla `causa_para` y reparto por actores de h12 intactos |
| `backend/app/schemas/ejecucion.py` | ComparativoDTO con los 3 campos nuevos | ✓ VERIFIED | L161-163: `criticos_antes: int`, `criticos_despues: int`, `disminucion_criticos_pct: float \| None`; docstring ajustado (D-13 a nivel API se mantiene) |
| `backend/app/services/comparativos.py` | Cálculo de las cifras en `ServicioComparativos.comparativo` | ✓ VERIFIED | L127-133: deriva de `conteos` (query real de eventos); `None` cuando `criticos_antes == 0`; pasados al constructor del DTO (L147-149) |
| `backend/tests/test_comparativos.py` | Aserciones de las nuevas cifras (ventana completa y parcial) | ✓ VERIFIED | L157-159 (completa: 1/0/100.0), L218-220 (parcial viaja igual), L223-266 (`test_disminucion_criticos_sin_criticos_antes_es_none`: 0/0/None) |
| `backend/tests/test_calibracion.py` | Prueba del efecto de intervención (alcance y dirección) | ✓ VERIFIED | L401-452: media PET después ≥1,5× antes en demo, menos críticos después, exclusividad (Calle 25 - Avenida 2N sin efecto); imports de FECHA_REAL_DEMO/INTERSECCION_DEMO presentes |
| `frontend/src/api/cliente.ts` | Interfaz Comparativo espejo con los 3 campos | ✓ VERIFIED | L597-599: `criticos_antes: number`, `criticos_despues: number`, `disminucion_criticos_pct: number \| null` |
| `frontend/src/components/Comparativo.tsx` | Estado "Pendiente", línea de críticos y copy del tooltip | ✓ VERIFIED | `ventanaIncompleta` derivado; duelo/frase/tabla/linea-criticos gateados; tooltip con "más alejado de 0 es mejor"; clase `.linea-criticos` en `index.css` L1353 |
| `frontend/src/pages/Comparativos.test.tsx` | Pruebas del estado "Pendiente" y de la línea de críticos | ✓ VERIFIED | `comparativoBase` con 3/0/100 (L27-29); Test 1 afirma la línea completa (L104); Test 3 reescrito para ventana parcial (L150-191) |
| `docs/datos/generador.md` | Sección que documenta el supuesto | ✓ VERIFIED | §8 L149-176: constantes, alcance, rationale (protege Tests 1 y 5), marca DATOS SIMULADOS; secciones del peatón de h12 intactas |

### Key Link Verification

| From | To | Via | Status | Details |
| ---- | --- | --- | ------ | ------- |
| `comparativos.py` | `ComparativoDTO` | `criticos_antes/criticos_despues/disminucion_criticos_pct` en GET /api/comparativos/{id} | ✓ WIRED | Los 3 campos se pasan al constructor (L147-149); el router usa `response_model=ComparativoDTO` — serialización confirmada por los tests que leen `cuerpo["criticos_antes"]` de la respuesta HTTP |
| `Comparativo.tsx` | `cliente.ts` | `datos.ventana_completa` + 3 cifras del espejo | ✓ WIRED | Componente consume `datos.ventana_completa`, `criticos_antes`, `criticos_despues`, `disminucion_criticos_pct` de la interfaz `Comparativo`; tsc (build) pasa |
| `generador.py` | Escenario demo | Efecto acotado a INTERSECCION_DEMO × [FECHA_REAL_DEMO, +28 d) | ✓ WIRED | Gate exacto en `_generar_eventos_actor` con `_VENTANA_DESPUES_DEMO_FIN = FECHA_REAL_DEMO + timedelta(days=28)`; prueba de exclusividad verifica que no alcanza otras intersecciones |

### Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
| -------- | ------------- | ------ | ------------------ | ------ |
| `comparativos.py` | `criticos_antes/criticos_despues` | `conteos` derivados de `session.scalars(select(EventoNearness)...)` | Sí (query BD) | ✓ FLOWING |
| `Comparativo.tsx` | `linea-criticos` | `datos.criticos_*` servidos por el DTO | Sí (API) | ✓ FLOWING |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
| -------- | ------- | ------ | ------ |
| Tests comparativo + calibración (incluye efecto intervención y cifras nuevas) | `uv run --directory backend pytest tests/test_comparativos.py tests/test_calibracion.py -q` | 16 passed | ✓ PASS |
| Tests frontend Comparativos (Test 1 ventana completa, Test 3 parcial "Pendiente") | `npm --prefix frontend test -- --run src/pages/Comparativos.test.tsx` | 6 passed | ✓ PASS |
| Build tsc/vite con los campos nuevos del espejo | `npm --prefix frontend run build` | ✓ built in 1.03s | ✓ PASS |

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
| ----------- | ----------- | ----------- | ------ | -------- |
| COMP-01 | 261126-h14-PLAN | Comparativo antes/después honesto de la intervención | ✓ SATISFIED | Gating de presentación "Pendiente" con ventana parcial; datos parciales siguen viajando (D-13 a nivel API) |
| COMP-02 | 261126-h14-PLAN | Duelo de cifras titulares servidas por el backend | ✓ SATISFIED | 3 campos nuevos calculados server-side; línea "Eventos críticos: X → Y (−Z %)" solo con ventana completa |

No orphaned requirements: REQUIREMENTS.md no asigna requisitos adicionales a este ítem rápido.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
| ---- | ---- | ------- | -------- | ------ |
| — | — | — | — | Sin marcadores de deuda (TBD/FIXME/XXX/PLACEHOLDER) ni stubs en los 10 archivos modificados |

### Git Hygiene

| Check | Expected | Result | Status |
| ----- | -------- | ------ | ------ |
| HEAD | 165f141 | `165f141 (HEAD -> master) feat: phase 5 auth and session layer...` | ✓ PASS |
| Index (staging) | Vacío (sin `git add`) | `git diff --cached --name-only` → 0 archivos | ✓ PASS |
| Working tree | Cambios sin commit | 40 archivos modificados sin stage | ✓ PASS |

### Human Verification Required

Ninguno. Todos los must-haves son verificables por código y tests deterministas; los estados visuales ("Pendiente", tendencia "—", línea de críticos) están cubiertos por Testing Library con aserciones de texto y data-testid.

### Gaps Summary

Sin brechas. Los 5 truths verificados, 9 artefactos sustantivos y cableados, 3 key links conectados, 16 tests backend y 6 frontend en verde, build sin errores, sin marcadores de deuda y sin commit/add (HEAD intacto en 165f141, índice vacío).

---

_Verified: 2026-11-26T21:07:11Z_
_Verifier: the agent (gsd-verifier)_
