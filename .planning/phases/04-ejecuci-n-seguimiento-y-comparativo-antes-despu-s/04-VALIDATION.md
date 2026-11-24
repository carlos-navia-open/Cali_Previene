---
phase: "04"
slug: "ejecuci-n-seguimiento-y-comparativo-antes-despu-s"
# status lifecycle: draft (seeded by plan-phase) → validated (set by validate-phase §6)
# audit-milestone §5.5 distinguishes NOT-VALIDATED (draft) from PARTIAL (validated + nyquist_compliant: false) (#2117)
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-11-23"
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
| 04-01-01 | 01 | 0 | EXEC-01, EXEC-02, EXEC-03, COMP-01, COMP-02, COMP-03 | T-04-01 / T-04-02 / T-04-03 | Validación de evidencia (magic bytes), flujo de estados protegido | unit | `uv run --directory backend pytest tests/test_ejecucion.py -q` | ❌ W0 | ⬜ pending |
| 04-01-02 | 01 | 0 | COMP-01, COMP-02, COMP-03 | — | Umbrales de banda validados en rango | unit | `uv run --directory backend pytest tests/test_comparativo.py -q` | ❌ W0 | ⬜ pending |
| 04-01-03 | 01 | 0 | EXEC-01, COMP-01 | — | N/A | unit (frontend) | `npm --prefix frontend test -- --run src/pages/Seguimiento.test.tsx` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky — el planner debe ajustar IDs de tarea/plan y referencias de archivo a lo que produzca el PLAN real; esta tabla siembra la intención Wave 0 del Validation Architecture de 04-RESEARCH.md.*

---

## Wave 0 Requirements

- [ ] `backend/tests/test_ejecucion.py` — stubs para EXEC-01/02/03 (registro de ejecución con evidencia, transición a seguimiento)
- [ ] `backend/tests/test_comparativo.py` — stubs para COMP-01/02/03 (bandas de severidad configurables, PET mínimo antes/después)
- [ ] `frontend/src/pages/Seguimiento.test.tsx` — stubs para la pantalla de seguimiento/comparativo (pantalla 6)

*Fuente: sección Validation Architecture de 04-RESEARCH.md (Wave 0: 3 archivos de test backend + 3 de front).*

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Contraste y foco visible del formulario de evidencia y del comparativo | COMP-01 | Verificación visual WCAG | Revisar contraste ≥ 4.5:1 y foco visible navegando con teclado en pantalla 6 |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 60s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
