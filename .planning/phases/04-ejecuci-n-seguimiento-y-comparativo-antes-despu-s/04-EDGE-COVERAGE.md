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
