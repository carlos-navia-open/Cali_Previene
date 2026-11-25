---
phase: "04"
slug: "ejecuci-n-seguimiento-y-comparativo-antes-despu-s"
status: verified
# threats_open = count of OPEN threats at or above workflow.security_block_on severity (the blocking gate)
threats_open: 0
asvs_level: 1
created: "2026-11-23"
---

# Phase 04 — Security (Ejecución, seguimiento y comparativo antes/después)

> Contrato de seguridad por fase: registro de amenazas, riesgos aceptados y traza de auditoría.
> Auditoría inicial (2026-11-23, Estado B): 4 PLANs con `<threat_model>` + 4 SUMMARYs, contrastados contra el código implementado.
> Re-auditoría (2026-11-25, Estado A): incorpora las amenazas de 04-05 (T-04-13/T-04-14), único plan ejecutado tras la auditoría inicial (frontend-only, sin tocar backend ni mitigaciones previas).

---

## Trust Boundaries

| Límite | Descripción | Data Crossing |
|----------|-------------|---------------|
| Navegador → API (multipart) | Binarios, nota, fechas y responsable no confiables: tipos, tamaños e identidades se validan server-side (04-01). | Binarios de evidencia (JPG/PNG/WebP/PDF), nota, fecha real, responsable_id. |
| Navegador → API (cierre/parámetros) | Identidad de quien valida autodeclarada de catálogo (ADR-0002) — separación de funciones de FLUJO, no de seguridad. Valores numéricos de umbrales validados en Pydantic (0 < crítico < alto). | cerrada_por_id, observaciones; critico_max/alto_max. |
| Disco → BD | Los binarios viven en `static/evidencias/` con nombre UUID server-side; la BD solo guarda rutas relativas servidas por `/media`. | Rutas relativas `evidencias/{uuid}{ext}`; `nombre_original` solo trazabilidad. |
| Fuente simulada → BD | El sembrado demo escribe decisiones/ejecuciones: bajo la guardia de purga existente (409) y marcas deterministas de idempotencia. | Decisiones/ejecuciones demo (`es_simulado=True`). |
| Usuario → navegador | La validación cliente (archivos, campos) es solo UX: el atacante la elude — la real es server-side (04-01/04-02). | Formularios de ejecución, cierre y umbrales. |
| Backend → navegador | Todo estado/etiqueta/conteo/cifra llega servido (C-2): el cliente jamás deriva datos de negocio ni bandas con umbrales hardcodeados (WR-06). | DTOs de seguimiento, detalle y comparativo. |

---

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
|-----------|----------|-----------|----------|-------------|------------|--------|
| T-04-01 | Tampering/Elevation | guardar_evidencia (rutas en disco) | high | mitigate | Nombre de archivo generado server-side — `uuid4().hex` + extensión whitelist derivada de magic bytes (`services/ejecucion.py:339-343`); `archivo.filename` JAMÁS participa en rutas (solo `nombre_original` trazabilidad, truncado a 255). Prueba: assert de stem de 32 hex en `test_ejecucion.py:198-200`. | closed |
| T-04-02 | Tampering | POST /ejecucion (tipo de archivo mentiroso) | high | mitigate | Triple validación server-side en `_validar_evidencia` (`services/ejecucion.py:303-331`): magic bytes JPEG/PNG/WebP/PDF (firma WebP real en índice 8-12, fix WR-02) + extensión derivada del prefijo + content-type whitelist; rechazo 422 con copy operable. Prueba: `test_archivo_mentiroso_o_excesivo_422` (cabecera EXE `MZ` con content-type mentiroso → 422). | closed |
| T-04-03 | Denial of Service | POST /ejecucion (tamaño/cantidad) | medium | mitigate | Límite 10 MB por archivo (`TAMANO_MAXIMO`), máximo 10 archivos (`MAXIMO_ARCHIVOS`), lectura acotada `read(TAMANO_MAXIMO + 1)` y rechazo temprano 422 (`services/ejecucion.py:30-33, 155-157, 314-317`). Pruebas: 10 MB + 1 byte → 422; 11 archivos → 422. | closed |
| T-04-04 | Spoofing/Elevation | endpoints de ejecución/cierre/seguimiento sin autenticación | medium | accept | Brecha transitoria documentada en ADR-0002: identidades autodeclaradas de catálogos; la separación ejecutar/cerrar es de flujo (D-06, con guard server-side "no juez y parte" en `services/ejecucion.py:282-285`); el control de acceso real llega en Fase 5 (ROLE-01..03). | closed |
| T-04-05 | Information Disclosure/Compliance | evidencias fotográficas de personas en espacio público | medium | mitigate | Las evidencias viven solo en el servidor del piloto (`static/evidencias/`), servidas por el mount `/media` existente (`main.py:90`) sin exposición pública nueva; salvaguardas completas de Ley 1581/2012 en Fase 5 (ROLE-03). En pruebas ningún binario entra al repo (fixture `evidencias_tmp` → tmp_path). | closed |
| T-04-06 | Tampering | consultas de seguimiento/detalle (SQL) | low | mitigate | SQLAlchemy parametrizado en todo el código nuevo (patrón existente): `select().where()` en `routers/seguimiento.py`, `services/ejecucion.py`, `services/priorizacion.py`; sin `text()` ni f-strings en SQL (grep verificado). | closed |
| T-04-07 | Tampering | GET/PUT /api/parametros/bandas sin autenticación | medium | accept | Brecha transitoria documentada en ADR-0002 (pantalla /admin sin login desde Fase 1); el PUT valida estructura server-side (0 < X < Y — `schemas/parametros.py:11-18`) y el control de acceso real llega en Fase 5 (ROLE-01..03). | closed |
| T-04-08 | Tampering | validaciones de formulario en el cliente (nota, fotos, quien cierra) | low | mitigate | La validación cliente es solo UX (`RegistroEjecucion.tsx`, `DropzoneEvidencia.tsx`); las reglas reales (≥1 foto, nota, identidad del cierre, límites de archivo) las aplica el backend de 04-01 — el cliente jamás confía en su propio input. Pruebas backend de los 3 copies + límites. | closed |
| T-04-09 | Tampering | edición de umbrales desde el cliente | medium | mitigate | La validación estructural (0 < crítico < alto, valores > 0) vive en Pydantic server-side (`schemas/parametros.py` — `Field(gt=0)` + `model_validator`); el front muestra el 422 operable SIN perder los valores escritos (borrador de texto, fix WR-03) y nunca asume éxito sin respuesta. Pruebas: `test_put_invalido_422_operable` + Admin.test U3. | closed |
| T-04-10 | Tampering | consultas de ventanas del comparativo (SQL) | low | mitigate | SQLAlchemy parametrizado en `services/comparativos.py` (select/where/join); sin f-strings en SQL; ventanas calculadas con datetime normalizado (Pitfall 7 — `comparativos.py:91-93`). | closed |
| T-04-11 | Spoofing/Elevation | acciones de ejecución/cierre sin autenticación (interfaz) | medium | accept | Misma brecha transitoria de ADR-0002: la separación ejecutar/cerrar es de flujo (D-06) y la identidad es autodeclarada de catálogos; control real en Fase 5. | closed |
| T-04-12 | Spoofing/Elevation | sección de administración sin autenticación | medium | accept | Misma brecha transitoria de ADR-0002 (pantalla /admin sin login desde Fase 1); el control de acceso real llega en Fase 5 (ROLE-01..03). | closed |
| T-04-SC | Tampering | instalación de python-multipart (pip/uv) | high | mitigate | Package Legitimacy Audit de 04-RESEARCH + checkpoint:human-verify bloqueante en Task 1 de 04-01 — APROBADO por la usuaria (SUMMARY 04-01, Authentication Gates/Task 1); paquete exigido por la documentación oficial de FastAPI. `pyproject.toml:14` fija `python-multipart>=0.0.34`. | closed |
| T-04-13 | Tampering | render de `detail` de error en el cliente (04-05) | low | mitigate | El array de validación de FastAPI se reduce a los strings `.msg` (`api/cliente.ts:104-125`) — el objeto crudo nunca llega a la UI (React escapa por defecto, sin HTML); un `detail` string (409/404/500) se muestra textual; sin `msg` utilizable rige el fallback `Error {status}`. Pruebas: Test U3 ajustado + U4 nuevo de Admin. | closed |
| T-04-14 | Information Disclosure | detalle de validación expuesto en UI (04-05) | low | accept | FastAPI ya devuelve los `.msg` de validación a cualquier cliente (sin auth en /admin, ADR-0002); mostrarlos legibles no amplía la superficie — son los mismos bytes que llegaban antes. Registrado como AR-04-E. | closed |

*Status: open · closed · open — below high threshold (non-blocking)*
*Severity: critical > high > medium > low — only open threats at or above workflow.security_block_on count toward threats_open*
*Disposition: mitigate (implementation required) · accept (documented risk) · transfer (third-party)*

**Nota de cobertura:** el ID T-04-06 de 04-02 fue renumerado a T-04-10 y los T-04-04 de 04-03/04-04 a T-04-11/T-04-12 (colisiones con 04-01, notas explícitas en cada PLAN). T-04-SC se cubre ÚNICAMENTE en 04-01 (checkpoint de Task 1); los demás planes no instalaron dependencias. T-04-13/T-04-14 continúan la numeración desde 04-05 (frontend-only, sin dependencias nuevas — sin T-04-SC en ese plan). Los IDs coinciden con el mapa de validación de `04-VALIDATION.md`.

---

## Accepted Risks Log

| Risk ID | Threat Ref | Rationale | Accepted By | Date |
|---------|------------|-----------|-------------|------|
| AR-04-A | T-04-04 | Endpoints de ejecución/cierre/seguimiento sin autenticación — brecha transitoria de ADR-0002 (ADR-0002: admin sin autenticación, piloto); identidad autodeclarada de catálogos; control real en Fase 5 (ROLE-01..03). | Usuaria (plan aprobado) | 2026-11-23 |
| AR-04-B | T-04-07 | GET/PUT /api/parametros/bandas sin autenticación — misma brecha transitoria ADR-0002; el PUT valida estructura server-side. | Usuaria (plan aprobado) | 2026-11-23 |
| AR-04-C | T-04-11 | Acciones de ejecución/cierre sin autenticación en la interfaz — separación de flujo D-06, no de seguridad; Fase 5. | Usuaria (plan aprobado) | 2026-11-23 |
| AR-04-D | T-04-12 | Sección de administración sin autenticación — ADR-0002 desde Fase 1; Fase 5 (ROLE-01..03). | Usuaria (plan aprobado) | 2026-11-23 |
| AR-04-E | T-04-14 | Detalle de validación (422) visible en la UI de /admin — son los mismos bytes que FastAPI ya exponía antes de 04-05; sin auth en /admin es la brecha transitoria de ADR-0002; control real en Fase 5 (ROLE-01..03). | Usuaria (plan aprobado) | 2026-11-25 |

*Riesgos aceptados no resurgen en auditorías futuras.*

---

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|------------|---------------|--------|------|--------|
| 2026-11-23 | 13 | 13 | 0 | GitHub Copilot (gsd-security-auditor flow, orchestrator) — verificación L1 desde artefactos contra el código implementado |
| 2026-11-25 | 15 | 15 | 0 | GitHub Copilot (orchestrator, ASVS L1 grep-depth) — re-auditoría Estado A: incorpora T-04-13/T-04-14 de 04-05; sin auditor subagente (short-circuit: threats_open 0 + registro authored-at-plan-time + asvs_level 1) |

**Método de verificación (ASVS L1, grep-depth):** cada amenaza `mitigate` se verificó por presencia del patrón declarado en los archivos citados por el plan (con línea de evidencia); cada amenaza `accept` se verificó contra este log de riesgos aceptados y ADR-0002. Los flags de seguridad de los SUMMARY (T-04-01/02/03, T-04-SC en 04-01) mapean a IDs existentes del registro — sin `unregistered_flag`. Los fixes de seguridad del code review (WR-01 lote validado en memoria antes de tocar disco; WR-02 firma WebP real; WR-03 borrador de umbrales sin NaN) están aplicados y verificados en el código.

**Re-auditoría 2026-11-25:** único cambio desde la auditoría inicial = ejecución de 04-05 (gaps G-04-1/G-04-2, frontend-only). Sus 2 amenazas (T-04-13 mitigate / T-04-14 accept) se incorporaron al registro: T-04-13 verificada por presencia del patrón en `api/cliente.ts` (`procesar`: fallback `Error {status}` línea 106, reducción a `.msg` con filtro de tipo líneas 117-122); T-04-14 documentada como AR-04-E. Sin flags de seguridad en 04-05-SUMMARY (sin `unregistered_flag`). Las 13 verificaciones previas siguen vigentes — 04-05 no tocó backend.

---

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [x] `threats_open: 0` confirmed
- [x] `status: verified` set in frontmatter

**Approval:** verified 2026-11-23 · re-auditada 2026-11-25 (04-05 incorporado)

## Security Audit 2026-11-25

| Metric | Count |
|---|---|
| Threats found | 15 |
| Closed | 15 |
| Open | 0 |
