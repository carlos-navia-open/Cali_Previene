---
phase: 03-flujo-del-usuario-video-recomendaciones-y-decisi-n
verified: 2026-11-23T05:22:44Z
status: passed
score: 23/23 must-haves verified
covered_files: [".planning/phases/03-flujo-del-usuario-video-recomendaciones-y-decisi-n/03-01-PLAN.md", ".planning/phases/03-flujo-del-usuario-video-recomendaciones-y-decisi-n/03-01-SUMMARY.md", ".planning/phases/03-flujo-del-usuario-video-recomendaciones-y-decisi-n/03-02-PLAN.md", ".planning/phases/03-flujo-del-usuario-video-recomendaciones-y-decisi-n/03-02-SUMMARY.md", ".planning/phases/03-flujo-del-usuario-video-recomendaciones-y-decisi-n/03-03-PLAN.md", ".planning/phases/03-flujo-del-usuario-video-recomendaciones-y-decisi-n/03-03-SUMMARY.md", ".planning/phases/03-flujo-del-usuario-video-recomendaciones-y-decisi-n/03-04-PLAN.md", ".planning/phases/03-flujo-del-usuario-video-recomendaciones-y-decisi-n/03-04-SUMMARY.md", ".planning/phases/03-flujo-del-usuario-video-recomendaciones-y-decisi-n/03-05-PLAN.md", ".planning/phases/03-flujo-del-usuario-video-recomendaciones-y-decisi-n/03-05-SUMMARY.md", "backend/app/main.py", "backend/app/models/decision.py", "backend/app/models/evento.py", "backend/app/models/persona.py", "backend/app/models/recomendacion.py", "backend/app/routers/admin_ingesta.py", "backend/app/routers/catalogos.py", "backend/app/routers/decisiones.py", "backend/app/routers/detalle_evento.py", "backend/app/routers/prioridades.py", "backend/app/schemas/api.py", "backend/app/schemas/decisiones.py", "backend/app/schemas/proveedor.py", "backend/app/services/decisiones.py", "backend/app/services/generador.py", "backend/app/services/ingesta.py", "backend/app/services/priorizacion.py", "backend/app/services/seed_catalogos.py", "backend/tests/test_decisiones.py", "backend/tests/test_ingesta.py", "backend/tests/test_priorizacion.py", "backend/tests/test_recomendaciones.py", "docs/datos/generador.md", "docs/manuales/administracion.md", "docs/manuales/consulta.md", "frontend/src/App.tsx", "frontend/src/api/cliente.ts", "frontend/src/components/ChipDecision.tsx", "frontend/src/components/FiltrosTablero.tsx", "frontend/src/components/FormularioDecision.tsx", "frontend/src/components/Layout.tsx", "frontend/src/components/PanelExplicacion.tsx", "frontend/src/components/ReproductorEvidencia.tsx", "frontend/src/components/SelectorCausa.tsx", "frontend/src/components/TablaPrioridades.tsx", "frontend/src/components/TarjetaRecomendacion.tsx", "frontend/src/index.css", "frontend/src/pages/Decisiones.test.tsx", "frontend/src/pages/Decisiones.tsx", "frontend/src/pages/Evento.test.tsx", "frontend/src/pages/Evento.tsx", "frontend/src/pages/Tablero.test.tsx", "frontend/src/pages/Tablero.tsx", "frontend/src/test/setup.ts"]
covered_digest: "v4:sha256:220d13a24f1dddb7ae1206d35eae669ccda429ef88dd59ce276ccf268b95fd57"
behavior_unverified: 0
overrides_applied: 0
re_verification:
  previous_status: gaps_found
  previous_score: 22/23
  gaps_closed:
    - "03-05: la suite completa del frontend corre limpia — sin errores no manejados (guardia aplicada a detalle.recomendaciones en Evento.tsx; suite 63/63 con exit 0 y cero unhandled errors)"
  gaps_remaining: []
  regressions: []
gaps: []
---

# Fase 03: Flujo del usuario — video, recomendaciones y decisión — Informe de Verificación

**Goal de la fase:** Pantallas 2–5 completas: detalle del evento, evidencia con video embebido (clips demo marcados), recomendación sugerida del catálogo (ajustable/texto libre) y registro persistente de decisión con responsable y fecha.
**Verificado:** 2026-11-23
**Estado:** passed
**Re-verificación:** Sí — tras cierre del gap (ver Gaps Summary)

## Nota de modo (MVP)

El ROADMAP marca la fase con `mode: mvp`, pero el goal NO está en formato de historia de usuario: `user-story.validate` devuelve `valid=false` (no cumple `^As a .+, I want to .+, so that .+\.$`). El plan 03-01 ya documentaba esta discrepancia ("Nota (MVP_MODE)"). En consecuencia NO se aplica el estrechamiento MVP (no hay historia que validar) y la verificación se ejecuta con la metodología goal-backward estándar sobre los 3 Success Criteria del ROADMAP (contrato) más los must_haves de los 5 PLANs. Se recomienda a la desarrolladora ejecutar `/gsd-mvp-phase 03` si desea el goal en formato de historia para fases futuras.

## Logro del Goal

### Success Criteria del ROADMAP (contrato)

| # | Criterio | Estado | Evidencia |
|---|----------|--------|-----------|
| SC-1 | El agente abre el detalle de un evento y reproduce el video embebido con marcación "CLIP DE DEMOSTRACIÓN" | ✓ VERIFICADO | Ruta `/evento/:id` en `frontend/src/App.tsx:29`; `ReproductorEvidencia.tsx` renderiza `<video controls>` con `src={videoUrl}` y el rótulo literal "CLIP DE DEMOSTRACIÓN — no corresponde al evento real" (líneas 43–45); `Evento.tsx` lo monta en el paso 1. Pruebas 2/3 de `Evento.test.tsx` cubren rótulo y aviso sin clip. La reproducción REAL del clip .ogv en navegador queda para UAT (ya estaba registrada en el plan como verificación humana end-of-phase). |
| SC-2 | El sistema sugiere recomendaciones del catálogo según el patrón y permite ajustarlas o escribirlas libres | ✓ VERIFICADO | Regla demostrativa en `generador.py` (importa `CAUSE_*`/`CAUSAS_SEMILLA` de `seed_catalogos.py` y clasifica la franja con `franja_de_hora` — fronteras de FRANJAS compartidas, `priorizacion.py:103-111`); recomendaciones filtradas EN el backend por causa sugerida o `?causa_id` (`priorizacion.py:524-580`, `detalle_evento.py`); tarjetas REC-02 completas con "Elegir esta recomendación" sin prellenar (D-10) y texto libre en `FormularioDecision.tsx`. Pruebas 7/8/9 de `Evento.test.tsx`. |
| SC-3 | Una decisión registrada persiste (sobrevive reinicios) con responsable, fecha y estado | ✓ VERIFICADO | Modelo `Decision` append-only con UniqueConstraint(evento_id, version) (`models/decision.py`); POST → servicio bajo `cerradura_ingesta` → SQLite (`services/decisiones.py`); persistencia al reabrir sesión probada (Test 7 de test_decisiones.py); memoria consultable GET /api/decisiones con JOIN y datos resueltos (`routers/decisiones.py`); suite backend 89/89 verde re-ejecutada. |

### Must-haves por plan (veredicto)

**03-01 — Modelo de decisión + catálogo semilla + API (10 truths)**

| # | Truth (resumen) | Estado | Evidencia |
|---|-----------------|--------|-----------|
| 1 | POST crea decisión v1 con 201 y etiquetas es-CO servidas por el backend | ✓ VERIFICADO | `routers/decisiones.py` POST con `status_code=201`; `estado_etiqueta` resuelta por `etiqueta_estado()` desde `ETIQUETAS_ESTADO` (backend); el front consume `estado_etiqueta` (`Decisiones.tsx`, `Evento.tsx`) sin derivarla. |
| 2 | Segundo POST crea v2 sin alterar v1 — append-only, vigente = mayor versión (D-07) | ✓ VERIFICADO | `_proxima_version` = max+1; `decision_vigente` ordena por version desc; sin rutas PUT/DELETE en el router (verificado por lectura completa del archivo); UniqueConstraint(evento_id, version) en `models/decision.py:39`. |
| 3 | Anulación = POST con {estado:"anulada"} que HEREDA contenido/responsables; 409 operable sin vigente o ya anulada (C-1) | ✓ VERIFICADO | `services/decisiones.py:82-101` hereda recomendacion_id/texto_final/apoyo_externo/fecha_objetivo/responsable_id/registrado_por_id de la vigente; `AnulacionInvalida` con mensajes operables ("No hay decisión vigente que anular…", "La decisión vigente ya está anulada.") → 409 en el router. El front envía cuerpo mínimo `{estado:"anulada"}` (`Evento.tsx:164`, probado en Test 13 de Evento.test.tsx). |
| 4 | Regla exclusiva recomendacion_id O texto_final; responsables obligatorios y existentes (422) | ✓ VERIFICADO | `model_validator` condicionado en `DecisionNuevaDTO` (excluye "anulada" — C-1); `_validar_personas` exige presencia y existencia → `PersonaNoEncontrada` → 422 con mensajes operables. |
| 5 | GET /api/decisiones con datos resueltos por JOIN (id, evento_id, interseccion_nombre, evento_fecha_hora, recomendacion_titulo, nombres) + filtros + paginación (C-2) | ✓ VERIFICADO | `routers/decisiones.py` con JOIN decision→evento→intersección + 2 alias de Persona + LEFT JOIN a recomendación; `DecisionFilaDTO` espejo exacto de la interfaz `DecisionFila` de `cliente.ts`; filtros estado/interseccion_id/responsable_id + total/offset/limit. |
| 6 | Seed idempotente en lifespan (6–8 causas × 2–3 recomendaciones) con constantes con nombre | ✓ VERIFICADO | `seed_catalogos.py`: 8 causas `CAUSE_*` + `CAUSAS_SEMILLA` + `RECOMENDACIONES_SEMILLA` con los 6 campos REC-02 + `requiere_apoyo_externo`; `main.py` lifespan llama `sembrar_catalogos` con sesión propia tras create_all; get-or-create idempotente; sin `on_event` deprecado. |
| 7 | Cada decisión registra quién ejecuta y quién registró desde catálogos de personas + apoyo externo (D-06/D-09) | ✓ VERIFICADO | `models/persona.py` (rol decision/ejecucion), FKs responsable_id/registrado_por_id, columna apoyo_externo; datalists en `FormularioDecision.tsx` alimentados por GET /api/personas. |
| 8 | Bordes de historial: primera versión = 1; siguiente = max+1; constraint única → 409 SOLO por ORIGEN de la constraint; otras integridades se relanzan | ✓ VERIFICADO | `_es_conflicto_version` verifica "unique constraint failed" + "decision.evento_id" en el origen; `DecisionDuplicada` → 409 operable; `raise` de re-lanza en otro caso (`services/decisiones.py:45-49, 130-140`). |
| 9 | registrar_decision toma la MISMA cerradura de proceso que la ingesta (C-3) | ✓ VERIFICADO | `cerradura_ingesta = _cerradura_ingesta` (alias público, `services/ingesta.py:27`); `registrar_decision` envuelve todo el ciclo en `with cerradura_ingesta:` (`services/decisiones.py:73`). |
| 10 | Fechas: fecha_registro DateTime naive local; fecha_objetivo Date sin zona (A8) | ✓ VERIFICADO | `models/decision.py`: `fecha_registro: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)`; `fecha_objetivo: Mapped[date | None]` — sin conversiones de zona en el servicio. |

**03-02 — Pipeline de causa + detalle + catálogos (7 truths)**

| # | Truth (resumen) | Estado | Evidencia |
|---|-----------------|--------|-----------|
| 1 | GET /api/eventos/{id} devuelve detalle completo con nombres resueltos en backend, franja vía franja_de_hora, explicación repetible, causa sugerida, recomendaciones y historial; 404 en español | ✓ VERIFICADO | `ServicioPriorizacion.detalle_evento` (`priorizacion.py:524-580`): JOIN a Intersección/ActorVial, `franja=franja_de_hora(...)`, explicación con banda_de/pet_con_coma/periodo_etiqueta/LIMITACIONES_PILOTO/_recurrencia_critica, historial ordenado por versión; `EventoNoEncontrado` → 404 "Evento no encontrado". |
| 2 | ?causa_id=X sirve recomendaciones de X (backend) manteniendo causa_sugerida | ✓ VERIFICADO | `detalle_evento(evento_id, causa_id)`: causa pedida distinta de la sugerida, recomendaciones filtradas por `causa_para_recomendaciones.id`; causa_sugerida se resuelve SIEMPRE del evento. |
| 3 | GET /api/causas lista el catálogo completo | ✓ VERIFICADO | `routers/catalogos.py` GET /causas ordenado por nombre. |
| 4 | Eventos simulados traen causa_probable_id por regla demostrativa documentada con las fronteras de FRANJAS | ✓ VERIFICADO | `generador.py` llama `franja_de_hora` e importa `CAUSE_*`/`CAUSAS_SEMILLA`; `docs/datos/generador.md` sección 7 cita FRANJAS (mañana 6–12, tarde 12–18, noche 18–6) y la regla Motocicleta→Prioridad de vía / noche→Iluminación / resto→Velocidad. |
| 5 | La regla importa los nombres desde constantes del seed — cero strings duplicados | ✓ VERIFICADO | Import de `seed_catalogos` en generador (verificado por lectura); prueba de coherencia regla↔seed (`test_regla_del_generador_solo_asigna_causas_del_seed` citada en generador.md y presente en la suite verde). |
| 6 | GET /api/personas con filtro opcional por rol (D-09) | ✓ VERIFICADO | `routers/catalogos.py` GET /personas con `rol: Literal["decision","ejecucion"] | None`, orden alfabético. |
| 7 | El contrato cronológico de GET /api/eventos NO cambia | ✓ VERIFICADO | Suite backend completa 89/89 verde re-ejecutada (incluye la guardia de test_api.py); `routers/eventos.py` sin cambios de contrato. |

**03-03 — Chip embebido + filtro de pendientes + purga segura (7 truths)**

| # | Truth (resumen) | Estado | Evidencia |
|---|-----------------|--------|-----------|
| 1 | /api/prioridades embebe estado_decision/decision_version/decision_resumen con UNA consulta + filtro solo_sin_decision combinable | ✓ VERIFICADO | `priorizacion.py`: subconsulta `ultima_version` correlacionada + 2 outerjoin (vigente + recomendación) en el SELECT de `prioridades()`; `select_from(evento_ext)` explícito; `solo_sin_decision` en el router (`prioridades.py`) y en el servicio. |
| 2 | El filtro se aplica TAMBIÉN a la consulta de conteo (paginación honesta) | ✓ VERIFICADO | Dos `.where(vigente.id.is_(None))` espejados — filas (línea 269-271) y conteo (línea 286-287); el conteo reconstruye los outerjoin necesarios. |
| 3 | Purgar/recargar con decisiones → 409 operable y NO borra nada; sin decisiones funciona igual que hoy | ✓ VERIFICADO | `_guardar_decisiones()` invocada ANTES de borrar en `purgar()` y `recargar()` (ambas bajo `_cerradura_ingesta`); `DecisionesBloqueanPurga` con mensaje operable; `admin_ingesta.py` la traduce a 409 (patrón FuenteYaCargada). Pruebas en test_ingesta.py verdes. |
| 4 | Tras el 409, el conteo de decisiones NO cambia | ✓ VERIFICADO | Prueba negativa en test_ingesta.py (Test 5 del plan) — suite verde; el rollback en `except` restaura la sesión. |
| 5 | La carrera guardia↔registro queda cerrada por la cerradura compartida | ✓ VERIFICADO | Mismo RLock (alias `cerradura_ingesta`) tomado por registrar_decision, cargar, purgar y recargar — verificado en ambos servicios. |
| 6 | El catálogo semilla sobrevive a la recarga | ✓ VERIFICADO | `sembrar_catalogos` vive FUERA de ServicioIngesta (lifespan); `_purgar_sin_commit` solo borra eventos/registro/agregados de fuente simulada — nunca catálogos; prueba dedicada verde. |
| 7 | El orden de la cascada NO cambia con el chip embebido | ✓ VERIFICADO | El order_by de `prioridades()` queda intacto tras los JOINs (es_prioritario → pet → recurrencia → id); prueba de cascada inalterada verde. |

**03-04 — Pantalla /evento/:id (11 truths)**

| # | Truth (resumen) | Estado | Evidencia |
|---|-----------------|--------|-----------|
| 1 | "Decidir este caso" en el panel es el ÚNICO punto de entrada desde el tablero | ✓ VERIFICADO | `PanelExplicacion.tsx:121-127` botón `cp-btn-decidir` con useNavigate a `/evento/${prioridad.id}`; la fila del tablero solo abre el panel (TablaPrioridades `enAbrirDetalle`); ChipDecision es informativo (no navega). |
| 2 | Pantalla dedicada con migas, encabezado bloqueado (ID mono, intersección 22px/700, metadatos, pill DATOS SIMULADOS, PET 44px/700 con banda) — datos SERVIDOS por el DTO | ✓ VERIFICADO | `Evento.tsx`: crumb "← Volver al tablero" + "Tablero / Detalle del evento"; `ev-inter` con `interseccion_nombre`, `ev-meta` con fecha·franja·actores servidos, pill condicionada a `es_simulado`, `pet-num` con `claseBanda`; SIN obtenerIntersecciones/obtenerActores en la carga. |
| 3 | Video embebido con velocidades 1×/0,5×/0,25× (coma) vía playbackRate; rótulo demostrativo + nota ~10 s; sin clip → aviso | ✓ VERIFICADO | `ReproductorEvidencia.tsx`: VELOCIDADES con etiquetas "1×"/"0,5×"/"0,25×", `useEffect` asigna `videoRef.current.playbackRate`, `aria-pressed` en el activo; rótulo largo y nota; `cp-video-ausente` con "Video no disponible para este evento". |
| 4 | La fuente del video es SIEMPRE la video_url del detalle (VIDEO-03) | ✓ VERIFICADO | `src={videoUrl}` del prop; cero literales de fuente en el componente (lectura completa). |
| 5 | Explicación completa repetida en tamaño completo (D-04) | ✓ VERIFICADO | `cp-explicacion` dl con Fuente/Periodo/Recurrencia (número + etiqueta llana)/Criterio/Limitación en `Evento.tsx`. |
| 6 | Chips de causa: sugerida resaltada con "Sugerida" — UN solo marcado; cambio de causa re-consulta ?causa_id | ✓ VERIFICADO | `SelectorCausa.tsx`: tag "Sugerida" SOLO cuando `activaEsta && causa.id === causaSugerida.id`; `Evento.tsx::cambiarCausa` mueve el resaltado de inmediato, limpia la elección y re-consulta `obtenerDetalleEvento(id, causaId)` con spinner propio. |
| 7 | Tarjetas REC-02 + apoyo externo + "Elegir esta recomendación" SIN prellenar (D-10) | ✓ VERIFICADO | `TarjetaRecomendacion.tsx` con los 6 campos + marca; `FormularioDecision.tsx` con todos los `useState("")` vacíos — sin valores iniciales; la elección solo marca la tarjeta. |
| 8 | Formulario D-09 (datalists, fecha objetivo, apoyo externo, pill D-08) → POST 201 → Alert visible DE INMEDIATO → navigate tras ~1,5 s; botón deshabilitado mientras envía; errores conservan lo escrito | ✓ VERIFICADO | `Evento.tsx::registrar`: `setExito(true)` antes del `setTimeout(() => navigate("/"), 1500)`; `FormularioDecision` deshabilita con `enviando` (prop) y los estados controlados conservan lo escrito en error (el error se muestra en la página sin desmontar el formulario). Datalists de ejecutores/decisores desde obtenerPersonas. |
| 9 | Con decisión previa: vigente + "Historial de decisiones de este evento" + "Anular decisión" con ConfirmacionAccion danger → POST {estado:"anulada"} SOLO | ✓ VERIFICADO | `Evento.tsx`: bloque vigente + historial con v{n} y nota "La decisión vigente es la última versión."; `anular()` envía `{ estado: "anulada" }` exacto (contrato C-1); ConfirmacionAccion con copy bloqueado. |
| 10 | Estados del UI-SPEC: carga, error con Reintentar + Volver al tablero, vacío de causa con invitación al texto libre, id inválido → "Evento no encontrado" | ✓ VERIFICADO | `Evento.tsx`: Spinner "Cargando evento…" / "Cargando catálogo de recomendaciones…"; Alert con botones; vacío de causa con invitación; validación `/^\d+$/` + 404 → NoEncontrado. |
| 11 | El foco al regresar del flujo va al TABLERO (sin ref de fila de origen) | ✓ VERIFICADO | "Volver sin guardar", crumb y post-registro usan `navigate("/")` sin propagar id de fila; el foco al montar va al encabezado de la página del evento (encabezadoRef). |

**03-05 — Memoria /decisiones + chip en tablero + manuales (8 truths)**

| # | Truth (resumen) | Estado | Evidencia |
|---|-----------------|--------|-----------|
| 1 | Enlace "Decisiones" entre Inicio y Administración abre /decisiones con filtros por responsable, estado e intersección (D-15) | ✓ VERIFICADO | `Layout.tsx:31-32` Nav.Link a /decisiones; `Decisiones.tsx` con 3 Form.Select (personas de ejecución, ESTADOS_DECISION_FILTRO, intersecciones). |
| 2 | Tabla densa con datos resueltos del DTO (C-2) y acción "Ver" → /evento/{id} — el cliente NO resuelve nada | ✓ VERIFICADO | `Decisiones.tsx` consume `interseccion_nombre`, `evento_fecha_hora`, `recomendacion_titulo ?? texto_final`, `responsable_nombre`, `registrado_por_nombre`, `estado_etiqueta` directo del DTO; "Ver" navega a `/evento/${d.evento_id}`. |
| 3 | Opciones del filtro de estado desde la constante espejo ESTADOS_DECISION_FILTRO (patrón FRANJAS) | ✓ VERIFICADO | Constante en `cliente.ts` con comentario D-08 (Decidida/Anulada en Fase 3); el select se construye mapeándola. |
| 4 | Paginación patrón tablero + estados del UI-SPEC (vacío sin registros, vacío con filtros + Limpiar filtros, carga, error con Reintentar) | ✓ VERIFICADO | `rangoPaginas` + Pagination con offset/limit; los 4 estados con los copies bloqueados en `Decisiones.tsx`; `solicitudVigente` evita respuestas cruzadas. |
| 5 | Chip de decisión DENTRO de la celda Intersección (sin columnas nuevas) con sub-línea y leyenda al pie (D-16) | ✓ VERIFICADO | `TablaPrioridades.tsx:112-127`: ChipDecision antes del nombre, misma celda, thead sin columnas nuevas; sub-línea `{resumen} · v{n}`; leyenda "✓ Decidida · ✕ Anulada · ○ Sin decisión — El estado se registra desde el detalle del evento." en `Tablero.tsx:359-361`. |
| 6 | Filtro rápido "Solo sin decisión" con aria-pressed, envía solo_sin_decision=true y resetea offset (D-17) | ✓ VERIFICADO | `FiltrosTablero.tsx:104-108` (aria-pressed + copy); `Tablero.tsx:158,306` incluye el parámetro y resetea offset al alternar; `cliente.ts` lo serializa en la consulta. |
| 7 | Backstop long-text: truncado con elipsis + title, sin romper la altura de fila | ✓ VERIFICADO | `cp-sublinea`/`cp-texto-truncado` con atributo `title` en TablaPrioridades (sub-línea) y Decisiones (decisión/responsable/registrada por). |
| 8 | Manuales: consulta documenta flujo completo y administración la purga 409 — sin términos prohibidos | ✓ VERIFICADO | `docs/manuales/consulta.md`: secciones "Decidir un caso" (125), "Historial y anulación" (168), "Consultar las decisiones" (180), filtro "Solo sin decisión" (196), marca Datos simulados; `docs/manuales/administracion.md:40-45` "Purga con decisiones registradas" con el 409. Búsqueda de "Vialyzer" y "KPI" en los 3 manuales: cero coincidencias. |

**Score:** 23/23 truths verificados (0 present-but-behavior-unverified; 0 FAILED — el 1 gap de la verificación inicial quedó cerrado, ver Gaps Summary).

### Required Artifacts

| Artifact | Esperado | Estado | Detalles |
|----------|----------|--------|----------|
| `backend/app/models/decision.py` | Decision append-only + enums + constraint | ✓ VERIFICADO | UniqueConstraint(evento_id, version) + índices + ESTADOS_DECISION/ETIQUETAS_ESTADO |
| `backend/app/models/recomendacion.py` | CausaProbable + RecomendacionCatalogo (REC-02) | ✓ VERIFICADO | Campos REC-02 completos + causa_probable_id + requiere_apoyo_externo |
| `backend/app/models/persona.py` | Persona con roles | ✓ VERIFICADO | nombre único + rol decision/ejecucion |
| `backend/app/models/evento.py` | Columna causa_probable_id | ✓ VERIFICADO | FK nullable (get-or-create en ingesta) |
| `backend/app/schemas/decisiones.py` | DTOs con validador C-1 y C-2 | ✓ VERIFICADO | DecisionNuevaDTO/DecisionDTO/DecisionFilaDTO/DecisionListaDTO/DetalleEventoDTO |
| `backend/app/services/decisiones.py` | ServicioDecisiones + errores de dominio | ✓ VERIFICADO | cerradura, herencia de anulación, mapeo 409 por origen |
| `backend/app/services/seed_catalogos.py` | Seed idempotente + constantes | ✓ VERIFICADO | 8 causas × 2–3 recomendaciones, CAUSAS_SEMILLA |
| `backend/app/services/ingesta.py` | cerradura_ingesta + _guardar_decisiones | ✓ VERIFICADO | Alias público + guardia en purgar/recargar |
| `backend/app/services/priorizacion.py` | franja_de_hora + detalle_evento + chip embebido | ✓ VERIFICADO | Fuente única de fronteras; LEFT JOINs sin N+1 |
| `backend/app/routers/decisiones.py` | POST + GET sin rutas de modificación | ✓ VERIFICADO | 201/404/409/422; sin PUT/DELETE |
| `backend/app/routers/detalle_evento.py` | GET detalle con ?causa_id | ✓ VERIFICADO | Patrón delgado, 404 en español |
| `backend/app/routers/catalogos.py` | GET /personas y /causas | ✓ VERIFICADO | Filtro por rol Literal |
| `backend/app/routers/prioridades.py` | solo_sin_decision | ✓ VERIFICADO | Query param + passthrough al servicio |
| `backend/app/main.py` | Lifespan con seed + routers | ✓ VERIFICADO | sembrar_catalogos tras create_all; 6 routers con /api |
| `frontend/src/api/cliente.ts` | Tipos + funciones + constante espejo | ✓ VERIFICADO | DetalleEvento/DecisionFila/listarDecisiones/registrarDecision/ESTADOS_DECISION_FILTRO |
| `frontend/src/App.tsx` | Rutas /evento/:id y /decisiones | ✓ VERIFICADO | Ambas montadas |
| `frontend/src/pages/Evento.tsx` | Pantalla dedicada completa | ✓ VERIFICADO | Todas las secciones; guardia `(detalle.recomendaciones ?? [])` aplicada (líneas 259/266) |
| `frontend/src/pages/Decisiones.tsx` | Memoria con filtros | ✓ VERIFICADO | Datos resueltos C-2 consumidos directo |
| `frontend/src/components/ReproductorEvidencia.tsx` | Video + velocidades + rótulo | ✓ VERIFICADO | playbackRate por ref, sin play() programático |
| `frontend/src/components/SelectorCausa.tsx` | Chips con regla de oro | ✓ VERIFICADO | Un solo marcado; tag "Sugerida" se mueve junto |
| `frontend/src/components/TarjetaRecomendacion.tsx` | REC-02 sin prellenar | ✓ VERIFICADO | enElegir solo marca |
| `frontend/src/components/FormularioDecision.tsx` | Sin prellenado + datalists | ✓ VERIFICADO | Estados vacíos; validación requerida |
| `frontend/src/components/ChipDecision.tsx` | Mapeo solo del estado servido | ✓ VERIFICADO | 3 variantes; nunca alerta en "Sin decisión" |
| `frontend/src/components/TablaPrioridades.tsx` | Chip en celda Intersección | ✓ VERIFICADO | Sin columnas nuevas; sub-línea + title |
| `frontend/src/components/FiltrosTablero.tsx` | Control "Solo sin decisión" | ✓ VERIFICADO | Props controladas + aria-pressed |
| `frontend/src/components/Layout.tsx` | Enlace Decisiones | ✓ VERIFICADO | Entre Inicio y Administración |
| `frontend/src/components/PanelExplicacion.tsx` | Botón "Decidir este caso" | ✓ VERIFICADO | Único cambio: pie con navegación |
| `docs/manuales/consulta.md` | Flujo completo | ✓ VERIFICADO | 3 secciones nuevas + marca simulada |
| `docs/manuales/administracion.md` | Purga 409 | ✓ VERIFICADO | Sección "Purga con decisiones registradas" |
| `docs/datos/generador.md` | Regla demostrativa | ✓ VERIFICADO | Sección 7 cita FRANJAS y CAUSAS_SEMILLA |

### Key Link Verification

| From | To | Via | Estado | Detalles |
|------|----|----|--------|----------|
| PanelExplicacion | /evento/:id → Evento | useNavigate + Route | ✓ WIRED | App.tsx monta la ruta; el botón navega |
| Evento | GET /api/eventos/{id}[?causa_id] | obtenerDetalleEvento | ✓ WIRED | cliente.ts construye el query param |
| SelectorCausa | GET /api/causas | obtenerCausas | ✓ WIRED | Chips alimentados del catálogo completo |
| FormularioDecision | POST /api/eventos/{id}/decisiones | registrarDecision | ✓ WIRED | 201 → Alert → temporizador → navigate |
| Anulación | POST {estado:"anulada"} | contrato C-1 | ✓ WIRED | Cuerpo mínimo; servidor hereda (servicio verificado) |
| Datalists | GET /api/personas | obtenerPersonas | ✓ WIRED | Filtro por rol en el cliente (ejecucion/decision) |
| ChipDecision | estado_decision embebido (03-03) | PrioridadDTO ampliado | ✓ WIRED | Sin peticiones extra |
| Filtro rápido | GET /api/prioridades?solo_sin_decision | ParametrosPrioridades | ✓ WIRED | Serializado en construirConsulta |
| Decisiones "Ver" | /evento/{evento_id} | navigate | ✓ WIRED | evento_id viene del DTO (C-2) |
| generador | seed_catalogos + franja_de_hora | imports | ✓ WIRED | Cero strings duplicados; fronteras compartidas |
| Decision (modelo) | evento/persona/recomendación | FKs + constraint | ✓ WIRED | Integridad garantizada por BD |

### Data-Flow Trace (Level 4)

| Artifact | Variable de datos | Fuente | ¿Datos reales? | Estado |
|----------|-------------------|--------|----------------|--------|
| Decisiones.tsx | interseccion_nombre / evento_fecha_hora / nombres | JOIN backend en GET /api/decisiones | Sí | ✓ FLOWING |
| Tablero (chip) | estado_decision / decision_version / decision_resumen | LEFT JOINs en prioridades() | Sí | ✓ FLOWING |
| Evento.tsx | franja / actores / intersección / recomendaciones | detalle_evento() con JOINs y franja_de_hora | Sí | ✓ FLOWING |
| ReproductorEvidencia | video_url | evento_nearness.video_url (referencia, clips demo) | Sí | ✓ FLOWING |
| FormularioDecision | datalists | GET /api/personas (seed) | Sí | ✓ FLOWING |

### Behavioral Spot-Checks

| Behavior | Comando | Resultado | Estado |
|----------|---------|-----------|--------|
| Suite backend completa | `uv run --directory backend pytest tests -q` | **89 passed** (re-ejecutado en esta verificación; 3:43) | ✓ PASS |
| Suite frontend completa | `npm --prefix frontend test -- --run` | **63/63 tests passed, exit code 0, 0 unhandled/uncaught errors** (re-ejecutado en re-verificación, 13,7 s) | ✓ PASS |
| Build de producción | `npm --prefix frontend run build` | ✓ built in 797ms (TS + Vite verdes) | ✓ PASS |
| Términos prohibidos en manuales | Select-String Vialyzer/KPI en 3 manuales | Cero coincidencias | ✓ PASS |
| Suite Decisiones aislada | `npm --prefix frontend test -- --run src/pages/Decisiones.test.tsx` | 7/7 passed, exit code 0, sin unhandled errors (re-ejecutado en re-verificación) | ✓ PASS |

Nota (actualizada en re-verificación): la guardia defensiva ahora cubre también `detalle.recomendaciones` — `(detalle.recomendaciones ?? [])` en las líneas 259 (length check) y 266 (map) de Evento.tsx, mismo patrón que las guardias ya presentes para `decisiones` y `fecha_hora`. El crash que se filtraba como unhandled error desapareció: suite completa 63/63 con exit 0 y suite Decisiones aislada 7/7 con exit 0. El gate `fails_when: "código de salida distinto de cero"` de los planes 03-04/03-05 se cumple.

### Probe Execution

| Probe | Comando | Resultado | Estado |
|-------|---------|-----------|--------|
| (sin probes declarados en los PLANs) | — | — | — |

### Decision Coverage (gate)

All trackable CONTEXT.md decisions are honored by shipped artifacts — 17/17 decisiones honradas (gate no bloqueante, resultado del CLI de cobertura).

### Requirements Coverage

| Requisito | Plan fuente | Descripción | Estado | Evidencia |
|-----------|-------------|-------------|--------|-----------|
| VIDEO-01 | 03-04 | Reproductor embebido sin salir del panel | ✓ SATISFECHO | Video embebido en la pantalla dedicada con retorno al tablero (el panel ofrece la vista previa; la reproducción completa vive en /evento/:id según D-01/D-02 del UI-SPEC) |
| VIDEO-02 | 03-04 | Clips demo marcados "CLIP DE DEMOSTRACIÓN — no corresponde al evento real" | ✓ SATISFECHO | Rótulo literal junto al video; VIDEO-02 checkbox en REQUIREMENTS.md queda pendiente de marcar por la desarrolladora (el archivo no se edita en verify) |
| VIDEO-03 | 03-02/03-04 | Fuente intercambiable — video_url por referencia | ✓ SATISFECHO | video_url viaja del proveedor por nombre → BD → DTO → `src={videoUrl}`; cero acople de fuente en el reproductor |
| REC-01 | 03-01/03-02 | Sugerencias del catálogo según el patrón, nunca automáticas | ✓ SATISFECHO | Regla demostrativa por (actor, franja) → causa → recomendaciones de esa causa; la decisión NUNCA se registra sin el botón (prohibición verificada) |
| REC-02 | 03-01/03-04 | Campos del catálogo (tipo, riesgo, descripción no técnica, responsable, plazo, prerrequisitos) | ✓ SATISFECHO | RECOMENDACIONES_SEMILLA con los 6 campos; TarjetaRecomendacion los muestra todos |
| REC-03 | 03-04 | Ajustar o escribir recomendación libre | ✓ SATISFECHO (según enmienda D-10) | **Nota:** el texto original de REC-03 en REQUIREMENTS.md ("llega prellenado") fue ENMENDADO por D-10 (2026-11-21): el formulario NO llega prellenado; los típicos son referencia informativa. El plan 03-04 documenta la enmienda y el código la implementa (campos vacíos, hint informativo). El archivo de requisitos conserva el texto original a propósito — la trazabilidad queda registrada aquí. |
| REC-04 | 03-01/03-03/03-05 | Decisión persistente con responsable, fecha y estado; consultable (memoria) | ✓ SATISFECHO | Append-only + persistencia probada + memoria /decisiones con filtros + chip en tablero |

Requisitos huérfanos (mapeados a la fase en REQUIREMENTS.md pero no reclamados por ningún plan): ninguno — 03-01..03-05 cubren VIDEO-01..03 y REC-01..04.

### Prohibiciones (must-NOT)

| Prohibición | Plan | Estado | Evidencia |
|-------------|------|--------|-----------|
| Nunca eliminar/actualizar una decisión registrada (append-only) | 03-01 | ✓ VERIFICADA | Sin rutas PUT/DELETE en routers/decisiones.py; anulación = INSERT; historial intacto probado |
| "vencida" NUNCA se almacena como estado | 03-01 | ✓ VERIFICADA | ESTADOS_DECISION sin ese valor; Literal en schema lo rechaza |
| El catálogo semilla NO se toca en purga/recarga | 03-01/03-03 | ✓ VERIFICADA | seed fuera de ServicioIngesta; prueba de conteos tras recargar |
| Sin CRUD de catálogos en UI ni gestión de usuarios | 03-01 | ✓ VERIFICADA | Routers de catálogos solo lectura; sin endpoints de escritura |
| Filtrado de recomendaciones por causa NUNCA en el navegador | 03-02 | ✓ VERIFICADA | Backend filtra por causa_id/causa sugerida; el front solo re-consulta |
| La regla demostrativa NUNCA redefine fronteras ni duplica nombres | 03-02 | ✓ VERIFICADA | franja_de_hora compartida + constantes del seed; pruebas de coherencia |
| Formulario NUNCA prellenado (D-10) | 03-04 | ✓ VERIFICADA | Estados iniciales vacíos; típicos solo como hint |
| NUNCA decisión automática sin acción humana | 03-04 | ✓ VERIFICADA | Único POST sale del submit (registrar/anular); doble clic → un solo POST (Test 11) |
| El clip NUNCA se presenta como evidencia real | 03-04 | ✓ VERIFICADA | Rótulo siempre visible junto al video; sin control para ocultarlo |
| NUNCA video.play() programático | 03-04 | ✓ VERIFICADA | Solo playbackRate por ref; stub de play() en setup.ts es para jsdom |
| SIN cuadro a cuadro | 03-04 | ✓ VERIFICADA | Solo botones de velocidad en el reproductor |
| Chip NUNCA añade columna nueva | 03-05 | ✓ VERIFICADA | thead intacto; chip dentro de la celda Intersección |
| "Sin decisión" NUNCA como alerta/error | 03-05 | ✓ VERIFICADA | Variante `sin` con borde punteado neutro (#B6C0D2), sin rojo/naranja |
| Lista de decisiones NUNCA como tarjetas en móvil | 03-05 | ✓ VERIFICADA | `table-responsive` (contenedor desplazable horizontal) |
| Manuales sin términos prohibidos de marca | 03-05 | ✓ VERIFICADA | Cero coincidencias de "Vialyzer"/"KPI" en los 3 manuales |
| El cliente NUNCA resuelve nombres/fechas (C-2) | 03-05 | ✓ VERIFICADA | Decisiones.tsx consume campos resueltos del DTO; sin joins en navegador |

### Anti-Patterns Found

| File | Line | Pattern | Severidad | Impacto |
|------|------|---------|-----------|---------|
| frontend/src/pages/Evento.tsx | 259, 266 | Acceso sin guardia a `detalle.recomendaciones` (mismo defecto que 03-05 corrigió para `decisiones`/`fecha_hora`) | ✓ RESUELTO en re-verificación | Guardia `(detalle.recomendaciones ?? [])` aplicada en ambas líneas; suite 63/63 con exit 0 y sin unhandled errors |
| — | — | Marcadores TBD/FIXME/XXX en archivos de la fase | — | Ninguno encontrado (búsqueda sobre los archivos cubiertos) |

### Human Verification Required

| # | Prueba | Esperado | Por qué humano |
|---|--------|----------|----------------|
| 1 | Reproducción REAL del clip .ogv en navegador (Chrome/Edge) desde /evento/{id} con velocidades 0,5× y 0,25× | El clip se ve y se escucha (o se ve sin audio), la lentitud se nota y el rótulo permanece visible | jsdom no implementa el pipeline de medios; la reproducción real no es verificable por código |
| 2 | Recorrido completo de 5 pasos: tablero → panel → "Decidir este caso" → pantalla → registrar decisión → regreso con chip | La decisión aparece como chip "✓ Decidida" en el tablero y en /decisiones; la confirmación se ve antes del regreso | Flujo end-to-end con navegador real y BD persistente |
| 3 | Anulación desde la pantalla con decisión previa | La vigente queda en historial, el chip pasa a "✕ Anulada" y nada se borra | Comportamiento visual + estado en BD |
| 4 | Contraste, foco visible y uso en móvil (≤760px) de las pantallas nuevas | Legible, foco visible, tabla desplazable sin tarjetas | Criterios visuales/accesibilidad |

### Gaps Summary

**Gap cerrado en re-verificación (2026-11-23) — sin gaps pendientes.**

El único gap de la verificación inicial (unhandled TypeError en `detalle.recomendaciones.length`, Evento.tsx:259) quedó resuelto: se aplicó la guardia defensiva `(detalle.recomendaciones ?? [])` en las líneas 259 (length check) y 266 (map), mismo patrón que las guardias ya presentes para `detalle.decisiones` y `detalle.fecha_hora`. Evidencia del comando limpio: `npm --prefix frontend test -- --run` → **63/63 passed, exit code 0, cero unhandled/uncaught errors** (13,7 s); suite Decisiones aislada 7/7 con exit 0; `npm --prefix frontend run build` → verde (tsc + Vite, 1,10 s).

Todo lo demás del goal — detalle del evento, video embebido marcado, recomendaciones por causa ajustables/libres, registro persistente con responsable/fecha/estado, memoria consultable, chip y filtro en tablero, purga segura y manuales — está implementado, cableado, con datos fluyendo del backend y probado (89/89 backend, 63/63 frontend, build verde).

---

_Verificado: 2026-11-23_
_Verificador: the agent (gsd-verifier)_

Re-verificación: 2026-11-23 — gap cerrado, veredicto passed.
