---
phase: 04
review: 04-REVIEW.md
titles: json
findings:
  - id: WR-01
    severity: warning
    disposition: fixed
    title: "Orphan evidence files on failed/partial upload"
  - id: WR-02
    severity: warning
    disposition: fixed
    title: "WebP magic check accepts any RIFF container"
  - id: WR-03
    severity: warning
    disposition: fixed
    title: "Admin threshold inputs allow NaN via empty field"
  - id: WR-04
    severity: warning
    disposition: fixed
    title: "Seguimiento drops rows with missing responsable (silent INNER JOIN)"
  - id: WR-05
    severity: warning
    disposition: fixed
    title: "Pestañas de Seguimiento: contadores por estado cuentan solo la página"
  - id: WR-06
    severity: warning
    disposition: fixed
    title: "Comparativo: banda del PET mínimo derivada en el cliente con umbrales hardcodeados"
  - id: IN-01
    severity: info
    disposition: skipped
    title: "`_es_vencida` usa `hoy` del servidor (naive local)"
  - id: IN-02
    severity: info
    disposition: skipped
    title: "Seguimiento pagina en memoria tras cargar todas las filas"
  - id: IN-03
    severity: info
    disposition: skipped
    title: "`Comparativo.intervenciones()` carga todas las ejecuciones"
  - id: IN-04
    severity: info
    disposition: skipped
    title: "RegistroEjecucion resuelve el evento vía `listarSeguimiento({limit:1000})`"
  - id: IN-05
    severity: info
    disposition: skipped
    title: "Dropzone revoca object URLs en onLoad"
  - id: IN-06
    severity: info
    disposition: skipped
    title: "Demo seed: `texto_final` como marca de idempotencia"
  - id: IN-07
    severity: info
    disposition: skipped
    title: "`sembrar_escenario_demo` commitea fuera de la transacción de carga"
  - id: IN-08
    severity: info
    disposition: fixed
    title: "`ComparativoDTO.ventana_*` viajan como `date` ISO"
  - id: IN-09
    severity: info
    disposition: skipped
    title: "`nombre_original` truncado a 255 sin normalización Unicode"
open: 0
total: 15
recorded: 2026-11-24T04:20:00.000Z
---

# Phase 04: Code Review Disposition

| Finding | Severity | Disposition | Source |
|---------|----------|-------------|--------|
| WR-01 | warning | fixed | 04-REVIEW-FIX.md |
| WR-02 | warning | fixed | 04-REVIEW-FIX.md |
| WR-03 | warning | fixed | 04-REVIEW-FIX.md |
| WR-04 | warning | fixed | 04-REVIEW-FIX.md |
| WR-05 | warning | fixed | 04-REVIEW-FIX.md |
| WR-06 | warning | fixed | 04-REVIEW-FIX.md |
| IN-01 | info | skipped | 04-REVIEW-FIX.md |
| IN-02 | info | skipped | 04-REVIEW-FIX.md |
| IN-03 | info | skipped | 04-REVIEW-FIX.md |
| IN-04 | info | skipped | 04-REVIEW-FIX.md |
| IN-05 | info | skipped | 04-REVIEW-FIX.md |
| IN-06 | info | skipped | 04-REVIEW-FIX.md |
| IN-07 | info | skipped | 04-REVIEW-FIX.md |
| IN-08 | info | fixed | 04-REVIEW-FIX.md |
| IN-09 | info | skipped | 04-REVIEW-FIX.md |

Dispositions: `open` (recorded, not yet triaged), `fixed`, `skipped`, `deferred`.
Set `deferred` by hand and put the reason in the Source cell; both are preserved. A `|` in the reason is kept as prose and escaped on the next run.
Re-running the gate keeps every row it can. A row the current review no longer reports is kept and its Source cell flagged, so a finding does not leave this record silently. ONE exception: when a finding id is REUSED by a different finding, the earlier decision cannot keep a row — the id is taken — and it is dropped. A RECORDED decision (anything but `open`) is named on the console when that happens; a row still at `open` is replaced silently, because `open` records no decision to lose.
