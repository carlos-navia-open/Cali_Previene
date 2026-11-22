---
phase: 01-base-t-cnica-y-modelo-de-datos-por-evento
reviewed: 2026-11-17T00:00:00Z
depth: standard
files_reviewed: 65
files_reviewed_list:
  - .github/copilot-instructions.md
  - .gitignore
  - Movial.code-workspace
  - backend/app/__init__.py
  - backend/app/cli_ingesta.py
  - backend/app/config.py
  - backend/app/db.py
  - backend/app/main.py
  - backend/app/models/__init__.py
  - backend/app/models/actor_vial.py
  - backend/app/models/agregados.py
  - backend/app/models/evento.py
  - backend/app/models/interseccion.py
  - backend/app/models/registro_ingesta.py
  - backend/app/providers/__init__.py
  - backend/app/providers/base.py
  - backend/app/providers/factory.py
  - backend/app/providers/simulado_cgm.py
  - backend/app/routers/__init__.py
  - backend/app/routers/admin_ingesta.py
  - backend/app/routers/catalogos.py
  - backend/app/routers/eventos.py
  - backend/app/schemas/__init__.py
  - backend/app/schemas/api.py
  - backend/app/schemas/proveedor.py
  - backend/app/services/__init__.py
  - backend/app/services/generador.py
  - backend/app/services/ingesta.py
  - backend/pyproject.toml
  - backend/tests/__init__.py
  - backend/tests/conftest.py
  - backend/tests/test_api.py
  - backend/tests/test_calibracion.py
  - backend/tests/test_ingesta.py
  - backend/tests/test_tracer.py
  - docs/adr/0001-stack-tecnologico-fase-1.md
  - docs/adr/0002-admin-sin-autenticacion-brecha-transitoria.md
  - docs/adr/0003-fuente-intercambiable.md
  - docs/datos/generador.md
  - docs/manuales/README.md
  - docs/manuales/administracion.md
  - docs/manuales/consulta.md
  - docs/operacion/README.md
  - docs/operacion/clips.md
  - frontend/index.html
  - frontend/package.json
  - frontend/src/App.test.tsx
  - frontend/src/App.tsx
  - frontend/src/api/cliente.ts
  - frontend/src/components/ConfirmacionAccion.tsx
  - frontend/src/components/Layout.test.tsx
  - frontend/src/components/Layout.tsx
  - frontend/src/index.css
  - frontend/src/main.tsx
  - frontend/src/pages/Admin.test.tsx
  - frontend/src/pages/Admin.tsx
  - frontend/src/pages/Inicio.tsx
  - frontend/src/test/setup.ts
  - frontend/src/vite-env.d.ts
  - frontend/tsconfig.json
  - frontend/vite.config.ts
  - frontend/vitest.config.ts
  - package.json
  - README.md
  - scripts/descargar_clips.py
findings:
  critical: 0
  warning: 5
  info: 10
  total: 15
  necessity: 0
status: issues_found
---

# Fase 1: Informe de revisión de código

**Revisado:** 2026-11-17 · **Profundidad:** standard · **Archivos revisados:** 65 · **Estado:** issues_found

## Resumen ejecutivo

Revisión adversarial de los 65 archivos de la Fase 1 (backend FastAPI + SQLAlchemy/SQLite, frontend React/Vite/TypeScript, scripts y documentación) a profundidad `standard`. Este informe REEMPLAZA por completo la revisión anterior: cada hallazgo fue re-verificado contra el código vigente y los ya corregidos (CR-01 path traversal del SPA, WR-01 extensión real de los clips, WR-02 firma binaria del descargador, WR-03 ventana flexible del generador, WR-04 atomicidad de `recargar`, WR-05 candado de carrera, WR-06 mensajes 503 operables) están efectivamente presentes y NO se repiten aquí.

**Lo que se verificó y está sólido:** la validación del catch-all del SPA (`main.py` resuelve el candidato y comprueba `is_relative_to` contra `frontend/dist` — bloquea `%2e%2e`, traversal y rutas absolutas tipo `C:/…`, incluida la sustitución de base de `pathlib` en Windows); parametrización completa de consultas (sin SQL por f-strings); frontera `ProveedorEventos` con DTOs Pydantic validados; ingesta todo-o-nada con orden correcto de borrado (eventos → registro → agregado_actor → periodo_agregado) y purga que preserva eventos `es_simulado=FALSE`; generador determinista con semilla única, restos mayores y renormalización de celdas TTC null; contrato de slugs `generador.py` ↔ `descargar_clips.py` ↔ `/media/clips/` con extensión real resuelta en disco.

**Sin hallazgos críticos.** Se reportan **5 warnings** (WR-01 a WR-05) y **10 infos** (IN-01 a IN-10): un error de configuración que produce 500 crudo en vez del 503 operable diseñado (WR-01), un riesgo latente de pérdida del registro de auditoría y de agregados cuando llegue la fuente real (WR-02), un defecto de foco de teclado en el modal de confirmación (WR-03), URLs de respaldo de Wayback Machine aparentemente malformadas (WR-04) y una guía de calibración que afirma verificaciones que no existen en la suite (WR-05).

**Alcance:** la ausencia de autenticación en `/admin` y `/api/admin/*` NO se reporta — está aceptada en `docs/adr/0002-admin-sin-autenticacion-brecha-transitoria.md` con cierre verificable en la Fase 5 (ROLE-01..03). La referencia `necessity-review.md` sí pudo leerse: no hay hallazgos de categoría `necessity` (la frontera de un solo proveedor es un requisito vigente DATA-03/ADR-0003, no una generalidad sin instanciar). El rendimiento queda fuera de alcance (v1).

## Hallazgos

### Warning

#### WR-01: `FUENTE_EVENTOS` inválida produce un 500 crudo (API) y un traceback (CLI) en lugar del fallo operable diseñado

- **Archivo:** `backend/app/providers/factory.py:18-21` · `backend/app/routers/admin_ingesta.py:13-18` · `backend/app/cli_ingesta.py:55-59`
- **Problema:** `get_proveedor()` lanza `ValueError` cuando `FUENTE_EVENTOS` no es `simulado`, pero ni el router (`_servicio` solo traduce `FuenteNoDisponible` a 503) ni el CLI (solo captura `FuenteNoDisponible` con código 2) traducen ese `ValueError`. Un `.env` con `FUENTE_EVENTOS=api_cgm` — p. ej. adelantándose a la fuente futura — hace que TODOS los endpoints de `/api/admin/ingesta*`, incluido el GET de estado que pinta la pantalla `/admin`, respondan 500 con "Internal Server Error", y que el CLI muera con traceback y código de salida 1, violando su contrato documentado de códigos 0/2 (`cli_ingesta.py:11`).
- **Impacto:** el fallo de configuración — justo el escenario para el que existe el conmutador (DATA-03/D-12) — se presenta como fallo del sistema sin explicación ni acción posible para el usuario no técnico. Es el mismo defecto que el WR-06 de la revisión anterior corrigió para la fuente ilegible, pero quedó sin cubrir para la fuente mal configurada.
- **Corrección sugerida:** que la factory lance `FuenteNoDisponible` (o que `_servicio` y el CLI capturen también `ValueError`) con el mismo mensaje operable en español: "Fuente de eventos no soportada: {valor}. Valores válidos: 'simulado'." → 503 / código 2.

#### WR-02: `purgar` borra sin distinción `RegistroIngesta`, `AgregadoActor` y `PeriodoAgregado` — pérdida latente del registro de auditoría y de agregados reales

- **Archivo:** `backend/app/services/ingesta.py:158-173`
- **Problema:** `_purgar_sin_commit` borra los eventos solo con `es_simulado=TRUE` (correcto y probado), pero a continuación borra TODAS las filas de `RegistroIngesta`, `AgregadoActor` y `PeriodoAgregado` — tablas que NO tienen columna `es_simulado`. El contrato de D-11 ("borra SOLO filas es_simulado=TRUE") y el docstring del método solo se cumplen para la tabla de eventos.
- **Impacto:** cuando llegue la fuente real (ADR 0003), una purga de datos simulados destruirá el registro de auditoría de las ingestas reales (D-20: qué fuente, cuándo, cuántos eventos) y los agregados reales de la línea base del comparativo de Fase 4, mientras sus eventos sobreviven — un estado inconsistente (eventos reales sin su registro ni su línea base). Hoy es latente (solo existe la fuente simulada), pero es una decisión de modelo que conviene tomar ANTES de que existan datos reales.
- **Corrección sugerida:** añadir marcación (o columna `fuente`) a esas tres tablas y filtrar el borrado por ella; o documentar explícitamente en ADR/modelo que registros y agregados se resetean con toda purga. No dejarlo ambiguo: hoy el docstring promete "solo es_simulado=TRUE" y el código hace más que eso.

#### WR-03: El modal de confirmación devuelve el foco al botón que lo abrió en CADA re-render del padre mientras está abierto — el foco sale del diálogo

- **Archivo:** `frontend/src/components/ConfirmacionAccion.tsx:31-46` · `frontend/src/pages/Admin.tsx:215-221`
- **Problema:** el `useEffect` depende de `[abierto, enCancelar]`. `enCancelar` es una función nueva en cada render de `Admin` (arrow inline `() => setConfirmarPurga(false)`), así que cualquier re-render del padre con el modal abierto re-ejecuta el efecto: el cleanup llama `botonQueAbrio.current?.focus()` — robándole el foco al modal para devolvérselo al botón "Purgar" detrás del diálogo — y después el efecto vuelve a capturar `document.activeElement` (ya el botón). Basta con que la carga inicial de estado (`obtenerEstadoIngesta` del `useEffect` de montaje) resuelva mientras la usuaria ya abrió la confirmación.
- **Impacto:** rompe el manejo estándar de foco en modales (el foco debe quedar dentro del diálogo mientras está abierto) y el requisito de accesibilidad básica del proyecto: la navegación por teclado queda detrás del diálogo. El Escape sigue funcionando (el listener se re-registra), así que el defecto es silencioso.
- **Corrección sugerida:** capturar `botonQueAbrio` solo en la transición cerrado→abierto y devolver el foco solo al cerrar de verdad: depender únicamente de `[abierto]` (guardando `enCancelar` en un ref) o estabilizar el callback con `useCallback` en `Admin`. De paso, eliminar el listener propio de Escape: el `Modal` de react-bootstrap ya cierra con Escape vía `onHide` (hoy `enCancelar` se invoca dos veces por pulsación).

#### WR-04: URLs de respaldo de Wayback Machine malformadas — falta el esquema (`id_/://…`): el espejo de emergencia parece no poder funcionar

- **Archivo:** `scripts/descargar_clips.py:55,64,73,82,91`
- **Problema:** las cinco `url_respaldo` tienen la forma `https://web.archive.org/web/<marca>id_/://upload.wikimedia.org/…` — al URL original le falta el esquema (`https`). El formato canónico del espejo con modificador `id_` es `…/web/<marca>id_/https://upload.wikimedia.org/…`; con `://` el recurso pedido no es una URL absoluta válida.
- **Impacto:** cuando `upload.wikimedia.org` responda 429 (el escenario exacto para el que existe el respaldo, documentado en `docs/operacion/clips.md`), el script "probará el espejo de Wayback Machine" y fallará igual: el operador pierde la ruta B creyendo que existe y la demo puede quedar con menos de 3 clips. Verifíquese con una petición real; de confirmarse, es un fix de una línea por URL.
- **Corrección sugerida:** completar el esquema en las cinco URLs (`"https://web.archive.org/web/20241211160621id_/https://upload.wikimedia.org/…"`) y probar el respaldo de al menos un clip (borrar un clip y re-ejecutar el script).

#### WR-05: `docs/datos/generador.md` afirma 8 pruebas de calibración y la suite tiene 3 — la guía de defendibilidad cita verificaciones inexistentes

- **Archivo:** `docs/datos/generador.md:128-139` (tabla "Las 8 pruebas") · `backend/tests/test_calibracion.py` (solo 3 funciones de test)
- **Problema:** el manual — cuya razón de ser es "hacer defendible la calibración ante la tesis (D-26)" — declara y describe los Tests 4 (franjas pico), 5 (expansión feb–oct), 6 (estructural), 7 (reproducibilidad) y A1 (sanity ~600/mes) con sus tolerancias; además dice "lo verifica el Test 4 de calibración" (línea 94) y "Test 5 abre su piso a 0,05" (línea 147). Ninguno existe: `test_calibracion.py` contiene únicamente los Tests 1–3, y la reproducibilidad (misma semilla → mismos eventos), las franjas pico y la expansión no se verifican en ningún otro archivo de la suite.
- **Impacto:** el documento sustenta la calibración ante la tesis y la Secretaría; afirmar verificaciones que no están en la suite desacredita la evidencia justo cuando alguien ejecuta `uv run --directory backend pytest tests/test_calibracion.py -q` y cuenta 3, no 8.
- **Corrección sugerida:** o implementar los tests faltantes (reproducibilidad y sanity A1 son triviales; franjas pico y expansión tienen la lógica ya descrita en el propio manual), o corregir el manual a los 3 tests reales con sus tolerancias. No dejar la tabla como está.

### Info

#### IN-01: `check_same_thread=False` se inyecta para CUALQUIER `DATABASE_URL` — la migración documentada a PostgreSQL no arrancaría

- **Archivo:** `backend/app/db.py:36`
- **Problema:** `connect_args={"check_same_thread": False}` es específico del driver sqlite3; con `DATABASE_URL=postgresql://…` (ruta de migración explícita en ADR 0001) `create_engine` falla con "Invalid argument 'check_same_thread'".
- **Corrección sugerida:** condicionar: `connect_args={"check_same_thread": False} if database_url.startswith("sqlite") else {}`.

#### IN-02: `.env` se resuelve contra el CWD, contradiciendo la política "nunca confiar en el CWD" del propio código

- **Archivo:** `backend/app/config.py:19`
- **Problema:** `env_file=".env"` es relativo al directorio de trabajo; el resto del módulo y `db.py` se esfuerzan en resolver rutas contra `BACKEND_ROOT` precisamente porque el CWD cambia. Funciona hoy solo porque todos los comandos documentados usan `uv run --directory backend`.
- **Corrección sugerida:** `env_file=BACKEND_ROOT / ".env"`.

#### IN-03: `class Config: from_attributes = True` — estilo Pydantic v1 deprecado en v2

- **Archivo:** `backend/app/routers/catalogos.py:20-22,29-31`
- **Problema:** el shim `class Config` emite `PydanticDeprecatedSince20` con `pydantic>=2.14.3`; `schemas/api.py` ya usa el estilo correcto.
- **Corrección sugerida:** `model_config = ConfigDict(from_attributes=True)` en los dos DTO de `catalogos.py`.

#### IN-04: El CLI usa el método privado `db_module._crear_engine`

- **Archivo:** `backend/app/cli_ingesta.py:46`
- **Problema:** cruza el encapsulamiento de `db.py`; un renombrado interno rompería el CLI sin que las pruebas de la app lo detecten.
- **Corrección sugerida:** exponer `crear_engine(database_url)` público en `app/db.py` y usarlo desde ambos lados.

#### IN-05: `<a href="/admin">` fuerza recarga completa del documento en Inicio

- **Archivo:** `frontend/src/pages/Inicio.tsx:30`
- **Problema:** enlace HTML crudo en una app react-router (el `Layout` sí usa `NavLink`): descarga y reinicializa todo el SPA en lugar de navegar por el cliente.
- **Corrección sugerida:** `<Link to="/admin">Administración</Link>`.

#### IN-06: Sin ruta 404 en el SPA — rutas desconocidas muestran el layout vacío

- **Archivo:** `frontend/src/App.tsx:8-14`
- **Problema:** solo existen `/` y `/admin`; cualquier otra URL (el backend le sirve `index.html` con 200 por el catch-all) renderiza `Layout` sin contenido y sin mensaje.
- **Corrección sugerida:** `<Route path="*" element={…} />` con un aviso en español y enlace de vuelta al inicio.

#### IN-07: `docs/operacion/clips.md` obsoleto: sigue afirmando que los clips se descargan como `{slug}.mp4`

- **Archivo:** `docs/operacion/clips.md:20,45-49`
- **Problema:** tras la corrección WR-01 de la revisión anterior, el script guarda la extensión real (`.ogv`/`.webm`) y `video_url` la usa (`generador.py:_video_url`); el manual dice "nombres fijos que coinciden con el mapeo de `video_url` de los eventos (`{slug}.mp4`, D-22/D-23)" y la tabla de acreditación lista `carrera56-calle9.mp4`, etc.
- **Corrección sugerida:** actualizar a `{slug}{extensión}` y a los nombres reales (.ogv/.webm) en la tabla de acreditación.

#### IN-08: `fecha_hasta` es inclusiva por timestamp — una fecha sin hora excluye ese día completo

- **Archivo:** `backend/app/routers/eventos.py:48-56`
- **Problema:** `fecha_hasta=2026-10-31` se interpreta como `2026-10-31T00:00:00`; los eventos de ese día posteriores a medianoche quedan fuera. Es una trampa para el consumidor de la API de Fase 2 (el tablero filtrará "hasta el 31 de octubre").
- **Corrección sugerida:** normalizar una fecha pura a fin del día (`T23:59:59`) o documentar la semántica temporal exacta en el endpoint.

#### IN-09: Errores de red del `fetch` llegan en inglés al mensaje de error de /admin

- **Archivo:** `frontend/src/api/cliente.ts:34-44` · `frontend/src/pages/Admin.tsx:59-61`
- **Problema:** si el backend está caído, `fetch` lanza `TypeError: Failed to fetch` y `ejecutar` muestra `error.message` tal cual — el único mensaje de la interfaz que no está en español (regla de literales centralizados del proyecto).
- **Corrección sugerida:** en `cliente.ts`, envolver los llamadas: `catch { throw new ErrorApi("No se pudo conectar con el servidor.", 0) }`.

#### IN-10: Fixture muerta `sesion_datos` en test_ingesta.py

- **Archivo:** `backend/tests/test_ingesta.py:27-45`
- **Problema:** la fixture siembra un evento "real" que ningún test consume (los tests siembran manualmente con `sesion_prueba`); código muerto que confunde sobre qué datos hay en cada prueba.
- **Corrección sugerida:** eliminarla, o usarla en `test_purgar_borra_solo_simulados_y_recarga` en lugar de la siembra manual duplicada.

## Cobertura

| Área | Archivos | Resultado |
|---|---|---|
| Backend núcleo | `main.py`, `config.py`, `db.py`, `cli_ingesta.py` | WR-01 (vía factory/router/CLI), IN-01, IN-02, IN-04 |
| Modelos ORM | `models/*.py` | Limpios: índices D-17, marcación NOT NULL, TTC nullable (Pitfall 4), unique constraints |
| Frontera de datos | `providers/*`, `schemas/*` | WR-01 (factory); `num()` y DTOs correctos; sin secretos ni inyección |
| Servicios | `services/generador.py`, `services/ingesta.py` | WR-02; lognormal/restos mayores/franjas/expansión verificados OK; orden de borrado correcto |
| Routers | `routers/admin_ingesta.py`, `catalogos.py`, `eventos.py` | WR-01; IN-03, IN-08; códigos 201/200/409/503 según contrato con `cliente.ts` |
| Pruebas backend | `tests/*` | IN-10; cubren tracer, calibración (3 tests), ciclo de ingesta API+CLI, paginación |
| Frontend | `App.tsx`, `pages/*`, `components/*`, `api/cliente.ts`, `main.tsx`, `index.css` | WR-03; IN-05, IN-06, IN-09; sin XSS (sin `dangerouslySetInnerHTML`), foco visible, `lang="es"`, sin "Vialyzer" |
| Config front | `package.json`, `tsconfig.json`, `vite.config.ts`, `vitest.config.ts`, `index.html` | Limpios; proxy /api+/media alineado con el backend; strict TS |
| Scripts | `scripts/descargar_clips.py` | WR-04; firmas binarias, idempotencia y migración de clips heredados verificadas OK |
| Documentación | `docs/**`, `README.md` | WR-05; IN-07; ADR 0002 (brecha /admin) respetada — no re-reportada |
| Raíz | `.gitignore`, `Movial.code-workspace`, `package.json` | Limpios: clips/BD/.env excluidos; `Idea/` versionada según D-24 |

Áreas verificadas sin hallazgos: inyección SQL (todo SQLAlchemy parametrizado), secretos en código (ninguno), path traversal en `/media` y `/assets` (StaticFiles) y en el catch-all (resuelto y validado contra `_DIST`), gestión de sesión por request (sin fugas), determinismo del generador, marcación `es_simulado` tras purga/recarga (probada), paginación y total de `/api/eventos` (estable, probada).

## Próximos pasos

- WR-01 y WR-02 antes de tocar la configuración de fuente o de acercarse a la fuente real: el primero es un fix pequeño en factory/router/CLI; el segundo es una decisión de modelo que se encarece con datos reales dentro.
- WR-03 (foco del modal) y WR-04 (esquema en las URLs de respaldo) son fixes pequeños y de alto valor de usabilidad/operación.
- WR-05: decidir si se implementan los 5 tests faltantes o se corrige el manual — no dejar la discrepancia documentada.
- Los IN-01..IN-10 pueden agruparse en un pase de limpieza (ninguno bloquea el UAT).
- Ejecutar el ciclo de fixes y re-correr `uv run --directory backend pytest -q` + `npm run test`.
- Recordatorio de alcance (ADR 0002): `/admin` y `/api/admin/*` sin autenticación es brecha ACEPTADA con cierre verificable en Fase 5 (ROLE-01..03) — nunca desplegar con exposición de red.

---

_Revisado: 2026-11-17 · Reviewer: the agent (gsd-code-reviewer) · Depth: standard_
