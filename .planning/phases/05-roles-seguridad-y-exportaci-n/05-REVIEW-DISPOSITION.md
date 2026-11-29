---
phase: 05-roles-seguridad-y-exportaci-n
generated: 2026-11-29
reconciled: 2026-11-29 (re-revisión incremental post-fix)
source_review: 05-REVIEW.md
source_fix: 05-REVIEW-FIX.md
total: 16
open: 0
fixed: 14
skipped: 2
---

# Disposición de hallazgos — Fase 05

Ledger por hallazgo (id, severidad, disposición, fuente). Editable a mano:
una fila puede cambiarse a `deferred` con su razón en la columna Fuente —
la re-ejecución del gate preserva la decisión manual.

| Finding ID | Severidad | Disposición | Fuente |
|---|---|---|---|
| WR-01 | warning | fixed | re-revisión 2026-11-29 — `procesar` maneja 204 (cliente.ts) + Test C2 ampliado con mock sin `json` |
| WR-02 | warning | fixed | fix inline 2026-11-29 — 409 auto-cambio de rol + test_admin_no_puede_quitarse_el_rol_409 |
| WR-03 | warning | fixed | fix inline 2026-11-29 — aviso de truncamiento en Exportar.tsx + Test 8 |
| WR-04 | warning | fixed | fix inline 2026-11-29 — throttle 60 s en usuario_actual (auth.py) |
| IN-01 | info | fixed | re-revisión 2026-11-29 — `seguirConectado` distingue ErrorApi.estado===0 (red) de sesión expirada |
| IN-02 | info | fixed | re-revisión 2026-11-29 — `ejecutar` refresca `cargarBitacora()` tras descarga exitosa (Exportar.tsx) |
| IN-03 | info | fixed | fix inline 2026-11-29 — poda de sesiones vencidas en el lifespan |
| IN-04 | info | fixed | fix inline 2026-11-29 — imports al tope en exportacion_xlsx.py, sin __import__ ni io_bytes |
| IN-05 | info | fixed | fix inline 2026-11-29 — usuario: Usuario, dict base único en descargar_ficha, f-string corregida |
| IN-06 | info | fixed | fix inline 2026-11-29 — require_rol redundante eliminado en admin_catalogos.py (6 endpoints) |
| IN-07 | info | fixed | fix inline 2026-11-29 — documentado en docstring de crear_usuario (búsqueda exacta + mapeo de rol) |
| IN-08 | info | fixed | fix inline 2026-11-29 — descargarDocumento pasa por pedir() (401 central + ErrorApi) |
| IN-09 | info | skipped | por diseño — conteos.cerrados estructural en contrato compartido; la vista no lo pinta |
| IN-10 | info | fixed | fix inline 2026-11-29 — prop minutosRestantes derivada de MINUTOS_CIERRE - MINUTOS_AVISO |
| IN-11 | info | skipped | diferido — flag de cambio forzado de contraseña en fase futura; manual ya exige el cambio |
| IN-12 | info | fixed | fix inline 2026-11-29 — fecha local (toLocaleDateString en-CA) en Exportar.tsx |

---

**Nota de reconciliación (re-revisión 2026-11-29):** la re-revisión reemplazó el
05-REVIEW.md (anterior preservado en git, commit `ea9c486`) y reutilizó los IDs
WR-01, IN-01 e IN-02 para hallazgos NUEVOS; las filas de esos IDs reflejan ahora
el round actual (todos fixed, ver 05-REVIEW-FIX.md). Decisiones del round
anterior ya no reportadas por la revisión vigente, preservadas aquí:

- **IN-02 original** (rate limiting): `skipped` — diferido, hardening de
  despliegue; argon2id + acceso local mitigan en piloto.
- **IN-09** (`conteos.cerrados`) e **IN-11** (cambio forzado de contraseña):
  permanecen como filas `skipped` en la tabla con su razón.

Verificación del round actual: backend 213 passed · frontend 132 passed (Test C2
ampliado ejercita el 204 sin cuerpo) · `tsc --noEmit` limpio. Nada en staging ni
commits — regla del proyecto.
