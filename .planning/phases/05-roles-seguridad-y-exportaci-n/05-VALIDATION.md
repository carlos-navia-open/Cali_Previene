---
phase: "5"
slug: "roles-seguridad-y-exportaci-n"
# status lifecycle: draft (seeded by plan-phase) → validated (set by validate-phase §6)
# audit-milestone §5.5 distinguishes NOT-VALIDATED (draft) from PARTIAL (validated + nyquist_compliant: false) (#2117)
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-11-25"
---

# Phase 5 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 8.x (backend) + vitest 3.x / React Testing Library (frontend) |
| **Config file** | `backend/pyproject.toml` / `frontend/vitest.config.ts` |
| **Quick run command** | `uv run --directory backend pytest tests -q` |
| **Full suite command** | `uv run --directory backend pytest tests -q` && `npm --prefix frontend test -- --run` |
| **Estimated runtime** | ~7 minutos (backend ~6 min por argon2 + frontend ~30 s) |

---

## Sampling Rate

- **After every task commit:** Run `uv run --directory backend pytest tests -q` (o el test del módulo tocado)
- **After every plan wave:** Run full suite (backend + frontend)
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 30 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 05-01-T1 | 05-01 | 1 | ROLE-01, ROLE-03 | T-5-01..T-5-03, T-5-06..T-5-08 | Login, sesión deslizante, hash argon2id, sin password_hash en DTOs | unit/integración | `uv run --directory backend pytest tests/test_auth.py -q` | ✅ | ✅ green |
| 05-01-T2 | 05-01 | 1 | ROLE-01, ROLE-02, ROLE-03 | T-5-04, T-5-05 | Matriz de permisos server-side y guard de propiedad | unit/integración | `uv run --directory backend pytest tests/test_roles_matriz.py -q` | ✅ | ✅ green |
| 05-02-T1 | 05-02 | 2 | ROLE-03 | T-5-01 | /media autenticado + bitácora de descargas | unit/integración | `uv run --directory backend pytest tests/test_bitacora.py -q` | ✅ | ✅ green |
| 05-02-T2 | 05-02 | 2 | ROLE-01 | — | CRUD de usuarios solo administracion | unit/integración | `uv run --directory backend pytest tests/test_usuarios.py -q` | ✅ | ✅ green |
| 05-03-T1..T2 | 05-03 | 3 | ROLE-01, ROLE-02 | — | Menú por rol y vista Mis casos | unit | `npm --prefix frontend test -- --run src/pages/MisCasos.test.tsx` | ✅ | ✅ green |
| 05-04-T1 | 05-04 | 4 | EXPORT-01..04, ROLE-03 | — | Exportaciones con sesión y bitácora | unit/integración | `uv run --directory backend pytest tests/test_exportacion.py -q` | ✅ | ✅ green |
| 05-04-T2 | 05-04 | 4 | EXPORT-01..04 | — | Página /exportar con 4 fichas | unit | `npm --prefix frontend test -- --run src/pages/Exportar.test.tsx` | ✅ | ✅ green |
| 05-05-T1..T2 | 05-05 | 5 | ROLE-01 | — | CRUD catálogo solo administracion, 409 con referencias | unit/integración | `uv run --directory backend pytest tests/test_catalogos_crud.py -q` | ✅ | ✅ green |
| 05-06-T1 | 05-06 | 2 | ROLE-01 | T-5-06 | Aviso de inactividad a los 28 min | unit | `npm --prefix frontend test -- --run src/components/AvisoInactividad.test.tsx` | ✅ | ✅ green |

*Mapa completado tras la creación de los PLAN.md (iteración 2 del plan-checker); auditado 2026-11-29 con los nombres reales de test creados en ejecución (test_usuarios.py, test_catalogos_crud.py, AvisoInactividad.test.tsx).*

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [x] `backend/tests/test_roles_matriz.py` — tests reales ROLE-01..03 (creados en 05-01; sin stubs necesarios)
- [x] `backend/tests/test_exportacion.py` — tests reales EXPORT-01..04 (creados en 05-04)
- [x] Dependencias nuevas (`pwdlib[argon2]`, `openpyxl`, `reportlab`) instaladas con Package Legitimacy Audit aprobado (05-RESEARCH)

*Los planes crearon los tests reales desde la primera tarea — no se requirieron stubs Wave 0.*

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Layout legible del PDF (ficha, informe, comparativo) | EXPORT-01, EXPORT-02, EXPORT-03 | El render visual no es asertable en pytest | Abrir el PDF generado y verificar secciones, acentos y paginación |
| Flujo de login end-to-end en navegador | ROLE-01 | Requiere navegador real | Login con usuario de cada rol y verificar redirección/vistas |

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all MISSING references (0 gaps — tests reales creados en ejecución)
- [x] No watch-mode flags
- [x] Feedback latency < 30s (comando rápido = módulo tocado; suite completa ~7 min)
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** approved 2026-11-29

## Validation Audit 2026-11-29

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |
