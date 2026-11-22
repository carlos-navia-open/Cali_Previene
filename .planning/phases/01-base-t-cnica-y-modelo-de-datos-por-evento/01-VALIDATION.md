---
phase: "01"
slug: "base-t-cnica-y-modelo-de-datos-por-evento"
# status lifecycle: draft (seeded by plan-phase) → validated (set by validate-phase §6)
# audit-milestone §5.5 distinguishes NOT-VALIDATED (draft) from PARTIAL (validated + nyquist_compliant: false) (#2117)
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-11-18"
---

# Phase 01 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.
> Reconstruido retroactivamente (State B) desde PLAN/SUMMARY/VERIFICATION — la fase ya está ejecutada, UAT pasada y verificada 17/17.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 9.2.0 (backend) + Vitest/Testing Library (frontend) |
| **Config file** | `backend/pyproject.toml` (pytest) · `frontend/vitest.config.ts` (Vitest) |
| **Quick run command** | `npm --prefix frontend test -- --run` |
| **Full suite command** | `npm run test` (raíz: Vitest + pytest) |
| **Estimated runtime** | ~41 s (Vitest 7 s + pytest 34 s) |

---

## Sampling Rate

- **After every task commit:** Run `npm --prefix frontend test -- --run`
- **After every plan wave:** Run `npm run test`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 45 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 01-01-01 | 01-01 | 1 | DATA-01, DATA-02, DATA-03 | T-1-01/02/03 | Ruta viva extremo a extremo: /admin carga fuente simulada y muestra estado (es_simulado=true, video_url bajo /media/) | e2e tracer | `uv run --directory backend pytest tests/test_tracer.py -q` | ✅ `backend/tests/test_tracer.py` | COVERED |
| 01-01-02 | 01-01 | 1 | DATA-01..03 | T-1-SC | Herramientas raíz, .gitignore (clips/BD fuera de git), ejecución local documentada | suite | `npm run test` | ✅ raíz | COVERED |
| 01-02-01 | 01-02 | 2 | DATA-01..03 | T-1-05 | Calibración del generador demostrada: tolerancia n-aware, proporciones 3·SE, top-1 del ranking | unit | `uv run --directory backend pytest tests/test_calibracion.py -q` | ✅ `backend/tests/test_calibracion.py` | COVERED |
| 01-02-02 | 01-02 | 2 | DATA-02 | T-1-06 | Purga/recarga todo-o-nada que solo borra es_simulado=TRUE; registro de ingesta; CLI = mismo servicio | unit | `uv run --directory backend pytest tests/test_ingesta.py -q` | ✅ `backend/tests/test_ingesta.py` | COVERED |
| 01-02-03 | 01-02 | 2 | DATA-02, DATA-03 | T-1-01/05 | API de consulta: catálogos con peso, eventos con filtros y paginación estable con total | unit/API | `uv run --directory backend pytest tests/test_api.py -q` | ✅ `backend/tests/test_api.py` | COVERED |
| 01-03-01 | 01-03 | 3 | DATA-01, DATA-03 | T-1-08 | Página /admin completa: 3 operaciones + resumen; modal de purga accesible (Escape + foco) | component | `npm --prefix frontend test -- --run` | ✅ `frontend/src/pages/Admin.test.tsx` | COVERED |
| 01-03-02 | 01-03 | 3 | DATA-01, DATA-03 | T-1-07/08 | Cascarón de marca pulido; React escapa por defecto, sin dangerouslySetInnerHTML | component | `npm --prefix frontend test -- --run` | ✅ `frontend/src/App.test.tsx`, `Layout.test.tsx` | COVERED |
| 01-04-01 | 01-04 | 3 | DATA-02, DATA-03 | T-1-09 | Clips descargables idempotentes (stdlib) con acreditación D-21; solo bancos libres de derechos | script | `uv run python scripts/descargar_clips.py` | ✅ `scripts/descargar_clips.py` | COVERED |
| 01-04-02 | 01-04 | 3 | DATA-03 | T-1-10 | Doc de operación + guía defendible del generador (FUENTE_EVENTOS, lognormal, respaldo BD) | doc-grep | `uv run python -c "...assert 'FUENTE_EVENTOS' in g and 'lognormal' in g..."` | ✅ `docs/datos/generador.md`, `docs/operacion/README.md` | COVERED |
| 01-04-03 | 01-04 | 3 | DATA-01..03 | T-1-04/10 | ADRs: brecha /admin aceptada con cierre en Fase 5 (nunca silenciosa); esqueletos de manuales | doc-grep | `uv run python -c "...assert 'Fase 5' in a and 'aceptada'..."` | ✅ `docs/adr/0002`, `docs/manuales/*` | COVERED |
| 01-05-01 | 01-05 | 5 | DATA-02, DATA-03 | T-1-02/11 | Contrato único de video: cada video_url de la API responde 200 con Content-Type video/* (G-01-13) | regression | `uv run --directory backend pytest -q tests/test_tracer.py` | ✅ `test_toda_video_url_de_la_api_sirve_el_clip_real` | COVERED |
| 01-05-02 | 01-05 | 5 | DATA-02 | T-1-05 | CLI a prueba de cp1252: resumen Unicode (→, ·) y exit 0 sin traceback (G-01-12) | regression | `uv run --directory backend pytest -q tests/test_ingesta.py` | ✅ `test_cli_resumen_unicode_en_stream_cp1252` | COVERED |

*Estado de la suite al validar (2026-11-18): Vitest 11/11 + pytest 28/28 = 39 pruebas en verde, ninguna deshabilitada ni skipeada.*

---

## Wave 0 Requirements

*Existing infrastructure covers all phase requirements.* — pytest y Vitest ya estaban instalados por el plan 01-01 (Package Legitimacy Audit, T-1-SC); no hizo falta Wave 0 de stubs.

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Juicio estético/visual general (marca, paleta, contraste, responsive) | Requisito de accesibilidad/usabilidad (no técnico) | El juicio visual no es verificable por grep ni por pruebas automatizadas | Ya registrado como verificación humana en `01-VERIFICATION.md` (human_verification #1) y pendiente de cierre en `01-UAT.md` — revisar la app en escritorio y móvil |
| Calidad y pertinencia del contenido de los 5 clips (~10 s de contexto pre-evento, D-08) | DATA-02 (video_url) | La idoneidad audiovisual es un juicio humano; los tests solo prueban firma binaria y HTTP 200 video/* | Ya registrado como verificación humana en `01-VERIFICATION.md` (human_verification #2) — revisar los clips contra la acreditación de `docs/operacion/clips.md` |

*Estas 2 verificaciones humanas ya están documentadas en el informe de verificación de la fase; no son huecos Nyquist (no existe comportamiento automatizable sin cubrir).*

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all MISSING references (no MISSING references)
- [x] No watch-mode flags
- [x] Feedback latency < 45s
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** approved 2026-11-18 (gsd-validate-phase, State B — reconstrucción desde artefactos, suite 39/39 en verde)
