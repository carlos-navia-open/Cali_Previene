---
phase: "01"
slug: "base-t-cnica-y-modelo-de-datos-por-evento"
status: verified
# threats_open = count of OPEN threats at or above workflow.security_block_on severity (the blocking gate)
threats_open: 0
asvs_level: 1
created: "2026-11-18"
---

# Phase 01 — Security

> Per-phase security contract: threat register, accepted risks, and audit trail.

---

## Trust Boundaries

| Boundary | Description | Data Crossing |
|----------|-------------|---------------|
| Navegador → API FastAPI | Toda request `/api/*` cruza desde el front (proxy de Vite en dev) | JSON de catálogos/eventos; query params de filtros y paginación |
| Navegador/CLI → endpoints de ingesta | Operaciones destructivas (purgar/recargar) cruzan por API sin autenticación (brecha transitoria, ver riesgos aceptados) | Órdenes de purga/carga; cuerpo JSON de ingesta |
| Archivo JSON CGM → Proveedor | Datos de entrada externos que alimentan la ingesta | Eventos nearness simulados (fuente intercambiable DATA-03) |
| Query params → consultas SQLAlchemy | Filtros y paginación llegan del cliente hacia la BD | Parámetros de consulta validados por Pydantic |
| Disco → StaticFiles `/media` | Servidor de archivos estáticos al navegador | Clips de demostración bajo `backend/static/clips/` |
| API → reproductor de video (Fase 3) | `video_url` de la respuesta se usará en `<video src>` | URLs relativas bajo `/media/` (por referencia, D-22/D-23) |
| Internet → `scripts/descargar_clips.py` | Contenido de terceros (clips) entra al proyecto por descarga | Clips de bancos libres de derechos con acreditación |
| Documentación → operadores futuros | La doc define cómo se opera y qué brechas quedan abiertas | ADR 0002, manuales de administración y operación |

---

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
|-----------|----------|-----------|----------|-------------|------------|--------|
| T-1-01 | Tampering | Consultas de la API a SQLite | low | mitigate | ORM SQLAlchemy con consultas parametrizadas; prohibido construir SQL con f-strings (ASVS V5). Verificado: sin `text()` ni SELECT por f-string/`.format()` en `backend/app/` | closed |
| T-1-02 | Information Disclosure | Montaje `/media` (StaticFiles) | low | mitigate | StaticFiles de Starlette normaliza rutas; nunca construir rutas de archivo desde input del usuario. Refuerzo: catch-all del SPA resuelve y valida con `is_relative_to(_DIST)` (CR-01, anti path traversal `/%2e%2e`) | closed |
| T-1-03 | Tampering | `video_url` en `evento_nearness` | medium | mitigate | Solo rutas relativas `/media/clips/{slug}{ext}` generadas por el proveedor (`generador.py::_video_url`), nunca URLs arbitrarias (evita SSRF/redirección). `test_tracer` assertion: video_url bajo /media/ | closed |
| T-1-04 | Elevation of Privilege | Página `/admin` y endpoints de ingesta sin autenticación | medium | accept | Brecha transitoria aceptada y diferida a Fase 5 (ROLE-01..03); demo local en 127.0.0.1 sin exposición de red; documentada en ADR 0002 (nunca silenciosa). Ver Accepted Risks Log | closed |
| T-1-05 | Tampering | Query params y bodies de ingesta/consulta | medium | mitigate | Pydantic valida todo query/body (`schemas/api.py`, `schemas/proveedor.py`); SQLAlchemy parametriza; prohibido validar a mano (ASVS V5) | closed |
| T-1-06 | Tampering | Integridad de la marcación simulado | medium | mitigate | `es_simulado` NOT NULL default TRUE en modelo y API; purga todo-o-nada que solo borra `es_simulado=TRUE`. Verificado: `test_ingesta.py::test_purgar_borra_solo_simulados_y_recarga` — los eventos reales sobreviven (D-09/D-11) | closed |
| T-1-07 | Tampering | Uso de `video_url` en el front | medium | mitigate | El front solo construirá URLs desde rutas relativas bajo `/media/` que llegan de la API; el reproductor llega en Fase 3 (D-10). Hoy el front solo consume JSON tipado vía fetch — sin ejecución de URLs | closed |
| T-1-08 | Tampering | Render de datos de la API en React | low | mitigate | React escapa por defecto; prohibido `dangerouslySetInnerHTML`; textos de la UI en constantes propias. Verificado: 0 ocurrencias de `dangerouslySetInnerHTML`/`innerHTML` en `frontend/src/` | closed |
| T-1-09 | Tampering | Clips descargados de terceros | medium | mitigate | Solo bancos libres de derechos (Pexels/Pixabay) con acreditación por clip en `docs/operacion/clips.md` (D-21); rótulo "CLIP DE DEMOSTRACIÓN" en el reproductor llega en Fase 3 (D-10); Ley 1581: material de banco libre, no grabaciones propias de personas identificables | closed |
| T-1-10 | Information Disclosure | Brecha `/admin` sin autenticación omitida en la documentación | high | mitigate | ADR 0002 (`docs/adr/0002-admin-sin-autenticacion-brecha-transitoria.md`) registra la brecha como aceptada con cierre explícito en Fase 5 — la documentación es el mecanismo anti-silencio | closed |
| T-1-11 | Information Disclosure | Montaje `/media` → `backend/static` en `main.py` (G-01-13) | low | mitigate | `backend/static` solo contiene `clips/` (la BD vive en `backend/data/cali_previene.db`, fuera del montaje); StaticFiles sirve solo lectura; el guard del catch-all del SPA excluye `api/` y `media/` | closed |
| T-1-SC | Tampering | Instalaciones npm/uv del scaffold (supply chain) | high | mitigate | Package Legitimacy Audit de 01-RESEARCH.md: todos los paquetes Approved con repos oficiales, sin [SLOP] ni postinstall sospechosos; solo versiones de la tabla verificada (aplica a planes 01-01, 01-02; 01-05 no instala paquetes nuevos) | closed |

*Status: open · closed · open — below high threshold (non-blocking)*
*Severity: critical > high > medium > low — only open threats at or above workflow.security_block_on count toward threats_open*
*Disposition: mitigate (implementation required) · accept (documented risk) · transfer (third-party)*

---

## Accepted Risks Log

| Risk ID | Threat Ref | Rationale | Accepted By | Date |
|---------|------------|-----------|-------------|------|
| AR-1 | T-1-04 | Página `/admin` y endpoints de ingesta sin autenticación: brecha transitoria de Fase 1, diferida a Fase 5 (ROLE-01..03). Demo local en el equipo de Melissa, uvicorn en 127.0.0.1 sin exposición de red. Documentada en ADR 0002 — nunca silenciosa | ADR 0002 (plan 01-04, propietario canónico del ID en la fase) | 2026-11-18 |

*Accepted risks do not resurface in future audit runs.*

---

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|------------|---------------|--------|------|--------|
| 2026-11-18 | 12 | 12 | 0 | gsd-secure-phase (orchestrator, L1 grep verification + short-circuit ASVS L1) |

---

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [x] `threats_open: 0` confirmed
- [x] `status: verified` set in frontmatter

**Approval:** verified 2026-11-18
