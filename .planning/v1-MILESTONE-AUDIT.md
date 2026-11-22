---
milestone: v1 (implícito — roadmap completo, sin versión explícita)
audited: 2026-11-18
status: tech_debt
scores:
  requirements: 3/27
  phases: 1/5
  integration: 9/9
  flows: 6/6
nyquist:
  compliant_phases: 1
  partial_phases: 0
  not_validated_phases: 0
  missing_phases: 0
  overall: compliant
gaps: []          # sin bloqueos críticos en el alcance auditado
tech_debt:
  - phase: 01
    items:
      - "Riesgo aceptado: /admin y endpoints de ingesta sin autenticación (ADR 0002, cierre obligatorio Fase 5 — ROLE-01..03)"
      - "video_url congela la extensión al momento de la ingesta: cargar antes de descargar clips deja .mp4 → 404 hasta recargar (docs lo mitigan; sin aviso en runtime)"
      - "ErrorApi.estado nunca se lee (solo .message); los agregados se persisten pero aún no tienen API de lectura (Fase 4 por diseño)"
      - "Verificaciones humanas pendientes de cierre en UAT: juicio estético/visual y calidad del contenido de los clips (01-VERIFICATION.md human_verification)"
---

# Milestone Audit — v1 (parcial: 1/5 fases)

> **Nota de alcance:** el roadmap de Cali Previene no define un milestone con versión explícita; se auditó el alcance actualmente ejecutado (Fase 1, la única con directorio en `.planning/phases/`). Las fases 2–5 están planeadas pero fuera del alcance de esta auditoría — sus requisitos figuran como *Pending* en la trazabilidad, **no son huecos**.

## Cobertura de requisitos (3 fuentes cruzadas)

| REQ | Descripción (resumen) | Fase | VERIFICATION | SUMMARY frontmatter | REQUIREMENTS | Estado |
|-----|----------------------|------|--------------|---------------------|--------------|--------|
| DATA-01 | Ingesta de eventos nearness desde la Plataforma CGM | 1 | passed (17/17) | listado en 5/5 summaries | [x] | ✅ satisfied |
| DATA-02 | Modelo nacido del evento (PET, actores, video_url) | 1 | passed | listado en 4/5 | [x] | ✅ satisfied |
| DATA-03 | Datos simulados marcados, fuente intercambiable | 1 | passed | listado en 5/5 | [x] | ✅ satisfied |

- **Huérfanos:** 0 (todo requisito de la fase en alcance aparece en su VERIFICATION.md).
- **Requisitos de fases 2–5 (PRIOR, VIDEO, REC, EXEC, COMP, ROLE, EXPORT):** fuera de alcance — pendientes por diseño del roadmap.

## Integración cruzada (gsd-integration-checker)

**Veredicto: INTEGRATION OK** — 9/9 conexiones WIRED, 6/6 flujos E2E PASS.

| De → A | Estado | REQ |
|--------|--------|-----|
| `factory.get_proveedor()` → `ServicioIngesta` (única bifurcación FUENTE_EVENTOS) | WIRED | DATA-03 |
| ABC `ProveedorEventos` → `ProveedorSimuladoCGM` (JSON, ruta por `Path(__file__)`) | WIRED | DATA-01/03 |
| `ServicioIngesta` → 4 endpoints API + CLI (mismo servicio, D-13) | WIRED | DATA-01 |
| `FuenteNoDisponible` → 503 API / exit 2 CLI (operable) | WIRED | DATA-03 |
| `EstadoIngestaDTO` ↔ `EstadoIngesta` (cliente.ts, campo por campo) | WIRED | DATA-01 |
| Códigos 201/200/200/200 backend ↔ frontend (`respuesta.ok`) | WIRED | DATA-01 |
| `slug_interseccion` → `_video_url` → `descargar_clips.py` (mismos 5 slugs) | WIRED | DATA-02 |
| Contrato de video `/media/clips/{slug}{ext}` ↔ montaje ↔ docs (G-01-13) | WIRED | DATA-02 |
| Vite proxy `/api`+`/media` → :8000; rutas `/`+`/admin` | WIRED | DATA-01/03 |

**Flujos E2E:** carga desde /admin ✅ · purga con confirmación (solo simulados) ✅ · recarga en un paso ✅ · consulta con filtros/paginación ✅ · video por referencia ✅ · fuente intercambiable con fallo operable ✅

## Deuda técnica y riesgos (no bloqueantes)

1. **Brecha /admin sin autenticación** — aceptada en ADR 0002 con cierre obligatorio en Fase 5. Es la deuda mayor del milestone; tracked en `01-SECURITY.md` (T-1-04 / AR-1).
2. **Extensión de video_url congelada en la ingesta** — si se carga antes de descargar clips, quedan `.mp4` → 404 hasta recargar. Mitigado por docs (`docs/operacion/clips.md`); considerar aviso en runtime en Fase 3.
3. **`ErrorApi.estado` sin uso** y **agregados sin API de lectura** — consumo previsto en fases 3–4; no es código muerto permanente.
4. **2 verificaciones humanas** de UAT pendientes de cierre formal (estética visual, contenido de clips).

## Nyquist

| Fase | VALIDATION.md | Compliant | Acción |
|------|---------------|-----------|--------|
| 01 | existe (status: validated) | ✅ true | — |

Overall: **compliant** (1/1 fases en alcance).
