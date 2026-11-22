---
phase: "02"
slug: "motor-de-priorizaci-n-y-tablero"
# status lifecycle: draft (seeded by plan-phase) → validated (set by validate-phase §6)
# audit-milestone §5.5 distinguishes NOT-VALIDATED (draft) from PARTIAL (validated + nyquist_compliant: false) (#2117)
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-11-20"
---

# Phase 02 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 9.x (backend) · vitest 5.x + React Testing Library 16 (frontend) |
| **Config file** | `backend/pyproject.toml` ([tool.pytest.ini_options]) · `frontend/vitest.config.ts` |
| **Quick run command** | `uv run --directory backend pytest tests/test_priorizacion.py -q` · `npm --prefix frontend test -- --run` |
| **Full suite command** | `uv run --directory backend pytest -q` · `npm --prefix frontend test -- --run` + `npm --prefix frontend run build` |
| **Estimated runtime** | ~25 s backend · ~20 s frontend |

---

## Sampling Rate

- **After every task commit:** Run quick commands (test_priorizacion.py / vitest --run)
- **After every plan wave:** Run full suite (pytest completo + vitest + build)
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** ~45 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 02-01-01 | 01 | 1 | PRIOR-01, PRIOR-02, PRIOR-04 | T-02-01/T-02-02 | Cascada en backend; DTO expone solo campos de dominio con `es_simulado` | integration + ui | `uv run --directory backend pytest tests/test_priorizacion.py -q` | ✅ | ✅ green |
| 02-01-02 | 01 | 1 | PRIOR-02 | T-02-02 | Explicación auditable server-side (fuente/periodo/criterio/limitaciones), sin confianza calculada | integration | `uv run --directory backend pytest tests/test_priorizacion.py -q` | ✅ | ✅ green |
| 02-01-03 | 01 | 1 | PRIOR-01 | T-02-03 | Guardia de contrato cronológico de `/api/eventos` (shape, orden, paginación intactos) | integration | `uv run --directory backend pytest tests/test_api.py -q` | ✅ | ✅ green |
| 02-02-01 | 02 | 2 | PRIOR-01, PRIOR-03 | T-02-01/T-02-04/T-02-08 | Filtros validados (Query ge/le, Literal franja), mes semiabierto, noche cruzando medianoche, limit ≤ 1000 | integration | `uv run --directory backend pytest tests/test_priorizacion.py -q` | ✅ | ✅ green |
| 02-02-02 | 02 | 2 | PRIOR-03, PRIOR-04 | T-02-08 | Indicadores con los MISMOS filtros que la lista; medidas nullable (sin cero engañoso) | integration + ui | `uv run --directory backend pytest tests/test_priorizacion.py -q` | ✅ | ✅ green |
| 02-03-01 | 03 | 3 | PRIOR-02, PRIOR-03, PRIOR-04 | T-02-05/T-02-06/T-02-07 | Modal accesible con cierre triple y foco restaurado; `es_simulado` desde API; `video_url` del DTO sin HTML arbitrario; localStorage con degradación silenciosa | ui | `npm --prefix frontend test -- --run` | ✅ | ✅ green |
| 02-03-02 | 03 | 3 | PRIOR-03, PRIOR-04 | T-02-05 | Estados diferenciados (carga/error/BD vacía/filtro vacío), tema responsive, foco visible | ui + build | `npm --prefix frontend test -- --run` + `npm --prefix frontend run build` | ✅ | ✅ green |
| 02-03-03 | 03 | 3 | PRIOR-02 | — | Manual sin términos prohibidos (Vialyzer/KPI), con marca "Datos simulados" | other | `uv run --directory backend python -c "assert …"` (verify del plan) | ✅ | ✅ green |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

*Suite al cierre de la fase: backend `test_priorizacion.py` 25 passed · frontend vitest 32 passed (4 archivos) · build TypeScript limpio.*

---

## Wave 0 Requirements

Existing infrastructure covers all phase requirements (pytest y vitest existían desde Fase 1; ningún paquete de prueba nuevo — T-02-SC).

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Jerarquía visual de PET y tabla desplazable en navegador real | PRIOR-01 | Comprobación visual del `<human-check>` del plan; complementa las pruebas automáticas | Abrir `/` en escritorio: verificar orden visual por PET, scroll horizontal de tabla, nombre largo "Carrera 56 - Calle 9" íntegro |
| Modal centrado sin scroll y copy bloqueado | PRIOR-02 | Requiere render real de fuentes/tokens CSS (jsdom no pinta) | Abrir panel de explicación: modal centrado, grilla 210px+1fr, sin scroll, pill DATOS SIMULADOS según evento |
| Viewport móvil (tabla, tarjetas 2×2, panel 1 columna) | PRIOR-04 | Media queries no evaluables en jsdom | DevTools < 640px: tabla desplazable, indicadores en 2×2, panel de 1 columna |
| Reproducción de clips .ogv (Theora) | PRIOR-02 | Comportamiento de codecs del navegador | Verificar clip en Chrome/Edge/Firefox; Safari NO reproduce .ogv (decisión abierta registrada en 02-03-SUMMARY) |

*Estos ítems corresponden a los 3 `human_judgment: true` de los SUMMARY (02-01 D5, 02-02 D5, 02-03 D8) y quedan cubiertos por `/gsd-verify-work 02`.*

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all MISSING references (no MISSING — infra existente)
- [x] No watch-mode flags (`--run` en vitest)
- [x] Feedback latency < 60s
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** approved 2026-11-20
