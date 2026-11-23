---
phase: "03"
slug: "flujo-del-usuario-video-recomendaciones-y-decisi-n"
# status lifecycle: draft (seeded by plan-phase) → validated (set by validate-phase §6)
# audit-milestone §5.5 distinguishes NOT-VALIDATED (draft) from PARTIAL (validated + nyquist_compliant: false) (#2117)
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-11-22"
---

# Phase 03 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.
> Fuente: `## Validation Architecture` de `03-RESEARCH.md` (research 2026-11-22, confianza HIGH).

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest >=9.2.0 (backend) · vitest 5.1.0 + Testing Library 16.3.3 (frontend) |
| **Config file** | `backend/pyproject.toml` (`[tool.pytest.ini_options]`) · `frontend/vitest.config.ts` |
| **Quick run command** | `uv run --directory backend pytest tests/test_decisiones.py -x` · `npm --prefix frontend test -- --run` |
| **Full suite command** | `uv run --directory backend pytest tests -ra` · `npm --prefix frontend test -- --run` |
| **Estimated runtime** | ~30 segundos (suite completa backend + frontend) |

---

## Sampling Rate

- **After every task commit:** Run quick run de los archivos tocados (pytest del módulo + vitest del componente)
- **After every plan wave:** Run suite completa backend + frontend
- **Before `/gsd-verify-work`:** Full suite must be green + UAT del recorrido completo de 5 pasos (sketch 004)
- **Max feedback latency:** 60 seconds

---

## Per-Task Verification Map

> Regenerada 2026-11-22 desde los cinco PLAN.md de la fase (revisión del checker: split de 03-02 y renumeración 03/04→04/05).

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 03-01-01 | 01 | 1 | REC-04 | T-03-01 / T-03-02 | Historial inmutable (sin PUT/DELETE); constraint única evento+version; 409 de conflicto; Pydantic v2 en frontera | API (pytest) | `uv run --directory backend pytest tests/test_decisiones.py -x` | ✅ | ✅ green |
| 03-01-02 | 01 | 1 | REC-01/REC-02 | T-03-02 | Catálogos de solo lectura; seed idempotente | API (pytest) | `uv run --directory backend pytest tests/test_recomendaciones.py -x` | ✅ | ✅ green |
| 03-02-01 | 02 | 2 | REC-01 | T-03-03 | Regla determinista documentada; get-or-create con FK íntegra | API (pytest) | `uv run --directory backend pytest tests/test_recomendaciones.py -x` | ✅ | ✅ green |
| 03-02-02 | 02 | 2 | REC-02 / VIDEO-03 | T-03-03 / T-03-04 | SQLAlchemy parametrizado en filtro por causa (?causa_id); 404 operable | API (pytest) | `uv run --directory backend pytest tests/test_recomendaciones.py tests/test_api.py -x` | ✅ | ✅ green |
| 03-03-01 | 03 | 3 | REC-04 (chip D-16/D-17) | T-03-09 | SQLAlchemy parametrizado; subconsulta sin N+1 | API (pytest) | `uv run --directory backend pytest tests/test_priorizacion.py -x` | ✅ | ✅ green |
| 03-03-02 | 03 | 3 | REC-04 (purga) | T-03-05 | 409 al purgar con decisiones; catálogo sobrevive a recargar | API (pytest) | `uv run --directory backend pytest tests/test_ingesta.py -x` | ✅ | ✅ green |
| 03-04-01 | 04 | 3 | VIDEO-01/02/03 | T-03-06 | Texto libre sin `dangerouslySetInnerHTML`; rótulo CLIP DE DEMOSTRACIÓN; playbackRate vía ref | component (vitest) | `npm --prefix frontend test -- --run src/pages/Evento.test.tsx` | ✅ | ✅ green |
| 03-04-02 | 04 | 3 | REC-01/REC-02/REC-03 | T-03-06 / T-03-07 | Sin prellenado (D-10); un solo POST por envío; re-consulta ?causa_id al cambiar causa | component (vitest) | `npm --prefix frontend test -- --run src/pages/Evento.test.tsx` | ✅ | ✅ green |
| 03-04-03 | 04 | 3 | REC-04 (historial) | T-03-07 | Anular vía POST de versión nueva (jamás DELETE) | component (vitest) | `npm --prefix frontend test -- --run src/pages/Evento.test.tsx` | ✅ | ✅ green |
| 03-05-01 | 05 | 4 | REC-04 (memoria D-15) | T-03-08 | Filtros como query params; sin términos prohibidos en UI | component (vitest) | `npm --prefix frontend test -- --run src/pages/Decisiones.test.tsx` | ✅ | ✅ green |
| 03-05-02 | 05 | 4 | D-16/D-17 | — | Chip solo mapea el estado servido por el backend (nunca deriva) | component (vitest) | `npm --prefix frontend test -- --run src/pages/Tablero.test.tsx` | ✅ | ✅ green |
| 03-05-03 | 05 | 4 | — | — | Manuales sin términos prohibidos de marca | docs (assert) | `uv run --directory backend python -c "<asserts de literales de docs/manuales — ver 03-05 Task 3>"` | ✅ | ✅ green |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [x] `backend/tests/test_decisiones.py` — cubre REC-04, historial (v1→v2), anulación, 404/409/422 (03-01 Task 1)
- [x] `backend/tests/test_recomendaciones.py` — cubre REC-01/02: seed por causa (03-01 Task 3), regla del generador + detalle con ?causa_id (03-02)
- [x] `frontend/src/pages/Evento.test.tsx` — cubre VIDEO-01..03, REC-01/03 (MemoryRouter + mock de `cliente.ts`) (03-04)
- [x] `frontend/src/pages/Decisiones.test.tsx` — cubre D-15 (filtros responsable/estado/intersección) (03-05)
- [x] Stub opcional de `HTMLMediaElement.prototype.play` en `frontend/src/test/setup.ts` (Pitfall 3 del research — jsdom no lanza con `play()`) (03-04)

*Nota: los archivos nuevos se crean en la primera tarea de cada plan (Wave 0 del plan); la fila "File Exists" se marca ❌ W0 hasta que el executor los cree. Auditoría 2026-11-23: los cinco archivos existen y corren verdes.*

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Reproducción real del clip .ogv con velocidad 0,25×/0,5× | VIDEO-01/03 | jsdom no decodifica video; solo verifica atributos/props | Abrir `/evento/:id` de un evento con clip; cambiar velocidad; confirmar efecto audible/visible |
| Recorrido completo de 5 pasos (sketch 004: tablero → panel → botón → pantalla → decisión → chip) | REC-04, D-01..D-05 | Flujo E2E entre páginas con estado del servidor | Recorrido manual tras ejecutar cada wave; capturar desviaciones contra UI-SPEC |

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all MISSING references
- [x] No watch-mode flags
- [x] Feedback latency < 60s
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** approved 2026-11-23

## Validation Audit 2026-11-23

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |
