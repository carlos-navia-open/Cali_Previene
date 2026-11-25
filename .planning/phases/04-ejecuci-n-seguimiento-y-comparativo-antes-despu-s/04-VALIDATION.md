---
phase: "04"
slug: "ejecuci-n-seguimiento-y-comparativo-antes-despu-s"
# status lifecycle: draft (seeded by plan-phase) → validated (set by validate-phase §6)
# audit-milestone §5.5 distinguishes NOT-VALIDATED (draft) from PARTIAL (validated + nyquist_compliant: false) (#2117)
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-11-23"
validated: "2026-11-25"
---

# Phase 04 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 8.x (backend, uv) + vitest (frontend, npm) |
| **Config file** | `backend/pyproject.toml` / `frontend/vitest.config.ts` |
| **Quick run command** | `uv run --directory backend pytest tests -q` |
| **Full suite command** | `uv run --directory backend pytest tests -q` + `npm --prefix frontend test -- --run` + `npm --prefix frontend run build` |
| **Estimated runtime** | ~30-60 seconds (backend), ~60 seconds (frontend) |

---

## Sampling Rate

- **After every task commit:** Run `uv run --directory backend pytest tests -q` (backend tasks) or `npm --prefix frontend test -- --run` (frontend tasks)
- **After every plan wave:** Full suite (backend + frontend + build)
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 60 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 04-01-T1 | 01 | 1 | gate humano T-04-SC | T-04-SC | Package Legitimacy Audit de python-multipart | checkpoint:human-verify | — (APROBADO por la usuaria — 04-01-SUMMARY) | n/a | ✅ gate resuelto |
| 04-01-T2 | 01 | 1 | EXEC-01 | T-04-01/02/03 | Magic bytes + uuid server-side + límites de upload | unit (backend) | `uv run --directory backend pytest tests/test_ejecucion.py -q` | ✅ | ✅ green (18 passed) |
| 04-01-T3 | 01 | 1 | EXEC-02, EXEC-03 | T-04-04 | Guard no juez y parte, 409 históricas, computados server-side | unit (backend) | `uv run --directory backend pytest tests/test_ejecucion.py -q` | ✅ | ✅ green |
| 04-02-T1 | 02 | 2 | COMP-01, COMP-02 | T-04-10 | Ventanas semiabiertas, PET mínimo, SQL parametrizado | unit (backend) | `uv run --directory backend pytest tests/test_comparativos.py -q` | ✅ | ✅ green (5 passed) |
| 04-02-T2 | 02 | 2 | COMP-03 | T-04-07/09 | Validación 0 < crítico < alto server-side, congelación D-18 | unit (backend) | `uv run --directory backend pytest tests/test_parametros_bandas.py tests/test_comparativos.py -q` | ✅ | ✅ green |
| 04-02-T3 | 02 | 2 | D-19/D-20 | — | Idempotencia del escenario demo por marca determinista | unit (backend) | `uv run --directory backend pytest tests/test_ingesta.py -q` | ✅ | ✅ green |
| 04-03-T1 | 03 | 2 | EXEC-03 | — | KPIs/etiquetas/vencida SERVIDOS (C-2), filtro persistente | unit (frontend) | `npm --prefix frontend test -- --run` | ✅ | ✅ green (7 tests) |
| 04-03-T2 | 03 | 2 | EXEC-01 | T-04-08 | Validación cliente solo UX; FormData sin Content-Type; WR-03 conservación | unit (frontend) | `npm --prefix frontend test -- --run` | ✅ | ✅ green (5 tests) |
| 04-03-T3 | 03 | 2 | EXEC-02 | T-04-11 | Cierre con identidad separada; payload en_curso JAMÁS decidida | unit (frontend) | `npm --prefix frontend test -- --run` | ✅ | ✅ green (Test A/B/C) |
| 04-04-T1 | 04 | 3 | gate humano S-09/D-15 | — | Ubicación del comparativo confirmada por la usuaria | checkpoint:human-verify | — ("ambos" — 04-04-SUMMARY) | n/a | ✅ gate resuelto |
| 04-04-T2 | 04 | 3 | COMP-01, COMP-02 | WR-06 | Sin banda derivada en cliente; teal SOLO con mejora real | unit (frontend) | `npm --prefix frontend test -- --run` | ✅ | ✅ green (6 tests) |
| 04-04-T3 | 04 | 3 | COMP-03 | T-04-09 | 422 operable sin perder valores; notas D-18/tope 5 s | unit (frontend) | `npm --prefix frontend test -- --run` | ✅ | ✅ green (U1–U3) |
| 04-05-T1 | 05 | 4 | EXEC-02 | — | Éxito PERSISTENTE sin auto-navegación; navegación a /seguimiento SOLO al clic en "Volver al seguimiento" (G-04-1) | unit (frontend) | `npm --prefix frontend test -- --run RegistroEjecucion` | ✅ | ✅ green (Test 3 ajustado + Test 6 nuevo) |
| 04-05-T2 | 05 | 4 | COMP-03 | T-04-13/14 | 422 con detail-array de FastAPI → .msg legibles unidos; detail string textual; nunca "[object Object]" (G-04-2) | unit (frontend) | `npm --prefix frontend test -- --run Admin` | ✅ | ✅ green (U3 ajustado + U4 nuevo) |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky — mapa ajustado a las tareas REALES de los 4 PLANs ejecutados (el seed de plantilla referenciaba `test_comparativo.py`; el archivo real es `test_comparativos.py`). Cierre de fase verificado: backend 121 passed, frontend 88 passed, build OK.*

*Re-auditoría 2026-11-25: incorpora las 2 tareas de 04-05 (wave 4, cierre de gaps G-04-1/G-04-2, frontend-only) — ambas COVERED con suite en verde el día de ejecución (frontend 92 passed, backend 121 passed, build OK; SUMMARY 04-05 coverage D1/D2 pass). Sin gaps nuevos: 0 MISSING, 0 PARTIAL.*

---

## Wave 0 Requirements

- [x] `backend/tests/test_ejecucion.py` — 18 pruebas de EXEC-01/02/03 (registro con evidencia, transición a seguimiento, cierre, seguimiento computados)
- [x] `backend/tests/test_comparativos.py` + `backend/tests/test_parametros_bandas.py` — COMP-01/02/03 (comparativo, congelación D-18, umbrales 422)
- [x] `frontend/src/pages/Seguimiento.test.tsx` — pantalla de seguimiento (pantalla 6, D-09/D-10)
- [x] Completado con la ejecución: `RegistroEjecucion.test.tsx`, `Evento.test.tsx` (suite Fase 4), `Comparativos.test.tsx`, `Admin.test.tsx` (suite bandas), `test_ingesta.py` (escenario demo)

*Fuente: sección Validation Architecture de 04-RESEARCH.md; los stubs sembrados se materializaron como suites completas durante la ejecución.*

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Contraste y foco visible del formulario de evidencia y del comparativo | COMP-01 | Verificación visual WCAG | Revisar contraste ≥ 4.5:1 y foco visible navegando con teclado en pantalla 6 |

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all MISSING references
- [x] No watch-mode flags
- [x] Feedback latency < 60s
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** approved 2026-11-24 · re-auditada 2026-11-25 (04-05 incorporado, 0 gaps)

## Validation Audit 2026-11-24

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |
