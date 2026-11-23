---
phase: 03-flujo-del-usuario-video-recomendaciones-y-decisi-n
reviewers:
  - slug: internal-glm
    label: "GLM-5.3 Flash (GitHub Copilot) — revisión interna a solicitud del usuario ('realiza la revisión tú')"
    mode: source-grounded
date: 2026-11-22
plans_reviewed: 5
plan_ids: [03-01, 03-02, 03-03, 03-04, 03-05]
note: >
  Revisión ejecutada por el agente de sesión (sin CLIs externos) siguiendo el
  contrato del workflow review.md: verificación contra el código fuente con
  citas path:línea, cobertura de los 5 planes y veredicto por plan.
---

# REVIEWS — Phase 3: Flujo del usuario (video, recomendaciones y decisión)

## Consensus Summary

Los 5 planes son coherentes entre sí, trazan cada decisión D-xx a un artefacto
concreto y citan patrones existentes que **fueron verificados en el repo y
existen tal como se afirma** (fixtures de `conftest.py`, patrón
`FuenteYaCargada`→409, get-or-create de `_persistir_fuente`, catch-all del SPA
en `main.py:96-112`, `filaQueAbrio` en `PanelExplicacion.tsx:33-40`,
`solicitudVigente`/`rangoPaginas` en `Tablero.tsx:61,98`, jsdom 31.0.1 en
`frontend/package.json:27`). El hallazgo más grave es una **inconsistencia de
contrato entre 03-01 y 03-04**: el validador XOR de `DecisionNuevaDTO`
rechazaría el POST de anulación que 03-04 Task 3 ordena hacer. Hay además dos
huecos de contrato DTO (payload de anulación, campos del evento en
`DecisionListaDTO`) y una carrera menor guardia-de-purga vs. registro de
decisión. Ninguno invalida la estructura: son ajustes acotados antes de
ejecutar.

**Veredicto global: MEDIUM** — ejecutable tras incorporar los 3 hallazgos HIGH/MEDIUM-HIGH de abajo.

---

## 03-01

### Summary
Plan sólido que construye la entidad Decisión append-only con historial por
versiones, catálogo semilla aprobado por la usuaria (checkpoint D-12 bien
puesto como Task 2 bloqueante ANTES de congelar el seed) y API de
creación/consulta. El patrón de errores de dominio y la constraint única por
BD están bien elegidos y verificados contra los patrones existentes.

### Strengths
- La prohibición de usar `version_id_col` (versionado optimista de SQLAlchemy) es correcta y está bien razonada en 03-RESEARCH Pattern 1; el verify lo chequea por texto.
- `must_haves.truths` resuelve el probe REC-04 con criterios operables (v1 = primera, max+1, 409 por constraint, fechas naive A8).
- El checkpoint humano (Task 2) respeta D-12 sin bloquear el modelado (Task 1 no depende del contenido del catálogo).
- Anticipa el conflicto seed-vs-tests: las pruebas de Task 1 filtran por filas propias, no por conteos globales (el lifespan sembrará tras Task 3 — `backend/tests/conftest.py:44-70` reemplaza el engine module-level, así que el seed cae en la BD de prueba; correcto).
- Prohibiciones explícitas de rutas de modificación/borrado alineadas con D-07.

### Concerns
- **HIGH — El validador XOR de `DecisionNuevaDTO` rompe la anulación de 03-04.** La Task 1 de 03-01 especifica `model_validator` con "recomendacion_id O texto_final presente", pero 03-04 Task 3 registra la anulación "vía el MISMO POST" con estado "anulada" — que no lleva ni recomendación ni texto. Tal como está, ese POST responde 422. El validador debe condicionarse: la XOR aplica solo cuando `estado != "anulada"` (o la anulación exige su propio DTO). Definirlo AQUÍ (03-01 fija el contrato) y no descubrirlo en 03-04.
- **MEDIUM-HIGH — El payload de anulación no define responsable/registrado_por.** `DecisionNuevaDTO` los declara requeridos; la anulación se dispara desde una confirmación sin formulario (03-04). Sin login (ADR-0002) no hay identidad de la que derivarla. Decidir: reutilizar los de la versión vigente, o pedir selección previa. Queda sin dueño entre 03-01 y 03-04.
- **MEDIUM — `except IntegrityError` → 409 es demasiado ancho.** La misma constraint única no es la única fuente de IntegrityError; el mensaje fijo "La decisión ya fue registrada…" puede mentir ante otra violación. Verificar `orig`/mensaje de la excepción o documentar que en SQLite las FK no arden (`backend/app/db.py:24-33` no activa `PRAGMA foreign_keys`, verificado).
- **LOW — `Literal[ESTADOS_DECISION]` no es Python válido tal cual** (Literal no acepta una tupla variable); el ejecutor deberá inlinear los valores. Cosmético, pero el texto del plan puede confundir.
- **LOW — El filtro `interseccion_id` de GET /api/decisiones exige JOIN con `evento_nearness`;** el plan no lo menciona. Trivial, pero conviene nombrarlo en el artefacto del router.

### Suggestions
- Añadir a `must_haves.truths` una verdad explícita: "la anulación es un POST válido del mismo endpoint con estado 'anulada' sin recomendación ni texto" + su prueba en `test_decisiones.py`.
- En el verify de Task 1, el assert `'version_id' not in m` puede dar falso positivo con un comentario; aceptable, pero considerar `'version_id_col' not in m` sobre `__mapper_args__`.
- Especificar en el artefacto de `DecisionListaDTO` los campos del evento que servirá (ver hallazgo cruzado C-2 abajo, afecta a 03-05).

### Risk Assessment
**MEDIUM** — El modelo y el servicio están bien planteados; el riesgo vive en el contrato del DTO (XOR + anulación) que se propaga a 03-04 si no se corrige aquí.

---

## 03-02

### Summary
El pipeline causa→BD→detalle está bien descompuesto (generador → get-or-create
→ detalle con `?causa_id`) y respeta la decisión de stack (filtrado en
backend). La verificación del repositorio confirma que los puntos de anclaje
existen: `_persistir_fuente` con get-or-create
(`backend/app/services/ingesta.py:73-87`), inserción masiva
(`ingesta.py:145-160`), patrón de catálogos
(`backend/app/routers/catalogos.py:36-47`) y la guardia del contrato
cronológico (`backend/tests/test_api.py:141-167`).

### Strengths
- El `?causa_id` que re-consulta el detalle es el camino de datos correcto para el cambio de causa (sketch 006) sin lógica de filtrado en el navegador.
- Mantener `causa_sugerida` intacta al consultar otra causa alimenta la nota de referencia "El sistema había sugerido…" — detalle de trazabilidad bien pensado.
- La regla demostrativa documentada en `docs/datos/generador.md` respeta DATA-03 (fuente intercambiable) y queda calibrable sin tocar UI.
- Guardia explícita de no-regresión del contrato cronológico de `/api/eventos`.

### Concerns
- **MEDIUM — La regla actor/franja→causa no define qué definición de "franja" usa.** El generador trabaja con horas pico 8/13/18 (`backend/app/services/generador.py:55-58`), mientras las franjas del contrato del backend son mañana 6–12, tarde 12–18, noche 18–6 (`backend/app/services/priorizacion.py`, `FRANJAS`). Si la regla demostrativa usa otra partición, la documentación y la explicación en pantalla pueden contradecirse. Fijar: la regla usa las MISMAS fronteras de `FRANJAS`.
- **MEDIUM — Dependencia de contenido humano en tiempo de código.** La constante de la regla usa los nombres aprobados en 03-01 Task 2; si la usuaria renombra causas, hay que editar dos archivos (regla + seed). El plan lo anticipa, pero conviene que la regla referencie las constantes del seed (import) y no strings literales duplicados.
- **LOW — Test 1 ("al menos 2 causas distintas") depende de que el dataset genere eventos Motocicleta Y nocturnos;** con ~600 eventos/intersección/mes y mezcla real de actores es seguro, pero la prueba acopla la regla a la calibración. Aceptable para demo.
- **LOW — Colocar el armado del detalle en `services/priorizacion.py` estira la cohesión del módulo** (no es priorización); pragmático porque reutiliza `banda_de`/`LIMITACIONES_PILOTO`/`_recurrencia_critica`, pero si crece, extraer a `services/detalle.py` en Fase 4.

### Suggestions
- Documentar en la regla del generador el mapeo hora→franja con las mismas fronteras de `FRANJAS` (citar el símbolo).
- Que `generador.py` importe los nombres de causa desde `services/seed_catalogos.py` (fuente única de verdad del contenido aprobado).

### Risk Assessment
**LOW-MEDIUM** — Camino de datos claro y probado; los riesgos son de documentación/consistencia de nombres, no de diseño.

---

## 03-03

### Summary
Chip embebido sin N+1 y purga segura con 409 son las piezas correctas para
proteger la memoria de decisión (REC-04). La guardia a nivel servicio es la
respuesta adecuada a la ausencia de `PRAGMA foreign_keys` en SQLite
(verificado en `backend/app/db.py:24-33`), y el patrón
`FuenteYaCargada`→409 existe exactamente como lo cita
(`backend/app/services/ingesta.py:33`, `backend/app/routers/admin_ingesta.py:29-31`).

### Strengths
- Una sola consulta con subconsulta correlacionada (técnica ya usada en `_recurrencia_critica`) — el anti-N+1 está bien fundado.
- Test 4 ("el catálogo sobrevive a la recarga") cierra el hoyo de forma regresiva: `_purgar_sin_commit` solo borra eventos/agregados/registros de la fuente, nunca tablas de catálogo — verificado en `backend/app/services/ingesta.py:198+`.
- La decisión de producto (eventos con decisión NO se purgan; exigir gestión previa) está tomada y justificada, no dejada abierta.
- Test 6 protege la propiedad más importante del tablero: la decisión no reordena la cascada.

### Concerns
- **MEDIUM-HIGH — Carrera guardia-de-purga vs. registro de decisión no cerrada.** El threat model T-03-05 afirma "RLock existente de la ingesta" como mitigación, pero `_cerraradura_ingesta` solo serializa cargar/purgar/recargar (`backend/app/services/ingesta.py:25-27`) — `ServicioDecisiones.registrar_decision` (03-01) NO la toma. Secuencia posible: guardia pasa (0 decisiones) → se registra una decisión y commitea → la purga borra los eventos → decisión huérfana, sin 409. En el piloto (un usuario, SQLite single-writer) la ventana es mínima, pero la afirmación del threat model es hoy incorrecta. Fix barato: que `registrar_decision` adquiera el mismo RLock (o re-chequear dentro de la transacción de purga inmediatamente antes del DELETE y documentar el margen).
- **MEDIUM — El filtro `solo_sin_decision` debe aplicarse TAMBIÉN a la consulta de conteo.** El total se calcula con un SELECT aparte (`backend/app/services/priorizacion.py`, bloque `conteo`); si el filtro solo cae en el SELECT de filas, la paginación miente. El plan dice "_aplicar_filtros o condición adicional" sin distinguir las dos consultas.
- **LOW — `decision_resumen` con COALESCE(texto_final, título de recomendación) exige un segundo LEFT JOIN al catálogo dentro de la misma consulta;** sigue siendo una sola consulta, pero conviene nombrarlo en el artefacto para que el ejecutor no lo resuelva con una segunda query.

### Suggestions
- Añadir prueba negativa: decisión registrada sobre evento simulado + intento de purga → 409 y conteo de decisiones SIN cambio (no solo eventos intactos).
- En el verify, agregar un assert de que `solo_sin_decision` aparece en la consulta de conteo (o prueba de total coherente con las filas filtradas).

### Risk Assessment
**MEDIUM** — Diseño correcto; la carrera documentada incorrectamente y el conteo desalineado son los dos puntos a ajustar antes de ejecutar.

---

## 03-04

### Summary
La pantalla dedicada está exhaustivamente especificada (copies bloqueados,
orden visual del sketch 004, estados de borde, prohibiciones de autoplay y
prellenado). Los anclajes técnicos citados existen: catch-all del SPA para
deep-link (`backend/app/main.py:96-112`), `NoEncontrado`
(`frontend/src/App.tsx:12-25`), patrón `filaQueAbrio`
(`frontend/src/components/PanelExplicacion.tsx:33-40`), jsdom 31 con
`playbackRate` nativo (`frontend/package.json:27` + RESEARCH verificado).

### Strengths
- D-01 como punto de entrada ÚNICO con prueba de exclusividad (Test 5 de Task 1) — evita la deriva de superficies de navegación.
- La regla de oro del sketch 006 (un solo chip marcado; resaltado inmediato, tarjetas al responder) queda operacionalizada con estado controlado y re-consulta — coherente con el backend de 03-02.
- Prohibición P4 (nunca `play()` programático) consistente con el hallazgo empírico de jsdom y con el stub defensivo de `test/setup.ts`.
- Doble clic → un solo POST (Pitfall 5) con respaldo de la constraint de BD (03-01): defensa en profundidad real.

### Concerns
- **HIGH — Hereda el fallo de contrato de 03-01:** la anulación "vía el MISMO POST" con estado "anulada" y sin recomendación/texto es rechazada por el validador XOR de `DecisionNuevaDTO` (ver 03-01). Además falta definir de dónde salen `responsable_id`/`registrado_por_id` de la versión de anulación (no hay formulario ni login). Este plan debe recibir el contrato resuelto, no resolverlo.
- **MEDIUM — "Alert breve 'Decisión registrada ✓' y navigate('/')": si ambas ocurren juntas, la Alert se desmonta antes de verse.** El UI-SPEC es el contrato; aclarar la mecánica (navegar tras un breve timeout con la Alert visible, o llevar la confirmación como `location.state` y pintarla en el tablero). Tal como está, la prueba del Test 5 de Task 2 puede pasar mientras el usuario nunca ve la confirmación.
- **LOW — Test 3 de Task 1 depende del hallazgo empírico de jsdom 31** ("sin stubs"); el stub defensivo de `setup.ts` contradice en parte el texto. Inofensivo (el stub es de `play`, la prueba usa `playbackRate`), pero dejar un comentario que explique la división para no "arreglar" uno de los dos lados después.
- **LOW — La nota "propagar el id de origen si aplica, discreción del agente" (devolución de foco) es la única parte del plan sin criterio de aceptación;** con `filaQueAbrio` existente es razonable, pero si el retorno es `navigate("/")` el ref del panel se pierde (otro montaje). Asumir que el foco vuelve al tablero, no a la fila, salvo que se implemente el estado de origen.

### Suggestions
- Mover la definición del payload de anulación a 03-01 (DTO o campos opcionales) y aquí solo consumirla.
- Definir la mecánica exacta de la confirmación + navegación (copiar del UI-SPEC si ya lo resuelve).

### Risk Assessment
**MEDIUM** — La pantalla está bien diseñada; su riesgo no es de UI sino del contrato de anulación que viene de 03-01.

---

## 03-05

### Summary
Cierra la fase con la memoria consultable (D-15), el chip en el tablero
(D-16, sketch 005) y los manuales. Los patrones que reclama existen y fueron
verificados: `solicitudVigente` (`frontend/src/pages/Tablero.tsx:98`),
`rangoPaginas` (`Tablero.tsx:61`), `Nav.Link as={NavLink}`
(`frontend/src/components/Layout.tsx:26-31`), `claseBanda` como mapeo puro
(`frontend/src/utils/formato.ts`). El backstop long-text con elipsis+title y
la prohibición de tarjetas en móvil cubren los casos feos típicos de tablas densas.

### Strengths
- El chip SOLO mapea el estado servido por el backend (patrón `claseBanda`) — coherente con la regla institucional de que el navegador nunca deriva estados.
- Los dos vacíos diferenciados ("sin registros" vs "con filtros sin resultados" + "Limpiar filtros") son exactamente los que un usuario no técnico necesita.
- Los manuales entran al contrato de la fase con verify automatizado de términos prohibidos (Vialyzer/KPI) — la restricción de marca se vuelve regresión, no memoria.
- "Ver" → `/evento/{id}` reutiliza la pantalla de 03-04 en lugar de duplicar detalle.

### Concerns
- **MEDIUM-HIGH — Contrato DTO incompleto para renderizar la tabla (depende de 03-01).** Test 1 exige por fila "evento (intersección + fecha · hora)", responsable y registrada por con nombre. Eso requiere que `DecisionListaDTO` (03-01) traiga campos resueltos del evento (intersección, fecha_hora) y de personas. 03-01 no define esos campos; 03-05 dice "si trae solo IDs, resolverlos con los catálogos" — pero la fecha·hora del evento NO vive en ningún catálogo: si el DTO no la trae, no hay de dónde. Fijar el contrato en 03-01 (JOIN evento→intersección ya necesario para el filtro `interseccion_id`).
- **MEDIUM — El filtro de estado de la memoria lista "Decidida"/"Anulada" (D-08, Fase 3);** correcto, pero el select debe construirse desde `ETIQUETAS_ESTADO` servidas por el backend (o constante espejo documentada como `FRANJAS` en `cliente.ts`) para no introducir un tercer lugar donde viven las etiquetas.
- **LOW — "extraer a utilitario compartido o duplicar pequeño, discreción del agente" (rangoPaginas):** duplicar es aceptable por ahora; si se extrae, moverlo a `utils/formato.ts` y reexportar, no crear un tercer utilitario.
- **LOW — El verify de Task 3 corre con CWD=backend y rutas `../docs/...`;** correcto pero frágil si alguien lo ejecuta desde la raíz. Considerar `Path('docs/...')` resuelto desde `BACKEND_ROOT.parent`.

### Suggestions
- Añadir a 03-01 la verdad "GET /api/decisiones devuelve por fila los datos del evento (intersección, fecha·hora) y nombres de personas resueltos" con su prueba.
- En `cliente.ts`, construir las opciones del filtro de estado desde una constante espejo comentada (patrón `FRANJAS`).

### Risk Assessment
**MEDIUM** — UI y manuales bien especificados; el riesgo es el contrato de datos que viene de 03-01 (mismo patrón que 03-04/03-05: la fase depende de que 03-01 fije DTOs completos).

---

## Hallazgos transversales

- **C-1 (HIGH, 03-01↔03-04):** validador XOR vs. POST de anulación + payload de anulación sin responsable. Resolver en 03-01 antes de ejecutar la ola 1; es el único hallazgo que rompe un flujo completo de la fase.
- **C-2 (MEDIUM-HIGH, 03-01↔03-05):** `DecisionListaDTO` sin campos del evento (intersección, fecha·hora) ni nombres de personas resueltos; la memoria de 03-05 no puede renderizar sin ellos.
- **C-3 (MEDIUM-HIGH, 03-03):** threat model afirma mitigación por RLock que no cubre el registro de decisiones; carrera guardia→purga posible. Tomar el RLock en `registrar_decision` o re-chequear en transacción.
- **C-4 (LOW, proceso):** `.planning/REQUIREMENTS.md:33` aún redacta REC-03 como "llega prellenado", enmendado por D-10 (2026-11-21). Los planes lo documentan, pero el REQUIREMENTS debería registrar la enmienda para no confundir a un lector nuevo.
- **C-5 (LOW):** los tres planes de backend re-declaran "cero paquetes nuevos" y lo verifican; verificado también contra `backend/pyproject.toml` y `frontend/package.json` — no hay instalación nueva en ninguna tarea. Correcto.

## Cobertura de planes

Total de planes en esta revisión: 5 — 03-01, 03-02, 03-03, 03-04, 03-05. Cada uno tiene su sección propia arriba; no se omitió ninguno.
