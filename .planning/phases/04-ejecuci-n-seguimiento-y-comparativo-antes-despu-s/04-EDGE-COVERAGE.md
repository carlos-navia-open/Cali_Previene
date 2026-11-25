---
phase: "04"
plan: "00"
slug: "specless-probe-fallback"
generated: "2026-11-23"
source: "edge-probe.cjs sobre EXEC-01..03, COMP-01..03 (REQUIREMENTS.md) — sin SPEC de fase"
---

# Edge Coverage — Fase 04 (fallback spec-less)

> Reporte generado por el edge probe determinista (ADR-857 Phase 6). Las 6 fases de requisitos
> quedaron `unclassified` — el motor no pudo clasificarlas automáticamente y las marca
> `unresolved` para revisión del planner. Ninguna se descarta silenciosamente.

## Resumen

```json
{
  "applicable": 6,
  "resolved": 0,
  "unresolved": 6,
  "unclassified": 6,
  "byVerification": { "explicit": 0, "backstop": 0 }
}
```

## Items

| requirement_id | category | status | verification | probe |
|----------------|----------|--------|--------------|-------|
| EXEC-01 | unclassified | unresolved | — | unclassified — review manually |
| EXEC-02 | unclassified | unresolved | — | unclassified — review manually |
| EXEC-03 | unclassified | unresolved | — | unclassified — review manually |
| COMP-01 | unclassified | unresolved | — | unclassified — review manually |
| COMP-02 | unclassified | unresolved | — | unclassified — review manually |
| COMP-03 | unclassified | unresolved | — | unclassified — review manually |

## Instrucción para el planner

Las 6 filas quedan como **supuestos explícitos** (`unresolved` — nunca descartados):
el planner debe convertir cada requisito en un criterio de aceptación verificable
en `must_haves.truths` (explícito) o `{ statement, verification: backstop }` (respaldo),
aplicando §A de `gsd-core/references/specless-probe-fallback.md` y la sección
`<downstream_consumer>` del prompt de planificación.

## Matriz de cobertura de API (gate `api-coverage.verify-pre`)

Matriz de cobertura de integración de API externa. Esta fase **no integra ninguna API
externa viva**: toda la superficie nueva es API interna del producto (endpoints de
ejecución/cierre/seguimiento, comparativos y parámetros de bandas), cubierta por la
suite automatizada (backend: 121 passed; frontend: 88 passed al cierre de fase).

| capability | decision | reason |
|---|---|---|
| POST /api/decisiones/{id}/ejecucion (multipart, EXEC-01/02) | INTEGRATE | API interna: carga de evidencias con validación server-side (magic bytes, 10 MB, UUID). Cubierta por `tests/test_ejecucion.py` (18 pruebas). |
| POST /api/decisiones/{id}/cierre (EXEC-03) | INTEGRATE | API interna: guard D-06 "no juez y parte" y auditoría D-08 probados en `test_ejecucion.py`. |
| GET /api/seguimiento (EXEC-03) | INTEGRATE | API interna: computados es_vencida/dias_vencido (D-09), filtros (D-10) y KPI probados en `test_ejecucion.py`. |
| GET /api/comparativos y /{interseccion_id} (COMP-01/02) | INTEGRATE | API interna: ventanas 4+4, recálculo con vara vigente (D-18) y PET mínimo (D-14) probados en `test_comparativos.py` (5 pruebas). |
| GET/PUT /api/parametros/bandas (COMP-03) | INTEGRATE | API interna: validación 0 < crítico < alto (422 operable) probada en `test_parametros_bandas.py`. |
| Eventos nearness desde plataforma CGM (API viva) | OPT-OUT | Sin cambios vs Fases 01–03: la frontera `ProveedorEventos` no integra la API viva; fase propia con acceso autorizado (DATA-03, ADR 0003). |
| Clips de video (referencia video_url) | OPT-OUT | El frontend consume `video_url` validada; archivos locales servidos por la propia app. Sin API de video externa. |

## Conclusión

Toda la superficie de API de esta fase es interna al producto (INTEGRATE, cubierta por
pruebas automatizadas) o una decisión OPT-OUT documentada con frontera preparada. Ninguna
API externa viva se integra en esta fase. Cobertura completa según la regla por defecto
(toda capacidad INTEGRATE u OPT-OUT con razón).
