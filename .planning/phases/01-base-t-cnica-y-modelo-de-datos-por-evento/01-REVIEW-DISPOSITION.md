---
phase: 01
review: 01-REVIEW.md
titles: json
findings:
  - id: WR-01
    severity: warning
    disposition: fixed
    title: "FUENTE_EVENTOS inválida produce un 500 crudo (API) y un traceback (CLI) en lugar del fallo operable diseñado"
  - id: WR-02
    severity: warning
    disposition: fixed
    title: "purgar borra sin distinción RegistroIngesta, AgregadoActor y PeriodoAgregado — pérdida latente del registro de auditoría y de agregados reales"
  - id: WR-03
    severity: warning
    disposition: fixed
    title: "El modal de confirmación devuelve el foco al botón que lo abrió en CADA re-render del padre mientras está abierto — el foco sale del diálogo"
  - id: WR-04
    severity: warning
    disposition: fixed
    title: "URLs de respaldo de Wayback Machine malformadas — falta el esquema (id_/://…): el espejo de emergencia parece no poder funcionar"
  - id: WR-05
    severity: warning
    disposition: skipped
    title: "docs/datos/generador.md afirma 8 pruebas de calibración y la suite tiene 3 — la guía de defendibilidad cita verificaciones inexistentes"
  - id: IN-01
    severity: info
    disposition: fixed
    title: "check_same_thread=False se inyecta para CUALQUIER DATABASE_URL — la migración documentada a PostgreSQL no arrancaría"
  - id: IN-02
    severity: info
    disposition: fixed
    title: ".env se resuelve contra el CWD, contradiciendo la política \"nunca confiar en el CWD\" del propio código"
  - id: IN-03
    severity: info
    disposition: fixed
    title: "class Config: from_attributes = True — estilo Pydantic v1 deprecado en v2"
  - id: IN-04
    severity: info
    disposition: fixed
    title: "El CLI usa el método privado db_module._crear_engine"
  - id: IN-05
    severity: info
    disposition: fixed
    title: "<a href=\"/admin\"> fuerza recarga completa del documento en Inicio"
  - id: IN-06
    severity: info
    disposition: fixed
    title: "Sin ruta 404 en el SPA — rutas desconocidas muestran el layout vacío"
  - id: IN-07
    severity: info
    disposition: fixed
    title: "docs/operacion/clips.md obsoleto: sigue afirmando que los clips se descargan como {slug}.mp4"
  - id: IN-08
    severity: info
    disposition: fixed
    title: "fecha_hasta es inclusiva por timestamp — una fecha sin hora excluye ese día completo"
  - id: IN-09
    severity: info
    disposition: fixed
    title: "Errores de red del fetch llegan en inglés al mensaje de error de /admin"
  - id: IN-10
    severity: info
    disposition: fixed
    title: "Fixture muerta sesion_datos en test_ingesta.py"
open: 0
total: 15
---
# Phase 01: Code Review Disposition

| Finding | Severity | Disposition | Source |
|---------|----------|-------------|--------|
| WR-01 | warning | fixed | 01-REVIEW-FIX.md |
| WR-02 | warning | fixed | 01-REVIEW-FIX.md |
| WR-03 | warning | fixed | 01-REVIEW-FIX.md |
| WR-04 | warning | fixed | 01-REVIEW-FIX.md |
| WR-05 | warning | skipped | 01-REVIEW-FIX.md |
| IN-01 | info | fixed | 01-REVIEW-FIX.md |
| IN-02 | info | fixed | 01-REVIEW-FIX.md |
| IN-03 | info | fixed | 01-REVIEW-FIX.md |
| IN-04 | info | fixed | 01-REVIEW-FIX.md |
| IN-05 | info | fixed | 01-REVIEW-FIX.md |
| IN-06 | info | fixed | 01-REVIEW-FIX.md |
| IN-07 | info | fixed | 01-REVIEW-FIX.md |
| IN-08 | info | fixed | 01-REVIEW-FIX.md |
| IN-09 | info | fixed | 01-REVIEW-FIX.md |
| IN-10 | info | fixed | 01-REVIEW-FIX.md |

Dispositions: `open` (recorded, not yet triaged), `fixed`, `skipped`, `deferred`.
Set `deferred` by hand and put the reason in the Source cell; both are preserved. A `|` in the reason is kept as prose and escaped on the next run.
Re-running the gate keeps every row it can. A row the current review no longer reports is kept and its Source cell flagged, so a finding does not leave this record silently.
