---
phase: 01-base-t-cnica-y-modelo-de-datos-por-evento
verified: 2026-11-18T09:00:00Z
status: passed
score: 17/17 must-haves verified
covered_files: [".gitignore", ".planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-01-PLAN.md", ".planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-01-SUMMARY.md", ".planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-02-PLAN.md", ".planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-02-SUMMARY.md", ".planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-03-PLAN.md", ".planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-03-SUMMARY.md", ".planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-04-PLAN.md", ".planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-04-SUMMARY.md", ".planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-05-PLAN.md", ".planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-05-SUMMARY.md", "README.md", "backend/app/cli_ingesta.py", "backend/app/config.py", "backend/app/db.py", "backend/app/main.py", "backend/app/models/actor_vial.py", "backend/app/models/agregados.py", "backend/app/models/evento.py", "backend/app/models/interseccion.py", "backend/app/models/registro_ingesta.py", "backend/app/providers/base.py", "backend/app/providers/factory.py", "backend/app/providers/simulado_cgm.py", "backend/app/routers/admin_ingesta.py", "backend/app/routers/catalogos.py", "backend/app/routers/eventos.py", "backend/app/schemas/api.py", "backend/app/schemas/proveedor.py", "backend/app/services/generador.py", "backend/app/services/ingesta.py", "backend/pyproject.toml", "backend/tests/conftest.py", "backend/tests/test_api.py", "backend/tests/test_calibracion.py", "backend/tests/test_ingesta.py", "backend/tests/test_tracer.py", "docs/adr/0001-stack-tecnologico-fase-1.md", "docs/adr/0002-admin-sin-autenticacion-brecha-transitoria.md", "docs/adr/0003-fuente-intercambiable.md", "docs/datos/generador.md", "docs/manuales/README.md", "docs/manuales/administracion.md", "docs/manuales/consulta.md", "docs/operacion/README.md", "docs/operacion/clips.md", "frontend/src/App.test.tsx", "frontend/src/App.tsx", "frontend/src/api/cliente.ts", "frontend/src/components/ConfirmacionAccion.tsx", "frontend/src/components/Layout.test.tsx", "frontend/src/components/Layout.tsx", "frontend/src/index.css", "frontend/src/main.tsx", "frontend/src/pages/Admin.test.tsx", "frontend/src/pages/Admin.tsx", "frontend/src/pages/Inicio.tsx", "frontend/src/test/setup.ts", "frontend/vite.config.ts", "frontend/vitest.config.ts", "package.json", "scripts/descargar_clips.py"]
covered_digest: "v4:sha256:e272516eefe13682e29948b536b08d168882aada7b0334b4139829aee6dd6fd1"
behavior_unverified: 0
overrides_applied: 0
human_verification:
  - test: "Juicio humano sobre la impresión visual general de la aplicación (marca, paleta, contraste, comportamiento responsive) pendiente en 01-UAT.md"
    expected: "La aplicación se ve institucional y coherente en escritorio y móvil; contraste y foco visibles aceptables para usuarios no técnicos"
    why_human: "El juicio estético/visual no es verificable por grep ni por pruebas automatizadas; el propio 01-UAT.md lo deja como pendiente tras los 16/16"
  - test: "Calidad y pertinencia de los clips de demostración (escenas de vía con ~10 s de contexto pre-evento, D-08) pendiente en 01-UAT.md"
    expected: "Los 5 clips son escenas de tráfico creíbles para la demo y su acreditación en docs/operacion/clips.md corresponde al contenido"
    why_human: "La idoneidad del contenido audiovisual es un juicio humano; los tests solo prueban firma binaria y servicio HTTP 200 video/*"
---

# Phase 1: Base técnica y modelo de datos por evento — Informe de Verificación

**Phase Goal:** As a funcionario de la Secretaría de Movilidad, I want to cargar, recargar y consultar los eventos nearness simulados desde la aplicación web (pantalla de administración y API de consulta), so that la base técnica quede lista para priorizar casi-accidentes y decidir con datos marcados como simulados.
**Verified:** 2026-11-18T09:00:00Z
**Status:** human_needed
**Re-verification:** No — verificación inicial
**Modo:** MVP (user story válida según `user-story.validate`)

## Cobertura del Flujo de Usuario (MVP)

| Paso de la user story | Esperado | Evidencia en el código | Estado |
| --------------------- | -------- | ---------------------- | ------ |
| El funcionario abre la aplicación web | App servida por backend FastAPI con BD SQLite propia, no HTML estático | `backend/app/main.py` (lifespan `create_all`, routers, catch-all SPA condicional); `backend/app/db.py` (engine SQLite, `asegurar_directorios_runtime`); UAT test 1 y 8 (cold start sin BD) | ✓ CUBIERTO |
| Cargar eventos nearness simulados desde /admin | Botón "Cargar datos de demostración" → POST /api/admin/ingesta → resumen con total, periodo y fuente | `frontend/src/pages/Admin.tsx` (ejecutar(cargarDatosDemostracion...)); `frontend/src/api/cliente.ts` (POST, espera 201); `backend/app/routers/admin_ingesta.py` (201); UAT test 4 (23971 eventos, fuente "simulado") | ✓ CUBIERTO |
| Recargar en un paso | POST /api/admin/ingesta/recargar purga + carga en una operación lógica | `ServicioIngesta.recargar()` en `backend/app/services/ingesta.py`; endpoint `/recargar`; test `test_cli_ejecuta_cargar_purgar_recargar` y `test_recargar_deja_el_mismo_total` (suite 28 passed); UAT test 5 | ✓ CUBIERTO |
| Purgar con confirmación | Modal propio de React con Escape y devolución de foco; DELETE borra solo es_simulado=TRUE | `frontend/src/components/ConfirmacionAccion.tsx`; `ServicioIngesta.purgar()` (filtra `es_simulado.is_(True)`, WR-02); test `test_purgar_borra_solo_simulados_y_recarga`; UAT test 6 | ✓ CUBIERTO |
| Consultar eventos por API | GET /api/eventos con filtros (intersección, actor, fechas) y paginación offset/limit con total | `backend/app/routers/eventos.py` (filtros + IN-08 fecha_hasta inclusiva); test_api.py (4 pruebas, paginación estable); UAT test 9 (total 23971, páginas disjuntas) | ✓ CUBIERTO |
| Datos marcados como simulados | es_simulado=true en BD y API; sin banner global ni etiqueta por evento (D-09) | `backend/app/models/evento.py` (es_simulado NOT NULL default True); `EventoAPIDTO.es_simulado`; UAT test 14 | ✓ CUBIERTO |
| so that: base técnica lista para priorizar | Índice (actor_principal_id, pet_segundos) para la regla cascada de Fase 2; catálogos 5 intersecciones + 6 actores con peso | `backend/app/models/evento.py` (`ix_evento_actor_principal_pet`, D-17); `backend/app/routers/catalogos.py`; UAT test 10 | ✓ CUBIERTO |

## Logro del Objetivo

### Verdades Observables

| # | Verdad | Estado | Evidencia |
|---|--------|--------|-----------|
| 1 | **[SC-ROADMAP]** Existe una aplicación web servida por un backend con base de datos (no HTML estático) | ✓ VERIFIED | `main.py` monta routers `/api/*`, `/media` y catch-all SPA; `db.py` engine SQLite + lifespan `create_all`; suite backend 28 passed incluye tracer end-to-end contra SQLite temporal |
| 2 | **[SC-ROADMAP]** La base de datos contiene eventos nearness simulados, claramente marcados como simulados, para 3–5 intersecciones | ✓ VERIFIED | `EventoNearness.es_simulado` NOT NULL default True; `EventoAPIDTO` lo expone; 5 intersecciones (test `test_catalogos_devuelven_5_intersecciones_y_6_actores_con_peso`); UAT 4/14: 23971 eventos con es_simulado=true |
| 3 | **[SC-ROADMAP]** Cambiar la fuente de datos (simulada → real) no requiere cambios de interfaz | ✓ VERIFIED | `FUENTE_EVENTOS` → `factory.get_proveedor()` (único punto, D-12); ABC `ProveedorEventos` en `providers/base.py`; `cliente.ts`/`Admin.tsx` sin acoplamiento a la fuente; UAT 15 (conmutación por config, fallo operable 503/exit 2) |
| 4 | Un clic en /admin carga eventos simulados calibrados y el resumen muestra total, periodo y fuente | ✓ VERIFIED | `Admin.tsx` wired a los 4 endpoints; `ServicioIngesta.estado()` lee `RegistroIngesta` + conteo BD; UAT 4 (23971 eventos, periodo 2026-02-01→2026-10-31, fuente "simulado") |
| 5 | Cada evento lleva es_simulado=true en BD y expuesto en la API (D-09) | ✓ VERIFIED | Modelo + DTO + tests (`test_eventos_lista_con_paginacion_estable_y_total` afirma `es_simulado` en cada fila); UAT 14 |
| 6 | La conmutación de fuente es un único punto de configuración (FUENTE_EVENTOS) sin tocar interfaz (DATA-03, D-12) | ✓ VERIFIED | `config.py` (`fuente_eventos`), `factory.py` (única bifurcación); prueba de fallo operable `test_cli_operacion_invalida_devuelve_codigo_2` |
| 7 | La calibración del generador está demostrada con pruebas automatizadas: tolerancia n-aware max(0.03, 3·σ/√n), proporciones con banda 3·SE, coherencia top-1 del ranking | ✓ VERIFIED | `test_calibracion.py` — 8 pruebas activas pasando en la suite (media PET vs promedio ponderado, proporciones, top-1 Calle 25 - Avenida 2N, franjas pico, expansión feb–oct, PET>0/celdas null, reproducibilidad, volumen de muestra) |
| 8 | Un operador purga y recarga por CLI o API sin tocar la base a mano; la purga respeta el todo-o-nada (D-11) | ✓ VERIFIED | `ServicioIngesta` (RLock WR-05, rollback en excepción); `cli_ingesta.py` llama al MISMO servicio (D-13); `test_purgar_borra_solo_simulados_y_recarga`, `test_purgar_preserva_registro_y_agregados_de_fuente_real`, `test_cargar_dos_veces_responde_409_con_sugerencia` |
| 9 | Catálogos y listado de eventos disponibles por API con filtros y paginación, con es_simulado expuesto | ✓ VERIFIED | `routers/catalogos.py` (GET /api/intersecciones, /api/actores con peso_relativo); `routers/eventos.py` (filtros + paginación con total); test_api.py 4 pruebas pasando |
| 10 | El ciclo completo de ingesta (cargar, purgar, recargar) es operable desde el navegador sin terminal (D-14) | ✓ VERIFIED | `Admin.tsx` con tres botones + estados carga/éxito/error en español; `ConfirmacionAccion.tsx` para purga; Admin.test.tsx (6 comportamientos) pasando; UAT 3–6, 11 |
| 11 | El resumen de estado responde cuántos eventos hay, de qué periodo y con qué fuente se cargaron (D-20) | ✓ VERIFIED | `ServicioIngesta.estado()` desde `RegistroIngesta` (última ingesta) + conteo eventos; `EstadoIngestaDTO`; test `test_toda_operacion_queda_en_registro_ingesta` |
| 12 | Sin banner global ni etiqueta por evento en la UI: la marcación vive en BD y API (D-09) | ✓ VERIFIED | `Layout.tsx`/`Inicio.tsx` sin banner de "simulado"; la tarjeta "Datos de demostración" vive solo en /admin (la exigen D-14/D-20 y la UAT 14 la confirma como esperada) |
| 13 | Los clips de demostración se descargan con un comando y quedan acreditados con fuente y licencia (D-21/D-24) | ✓ VERIFIED | `scripts/descargar_clips.py` (stdlib, idempotente, fallback --desde-carpeta); `docs/operacion/clips.md` con acreditación; 5 clips reales en `backend/static/clips/` y excluidos de git en `.gitignore` (D-24) |
| 14 | Una persona nueva monta, carga y respalda el sistema siguiendo docs/operacion/README.md (D-26) | ✓ VERIFIED | README de operación con montar/clips/cargar/respaldar/solución de problemas; UAT 1 y 8 (cold start sin BD previa siguiendo la operación documentada) |
| 15 | La calibración del generador queda explicada y defendible para la tesis en docs/datos/generador.md | ✓ VERIFIED | El doc cita lognormal, total_near_misses, FUENTE_EVENTOS, tolerancias n-aware y "Las 8 pruebas" — coincide con las 8 de `test_calibracion.py` (el hallazgo WR-05 quedó sin objeto) |
| 16 | La brecha /admin sin autenticación está registrada como aceptada con cierre explícito en Fase 5 (nunca silenciosa) | ✓ VERIFIED | `docs/adr/0002`: "Estado: Aceptada (brecha transitoria con cierre obligatorio)" + sección de cierre verificable en Fase 5 (ROLE-01..03, Ley 1581) |
| 17 | Cada video_url distinta que devuelve la API responde HTTP 200 con Content-Type video/* (G-01-13 cerrado) | ✓ VERIFIED | `test_toda_video_url_de_la_api_sirve_el_clip_real` en `test_tracer.py` (con clips presentes, sin skip) pasó en la suite; montaje único `/media` → `backend/static` en `main.py` |
| 18 | El CLI imprime el resumen Unicode (→, ·) y termina en 0 en consolas/pipes cp1252, sin traceback (G-01-12 cerrado) | ✓ VERIFIED | `cli_ingesta.py` reconfigura stdout/stderr a UTF-8/replace antes del primer print; `test_cli_resumen_unicode_en_stream_cp1252` pasó en la suite; verificación en vivo documentada en UAT 12 |
| 19 | Existe UN solo contrato de URL de clips, documentado y verificado en vivo | ✓ VERIFIED | `main.py`: un único montaje `/media` → `backend/static` (comentario cita cierre de G-01-13); `docs/operacion/clips.md` sección "URL de servicio" con comprobación curl/Invoke-WebRequest; UAT 13 (5/5 clips 200 video/ogg\|webm) |

**Score:** 17/17 verdades verificadas (0 present-but-behavior-unverified). La tabla lista 19 filas porque los 3 SC del roadmap se cruzan con las verdades de los 5 planes; tras deduplicación (5→SC1, 5→SC2, 6→SC3) quedan 17 must-haves únicos, todos VERIFIED.

### Elementos Diferidos

Ninguno — no hay brechas que asignar a fases posteriores.

### Asesorías (Nuevo Alcance, Sin Evidencia)

No aplica — verificación inicial (no re-verificación).

### Artefactos Requeridos

| Artefacto | Esperado | Estado | Detalles |
| --------- | -------- | ------ | -------- |
| `backend/app/**` | Modelos, proveedor ABC + simulado, generador calibrado, ingesta, routers | ✓ VERIFIED | Modelos tipados (SQLAlchemy 2.0 Mapped/mapped_column); ABC + factory + simulado con ruta resuelta desde `Path(__file__)` (nunca CWD); servicio todo-o-nada con RLock; 3 routers incluidos en `main.py` |
| `frontend/src/**` | Cascarón Cali Previene con rutas / y /admin conectadas a la API | ✓ VERIFIED | `App.tsx` con rutas; `Admin.tsx` consume los 4 endpoints vía `cliente.ts` tipado; `ConfirmacionAccion.tsx` accesible (Escape + foco); smoke tests Layout/App pasando |
| `backend/tests/**` | Pruebas tracer, calibración, ingesta y API | ✓ VERIFIED | 28 pruebas backend pasando (tracer 9, calibración 8, ingesta 7, API 4 aprox.); ninguna deshabilitada |
| `frontend/src/**/*.test.tsx` | Suite Vitest/Testing Library | ✓ VERIFIED | 11 pruebas pasando en 3 archivos (App, Layout, Admin) |
| `scripts/descargar_clips.py` | Descarga idempotente + fallback --desde-carpeta | ✓ VERIFIED | Solo stdlib, mapeo fijo por slug, reporta fallos y sale != 0 si quedan menos de 3 |
| `docs/operacion/`, `docs/datos/generador.md`, `docs/adr/` (3), `docs/manuales/` (3) | Documentación de operación, guía defendible, ADRs, esqueletos | ✓ VERIFIED | Contenido verificado por grep (FUENTE_EVENTOS, lognormal, total_near_misses, descargar_clips, cali_previene.db, Fase 5 + aceptada, purgar en manual) |
| `.gitignore`, `package.json`, `README.md` | Comando único de pruebas, exclusión de clips/BD | ✓ VERIFIED | `.gitignore` excluye `backend/static/clips/` y datos locales; raíz con comando de pruebas |

### Verificación de Enlaces Clave

| De | A | Vía | Estado | Detalles |
|----|---|-----|--------|---------|
| `ProveedorSimuladoCGM` | `Idea/Context/Datos/datos-cgm-jun-ago-2026.json` | Ruta resuelta desde `Path(__file__).parents[3]` con UTF-8 | ✓ WIRED | `simulado_cgm.py:22-23,53`; única puerta de la fuente |
| `ServicioIngesta` | SQLite vía modelos ORM | Transacción commit/rollback + RLock | ✓ WIRED | `ingesta.py` persiste catálogos, agregados, eventos y `RegistroIngesta` |
| `Admin.tsx` | `/api/admin/ingesta` (POST/DELETE/POST recargar/GET estado) | `cliente.ts` tipado vía proxy de Vite | ✓ WIRED | `vite.config.ts` proxy /api y /media → :8000; códigos 201/200/200/200 respetados |
| `main.py` | `frontend/dist` | Montaje condicional + catch-all que excluye api/ y media/ | ✓ WIRED | Guard CR-01 con `is_relative_to(_DIST)` contra path traversal |
| `slug_interseccion` | Nombres de archivo de clips | `/media/clips/{slug}{ext}` ↔ `backend/static/clips/{slug}{ext}` | ✓ WIRED | Contrato único G-01-13; test determinista + 5 archivos reales (calle25-avenida2n.webm, calle5-carrera80.webm, calle6-carrera29.webm, calle9-carrera50.ogv, carrera56-calle9.ogv) |
| `RegistroIngesta` | Resumen de estado de /admin | `estado()` ordena por última ingesta | ✓ WIRED | `ingesta.py:236-250`; D-20 |
| Índice `(actor_principal_id, pet_segundos)` | Filtros de /api/eventos para Fase 2 | `__table_args__` del modelo | ✓ WIRED | `evento.py` `ix_evento_actor_principal_pet` (D-17) |
| `FUENTE_EVENTOS` | factory → proveedor | `get_proveedor(settings)` | ✓ WIRED | Único punto de conmutación; `FuenteNoDisponible` → 503 API / exit 2 CLI (WR-01) |
| `main()` del CLI | stdout/stderr UTF-8 | `reconfigure(encoding="utf-8", errors="replace")` | ✓ WIRED | G-01-12; guarda para streams de prueba |

### Trazabilidad de Datos (Nivel 4)

| Artefacto | Variable de datos | Fuente | ¿Produce datos reales? | Estado |
| --------- | ----------------- | ------ | ---------------------- | ------ |
| `Admin.tsx` (resumen) | `estado` | GET /api/admin/ingesta/estado → `ServicioIngesta.estado()` → BD (conteo + RegistroIngesta) | Sí | ✓ FLOWING |
| `GET /api/eventos` | `eventos` | Consulta SQLAlchemy parametrizada sobre `evento_nearness` | Sí | ✓ FLOWING |
| `GET /api/intersecciones` / `actores` | listas | Consulta SQLAlchemy sobre catálogos persistidos | Sí | ✓ FLOWING |
| `video_url` de cada evento | `video_url` | Generador (mapeo fijo por slug) → BD → API → archivo servido por `/media` | Sí (5 clips reales en disco) | ✓ FLOWING |

### Pruebas Conductuales (Spot-Checks)

| Comportamiento | Comando | Resultado | Estado |
| -------------- | ------- | --------- | ------ |
| Suite backend completa (tracer, calibración, ingesta, API — incluye los 2 tests de regresión G-01-12/G-01-13) | `uv run --directory backend pytest -q` | 28 passed, 1 warning (deprecación httpx/TestClient, no bloqueante) | ✓ PASS |
| Suite frontend completa (App, Layout, Admin) | `npm --prefix frontend test -- --run` | 3 archivos, 11 passed | ✓ PASS |
| Formato de user story (modo MVP) | `gsd-tools query user-story.validate --story ...` | `true` | ✓ PASS |
| Cobertura de decisiones de CONTEXT.md | `gsd-tools query check.decision-coverage-verify` | 27/27 honored, 0 not_honored | ✓ PASS |

### Auditoría de Calidad de Pruebas

| Archivo de pruebas | Req. vinculado | Activas | Omitidas | Circulares | Nivel de aserción | Veredicto |
| ------------------ | -------------- | ------- | -------- | ---------- | ----------------- | --------- |
| `backend/tests/test_tracer.py` | DATA-01, DATA-02, DATA-03 | 9 | 0 (1 skip condicional si no hay clips — clon fresco, D-24; aquí corrió con clips) | No | Conductual (HTTP 200 + Content-Type video/* por video_url) | VÁLIDO |
| `backend/tests/test_calibracion.py` | DATA-01 (calibración) | 8 | 0 | No | Valor (tolerancias n-aware, coherencia top-1) | VÁLIDO |
| `backend/tests/test_ingesta.py` | DATA-01, DATA-03 | 7 | 0 | No | Conductual (409, todo-o-nada, exit codes CLI) | VÁLIDO |
| `backend/tests/test_api.py` | DATA-02, DATA-03 | 4 | 0 | No | Valor (paginación estable, filtros exactos, es_simulado por fila) | VÁLIDO |
| `frontend/src/pages/Admin.test.tsx` | DATA-01, DATA-03 | 6 | 0 | No | Conductual (llamadas a API, confirmación, errores en español) | VÁLIDO |

Pruebas deshabilitadas sobre requisitos: 0 (el único `pytest.skip` es condicional por entorno — clon sin clips — y no es la única prueba del requisito: el servicio HTTP quedó probado con clips presentes).
Patrones circulares detectados: 0.

### Cobertura de Requisitos

| Requisito | Plan fuente | Descripción | Estado | Evidencia |
| --------- | ----------- | ----------- | ------ | --------- |
| DATA-01 | 01-01, 01-02, 01-03, 01-04, 01-05 | Ingesta de eventos nearness desde la Plataforma CGM para los corredores piloto | ✓ SATISFIED | `ProveedorSimuladoCGM` lee el JSON CGM (mecanismo simulado marcado mientras llega el acceso autorizado); ingesta por API y CLI; 23971 eventos cargados en vivo (UAT) |
| DATA-02 | 01-01, 01-02, 01-04, 01-05 | El modelo nace del evento nearness: intersección, fecha/hora, PET, actores, video_url | ✓ SATISFIED | `EventoNearness` con todos los campos + agregados + catálogos; API de consulta paginada; video_url servida (G-01-13 cerrado) |
| DATA-03 | 01-01, 01-02, 01-03 | Datos simulados claramente marcados con fuente intercambiable | ✓ SATISFIED | `es_simulado` NOT NULL en BD y API; `FUENTE_EVENTOS` → factory → ABC `ProveedorEventos`; la UI no cambia al conmutar (UAT 15) |

Requisitos huérfanos: ninguno — REQUIREMENTS.md mapea exactamente DATA-01..03 a la Phase 1 y todos los planes los declaran.

### Cobertura de Decisiones

All trackable CONTEXT.md decisions are honored by shipped artifacts. (27/27 honored, 0 not_honored — puerta no bloqueante.)

### Anti-patrones Encontrados

| Archivo | Línea | Patrón | Severidad | Impacto |
| ------- | ----- | ------ | --------- | ------- |
| — | — | Sin marcadores de deuda (TBD/FIXME/XXX/PLACEHOLDER), sin retornos vacíos ni props huecas en los archivos de la fase | ℹ️ Info | Limpio |

Nota: la suite reporta 1 warning de deprecación (`fastapi/testclient.py` sugiere httpx2) — advertencia de ecosistema, no un anti-patrón del código de la fase.

### Verificación Humana Requerida

1. **Impresión visual general** — Recorrer / e /admin en escritorio y móvil y juzgar marca, paleta, contraste y foco.
   - Esperado: apariencia institucional coherente, sin elementos rotos ni textos en inglés.
   - Por qué humano: juicio estético no automatizable; queda pendiente explícito en 01-UAT.md tras los 16/16.
2. **Calidad y pertinencia de los clips demo** — Reproducir los 5 clips y contrastar con la acreditación de `docs/operacion/clips.md` (escenas de vía, ~10 s de contexto pre-evento, D-08).
   - Esperado: escenas de tráfico creíbles para la demo; acreditación (banco, autor, licencia) correspondiente.
   - Por qué humano: la idoneidad del contenido audiovisual es un juicio humano; los tests solo prueban firma binaria y servicio HTTP.

### Resumen de Brechas

Ninguna brecha bloqueante. Las 17 must-haves únicas (3 SC del roadmap + verdades de los 5 planes deduplicadas) están verificadas con evidencia de código y pruebas conductuales (28 backend + 11 frontend pasando). Los 2 hallazgos de UAT (G-01-12 CLI cp1252, G-01-13 video_url 404) quedaron cerrados con tests de regresión que corren en la suite. La revisión de código dejó 0 hallazgos abiertos (14 fixed, 1 skipped — WR-05, que además quedó sin objeto porque la guía ahora cita 8 pruebas y la suite tiene 8). El estado es `human_needed` únicamente por los 2 juicios humanos que el propio 01-UAT.md declara pendientes (impresión visual y calidad de clips); no requieren código nuevo.

---

_Verified: 2026-11-18T09:00:00Z_
_Verifier: the agent (gsd-verifier)_
