---
phase: "03"
slug: "flujo-del-usuario-video-recomendaciones-y-decisi-n"
# status lifecycle: draft (seeded by plan-phase) → validated (set by validate-phase §6)
# audit-milestone §5.5 distinguishes NOT-VALIDATED (draft) from PARTIAL (validated + nyquist_compliant: false) (#2117)
status: draft
nyquist_compliant: false
wave_0_complete: false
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

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 03-01-01 | 01 | 1 | VIDEO-01/02 | T-03-01 / — | Texto libre sin `dangerouslySetInnerHTML`; rótulo CLIP DE DEMOSTRACIÓN | component (vitest) | `npm --prefix frontend test -- --run src/pages/Evento.test.tsx` | ❌ W0 | ⬜ pending |
| 03-01-02 | 01 | 1 | VIDEO-03 | — | N/A | component | `npm --prefix frontend test -- --run src/pages/Evento.test.tsx` (playbackRate vía ref) | ❌ W0 | ⬜ pending |
| 03-02-01 | 02 | 1 | REC-02 | T-03-02 | Pydantic v2 en frontera del catálogo; `Literal` en causa | API (pytest) | `uv run --directory backend pytest tests/test_recomendaciones.py -x` | ❌ W0 | ⬜ pending |
| 03-02-02 | 02 | 1 | REC-01 | T-03-02 | SQLAlchemy parametrizado en filtro por causa | API + component | `uv run --directory backend pytest tests/test_recomendaciones.py -x` · vitest Evento `-t causa` | ❌ W0 | ⬜ pending |
| 03-03-01 | 03 | 2 | REC-03 | T-03-03 | Longitud máxima en `texto_final`/`apoyo_externo`; XSS-safe (React text node) | component | `npm --prefix frontend test -- --run src/components/FormularioDecision.test.tsx` | ❌ W0 | ⬜ pending |
| 03-03-02 | 03 | 2 | REC-04 | T-03-04 | Historial inmutable por API (sin PUT/DELETE); 409 en conflicto | API + component | `uv run --directory backend pytest tests/test_decisiones.py -x` · vitest Decisiones | ❌ W0 | ⬜ pending |
| 03-04-01 | 04 | 2 | D-16/D-17 | — | N/A | component | `npm --prefix frontend test -- --run src/pages/Tablero.test.tsx` (extender: chip + filtro) | ✅ | ⬜ pending |
| 03-04-02 | 04 | 2 | Purga segura | T-03-05 | 409 al purgar con decisiones; catálogo sobrevive a recargar | API | `uv run --directory backend pytest tests/test_ingesta.py -x -t purga` | ✅ (extender) | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `backend/tests/test_decisiones.py` — cubre REC-04, historial (v1→v2), anulación, 404s, 409 de purga
- [ ] `backend/tests/test_recomendaciones.py` — cubre REC-01/02, seed de catálogo por causa probable
- [ ] `frontend/src/pages/Evento.test.tsx` — cubre VIDEO-01..03, REC-01/03 (MemoryRouter + mock de `cliente.ts`)
- [ ] `frontend/src/pages/Decisiones.test.tsx` — cubre D-15 (filtros responsable/estado/intersección)
- [ ] Stub opcional de `HTMLMediaElement.prototype.play` en `frontend/src/test/setup.ts` (Pitfall 3 del research — jsdom no lanza con `play()`)

*Nota: los archivos nuevos se crean en la primera tarea de cada plan (Wave 0 del plan); la fila "File Exists" se marca ❌ W0 hasta que el executor los cree.*

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Reproducción real del clip .ogv con velocidad 0,25×/0,5× | VIDEO-01/03 | jsdom no decodifica video; solo verifica atributos/props | Abrir `/evento/:id` de un evento con clip; cambiar velocidad; confirmar efecto audible/visible |
| Recorrido completo de 5 pasos (sketch 004: tablero → panel → botón → pantalla → decisión → chip) | REC-04, D-01..D-05 | Flujo E2E entre páginas con estado del servidor | Recorrido manual tras ejecutar cada wave; capturar desviaciones contra UI-SPEC |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 60s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
