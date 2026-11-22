---
phase: 01
fixed_at: 2026-11-17T00:00:00Z
review_path: .planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-REVIEW.md
iteration: 1
findings_in_scope: 15
fixed: 14
skipped: 1
status: partial
---

# Fix Report — Fase 01 (fix scope: all · iteración 1)

## Resumen

Revisión de 15 hallazgos (0 críticos, 5 warnings, 10 infos), alcance `all`. Se aplicaron 14 fixes;
1 skip (WR-05: el manual y la suite YA están alineados — `test_calibracion.py` contiene las 8
pruebas que el manual describe, verificado con `pytest --co` → 8 collected; el hallazgo no
corresponde al código vigente). El gap de autenticación de /admin NO se tocó (aceptado en
ADR 0002; no es hallazgo de esta revisión).

**Por regla explícita del usuario NO se ejecutó `git commit` ni `git add`: todos los cambios quedan
en el árbol de trabajo, sin stage, para revisión y commit manual.**

**Verificación:** corrida en el checkout principal (sin worktree — los comandos git de escritura
están prohibidos por el usuario, incluido `git worktree add`).

## Fixes aplicados

### WR-01: `FUENTE_EVENTOS` inválida → fallo operable (503 / código 2) — FIXED
- **Archivos:** `backend/app/providers/factory.py`, `backend/app/routers/admin_ingesta.py`
- **Qué se hizo:** `get_proveedor()` ahora lanza `FuenteNoDisponible` (y no un `ValueError`
  crudo) con el mensaje operable en español; el router y el CLI ya lo traducían (503 y código 2,
  respectivamente — WR-06 de la ronda anterior). Verificación funcional: con
  `FUENTE_EVENTOS=api_cgm`, `get_proveedor()` lanza `FuenteNoDisponible: Fuente de eventos no
  soportada: 'api_cgm'. Valores válidos: 'simulado' (DATA-03/D-12).`

### WR-02: la purga preserva registro de auditoría y agregados reales — FIXED (requiere verificación humana)
- **Archivos:** `backend/app/models/agregados.py`, `backend/app/services/ingesta.py`,
  `backend/app/routers/admin_ingesta.py`, `backend/tests/test_ingesta.py`, `docs/datos/generador.md`
- **Qué se hizo:** se añadió columna `fuente` a `PeriodoAgregado` (misma convención que
  `RegistroIngesta.fuente`; `AgregadoActor` se borra por su periodo, sin columna propia) y
  `_purgar_sin_commit` ahora borra de `RegistroIngesta`/`PeriodoAgregado`/`AgregadoActor` SOLO las
  filas de la fuente simulada (`fuente == "simulado"`, la misma convención que `estado()` usa para
  derivar `es_simulado`) — el registro de auditoría (D-20) y la línea base real de Fase 4
  sobreviven a una purga de simulados. Docstrings y docstring del router actualizados; el manual
  (`docs/datos/generador.md`) quedó alineado con la nueva semántica. Test nuevo
  `test_purgar_preserva_registro_y_agregados_de_fuente_real` cubre la regresión.
- **Nota de migración:** la columna nueva exige recrear la BD local (`backend/data/`) si existe
  una anterior — `create_all` no migra; en este entorno no había BD local y la suite crea BD
  temporales. Se marca `requiere verificación humana` por ser una decisión de modelo.

### WR-03: el foco del modal ya no se roba en cada re-render del padre — FIXED
- **Archivos:** `frontend/src/components/ConfirmacionAccion.tsx`
- **Qué se hizo:** el `useEffect` depende únicamente de `[abierto]`: captura
  `document.activeElement` solo en la transición cerrado→abierto y devuelve el foco solo cuando
  el diálogo cierra de verdad. Se eliminó el listener propio de Escape — el `Modal` de
  react-bootstrap ya cierra con Escape vía `onHide` (antes `enCancelar` se invocaba dos veces por
  pulsación). Frontend: 11 tests passed, build tsc strict OK.

### WR-04: URLs de respaldo de Wayback Machine con esquema completo — FIXED
- **Archivos:** `scripts/descargar_clips.py`
- **Qué se hizo:** las cinco `url_respaldo` pasaron de `…id_/://upload.wikimedia.org/…` a
  `…id_/https://upload.wikimedia.org/…` (formato canónico del espejo con modificador `id_`).
  Verificado: quedan 0 coincidencias del patrón malformado. No se probó el respaldo con descarga
  real (evitar descargas de red fuera del alcance); la firma binaria del descargador (WR-02
  anterior) igualmente descarta páginas de error del espejo.

### IN-01: `check_same_thread` solo para SQLite — FIXED
- **Archivos:** `backend/app/db.py`
- **Qué se hizo:** `connect_args={"check_same_thread": False}` se aplica solo si
  `database_url.startswith("sqlite")`; con PostgreSQL (ADR 0001) el engine arrancaría.

### IN-02: `.env` resuelto contra `BACKEND_ROOT` — FIXED
- **Archivos:** `backend/app/config.py`
- **Qué se hizo:** `env_file=BACKEND_ROOT / ".env"` — el `.env` ya no depende del CWD.

### IN-03: `ConfigDict` en lugar de `class Config` deprecado — FIXED
- **Archivos:** `backend/app/routers/catalogos.py`, `backend/app/routers/eventos.py`
- **Qué se hizo:** `model_config = ConfigDict(from_attributes=True)` en los dos DTO de
  `catalogos.py` y también en `EventoAPIDTO` de `eventos.py` (mismo patrón deprecado, citado en la
  cobertura de routers de la revisión; los warnings `PydanticDeprecatedSince20` desaparecieron de
  pytest: 4 warnings → 1).

### IN-04: `crear_engine` pública para el CLI — FIXED
- **Archivos:** `backend/app/db.py`, `backend/app/cli_ingesta.py`
- **Qué se hizo:** `_crear_engine` renombrada a `crear_engine` (pública); el CLI la importa
  directamente y ya no cruza el encapsulamiento con `db_module._crear_engine`.

### IN-05: `Link` de react-router en Inicio — FIXED
- **Archivos:** `frontend/src/pages/Inicio.tsx`
- **Qué se hizo:** `<a href="/admin">` → `<Link to="/admin">` (navegación por el cliente).

### IN-06: ruta 404 en el SPA — FIXED
- **Archivos:** `frontend/src/App.tsx`
- **Qué se hizo:** `<Route path="*" element={<NoEncontrado />} />` con aviso en español y enlace
  de vuelta al inicio.

### IN-07: `clips.md` alineado con la extensión real — FIXED
- **Archivos:** `docs/operacion/clips.md`
- **Qué se hizo:** el mapeo se documenta como `{slug}{extensión}` (.ogv/.webm reales; .mp4 solo
  plan B) y la tabla de acreditación lista los nombres reales (`carrera56-calle9.ogv`,
  `calle5-carrera80.webm`, `calle9-carrera50.ogv`, `calle25-avenida2n.webm`,
  `calle6-carrera29.webm`).

### IN-08: `fecha_hasta` inclusiva hasta el fin del día — FIXED (requiere verificación humana)
- **Archivos:** `backend/app/routers/eventos.py`
- **Qué se hizo:** un límite sin hora (Pydantic lo interpreta como medianoche) filtra
  `fecha_hora < medianoche siguiente` — "hasta el 31 de octubre" incluye el día completo; con
  hora explícita distinta de medianoche se respeta `<=` tal cual. Semántica documentada en el
  endpoint. Sin conflicto con tests (el test de rango usa `23:59:59` explícito). Marca de
  verificación humana por cambiar semántica de API.

### IN-09: errores de red del fetch en español — FIXED
- **Archivos:** `frontend/src/api/cliente.ts`
- **Qué se hizo:** helper `pedir()` envuelve los cuatro llamados: si `fetch` rechaza
  (backend caído), lanza `ErrorApi("No se pudo conectar con el servidor.", 0)` en lugar del
  `TypeError: Failed to fetch` en inglés.

### IN-10: fixture muerta `sesion_datos` eliminada — FIXED
- **Archivos:** `backend/tests/test_ingesta.py`
- **Qué se hizo:** se eliminó la fixture que sembraba un evento real que ningún test consumía
  (la siembra manual del test de purga es la que vale). La fixture homónima de `test_api.py` es
  otra (viva, con consumidores) y no se tocó.

## Skipped

### WR-05: manual de calibración vs suite — SKIPPED (ya alineado; el código difiere de la revisión)
- **Archivos:** `docs/datos/generador.md`, `backend/tests/test_calibracion.py`
- **Razón:** la revisión afirma que la suite tiene solo los Tests 1–3, pero el archivo vigente
  contiene las **8** pruebas que el manual describe (Tests 1–7 + sanity A1, con las tolerancias
  n-aware documentadas). Verificado con `uv run --directory backend pytest tests/test_calibracion.py
  --co` → **8 tests collected**, y la corrida completa pasa 8/8. El manual y la suite ya están
  alineados; no hay nada que corregir. (La revisión parece haberse generado contra un estado
  anterior del árbol — los Tests 4–7/A1 ya existían antes de esta ronda según el fix report previo.)

## Verificación global

- **Backend:** `uv run --directory backend pytest -q` → **26 passed, 1 warning** (25 previos +
  1 test nuevo de WR-02; el warning restante es la deprecación de Starlette/httpx, preexistente;
  los 3 de Pydantic desaparecieron con IN-03).
- **Frontend:** `npm --prefix frontend test -- --run` → **11 passed (3 archivos)**.
- **Build:** `npm --prefix frontend run build` → OK (tsc strict, sin errores).
- **Verificación puntual WR-01:** con `FUENTE_EVENTOS=api_cgm`, `get_proveedor()` lanza
  `FuenteNoDisponible` con el mensaje operable en español.
- **Verificación puntual WR-04:** 0 URLs con el patrón malformado `id_/:`.
- Corridas en el **checkout principal** (sin worktree: regla del usuario prohíbe comandos git de
  escritura, incluido `git worktree add`). Tier 1 (relectura) en todas las secciones editadas;
  Tier 2 (pytest/tsc/build) como se lista arriba.

**Archivos modificados (sin stage):** `backend/app/providers/factory.py`,
`backend/app/models/agregados.py`, `backend/app/services/ingesta.py`,
`backend/app/routers/admin_ingesta.py`, `backend/app/routers/catalogos.py`,
`backend/app/routers/eventos.py`, `backend/app/db.py`, `backend/app/config.py`,
`backend/app/cli_ingesta.py`, `backend/tests/test_ingesta.py`, `scripts/descargar_clips.py`,
`frontend/src/components/ConfirmacionAccion.tsx`, `frontend/src/pages/Inicio.tsx`,
`frontend/src/App.tsx`, `frontend/src/api/cliente.ts`, `docs/datos/generador.md`,
`docs/operacion/clips.md`.

---

_Fixed: 2026-11-17 · Fixer: the agent (gsd-code-fixer) · Iteración: 1 · Cambios SIN stage para revisión manual._
