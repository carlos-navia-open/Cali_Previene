---
phase: "02"
slug: "motor-de-priorizaci-n-y-tablero"
status: verified
# threats_open = count of OPEN threats at or above workflow.security_block_on severity (the blocking gate)
threats_open: 0
asvs_level: 1
created: "2026-11-20"
---

# Phase 02 — Security

> Per-phase security contract: threat register, accepted risks, and audit trail.

---

## Trust Boundaries

| Boundary | Description | Data Crossing |
|----------|-------------|---------------|
| Navegador → API | Query params no confiables eligen mes, filtros, franja y página. | Query params manipulables (anio/mes/offset/limit/IDs/franja) |
| ORM/BD → DTO | Filas y referencias de video pasan a la interfaz institucional. | Datos de eventos, `es_simulado`, `video_url` (referencia de medio) |
| Consulta agregada → indicadores | Catálogo y conteos se convierten en síntesis de decisión. | Agregados del periodo filtrado |
| Navegador/localStorage → estado UI | Datos locales manipulables, JSON malformado o storage denegado. | IDs de intersecciones fijadas, coach-mark |
| Campo video_url → reproductor | Referencia de medio almacenada se representa en HTML del navegador. | URL de clip demostrativo |
| UI → documentación del usuario | Instrucciones deben reflejar comportamiento real y sus advertencias. | Manual de consulta en español |

---

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
|-----------|----------|-----------|----------|-------------|------------|--------|
| T-02-01 | Tampering | Query params de `/api/prioridades` | medium | mitigate | Validación FastAPI `Query` (anio 2000–2100, mes 1–12, offset ≥ 0, limit 1–1000, franja `Literal`) y SELECT parametrizado con SQLAlchemy (`routers/prioridades.py`). | closed |
| T-02-02 | Information Disclosure | DTO de prioridad | medium | mitigate | `PrioridadDTO` (Pydantic v2) expone solo campos de dominio requeridos, conserva `es_simulado` por evento y `video_url` como referencia nullable (`schemas/api.py`). | closed |
| T-02-03 | Tampering | Router prioridades nuevo vs. modo cronológico | medium | mitigate | SQL parametrizado en el router nuevo; guardia de contrato `test_eventos_contrato_cronologico_intacto_tras_motor_prioridades` en `tests/test_api.py` (mismo shape, orden por fecha, paginación estable, sin modo prioridad en `/api/eventos`). | closed |
| T-02-04 | Denial of Service | Paginación y agregaciones | medium | mitigate | `limit: Query(100, ge=1, le=1000)` acota el page size a 1000; consultas acotadas por anio/mes antes de agregar. | closed |
| T-02-05 | Tampering | `cp:intersecciones-fijadas` (localStorage) | low | mitigate | `preferencias.ts` valida JSON como array de IDs numéricos, atrapa parse/Storage errors con degradación silenciosa y nunca se usa como autorización. | closed |
| T-02-06 | Spoofing | Marca simulada y video | medium | mitigate | Marca "Datos simulados" lee `es_simulado` entregado por la API; clip demostrativo y evento sin URL diferenciados (verificado en `Tablero.test.tsx`, caso T-02-06). | closed |
| T-02-07 | Information Disclosure | Modal y video referenciado | medium | mitigate | `<video src={prioridad.video_url}>` consume la referencia validada por el modelo; sin `dangerouslySetInnerHTML` ni URLs arbitrarias desde query params. | closed |
| T-02-08 | Tampering | Filtros API (indicadores) | medium | mitigate | Validación `Query` idéntica en `/api/indicadores` (mismos límites, franja `Literal`, regla anio/mes juntos → 422); expresiones parametrizadas vía `ServicioPriorizacion`. | closed |
| T-02-SC | Tampering | Instalación de paquetes npm/pip | high | mitigate | Cero dependencias nuevas en la fase: `pyproject.toml` (fastapi, uvicorn, sqlalchemy, pydantic, pydantic-settings, fastapi-cli — todas de Fase 1) y `package.json` (bootstrap, react, react-bootstrap, react-router-dom) sin adiciones de fase 2. | closed |

*Status: open · closed · open — below high threshold (non-blocking)*
*Severity: critical > high > medium > low — only open threats at or above workflow.security_block_on count toward threats_open*
*Disposition: mitigate (implementation required) · accept (documented risk) · transfer (third-party)*

---

## Accepted Risks Log

| Risk ID | Threat Ref | Rationale | Accepted By | Date |
|---------|------------|-----------|-------------|------|

*Accepted risks do not resurface in future audit runs.*

No accepted risks.

---

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|------------|---------------|--------|------|--------|
| 2026-11-20 | 9 | 9 | 0 | GitHub Copilot (orchestrator, L1 grep verification) |

---

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [x] `threats_open: 0` confirmed
- [x] `status: verified` set in frontmatter

**Approval:** verified 2026-11-20
