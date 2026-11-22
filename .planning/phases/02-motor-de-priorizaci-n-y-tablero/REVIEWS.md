---
phase: 02-motor-de-priorizaci-n-y-tablero
reviewed_at: "2026-11-19"
review_mode: self-review (el usuario pidió "realiza la revisión tú" — sin CLIs externos)
reviewers:
  - slug: copilot-glm
    model: GitHub Copilot (GLM-5.3 Flash) — revisión propia, source-grounded
plans_total: 3
plan_ids: [02-01, 02-02, 02-03]
verification: todos los hallazgos fueron verificados contra el código fuente real del repo
---

# REVIEWS — Fase 2: Motor de priorización y tablero

Revisión adversarial de los 3 planes de la fase. Cada hallazgo cita evidencia `archivo:línea` verificada contra el repo; los planes NO se revisaron solo por su texto.

**Cobertura de planes (manifest):** 3/3 revisados — `02-01`, `02-02`, `02-03`.

---

## 02-01

### Resumen

Plan sólido y bien anclado: la cascada PRIOR-01 se prueba con casos deterministas concretos (motociclista 3,80 s antes que no-motociclista 1,40 s), el orden total con `id.asc()` protege la paginación, y el modelo de amenazas es coherente (cero paquetes nuevos, SQL parametrizado). Sin embargo, contiene un error factual que rompe la cascada (nombre del actor prioritario), omite un archivo de test que se rompe con seguridad durante su propia ejecución (App.test.tsx), y su decisión de endpoint contradice al plan 02-02.

### Fortalezas

- Test 1 codifica PRIOR-01 literalmente como comportamiento observable (`02-01-PLAN.md` Task 1 Test 1): precedencia del actor prioritario sobre el PET es lo primero que se prueba, no un efecto colateral.
- El desempate final `EventoNearness.id.asc()` replica el contrato de paginación estable ya probado en `backend/tests/test_api.py:70-89` — la paginación offset/limit no puede repetir ni saltar filas.
- La prohibición "no crear Top 10 separado" (D-02) y "bandas fijas 1/3/5" (D-06) están en `must_haves` con verificación asociada.
- Threat model honesto: T-02-SC declara cero instalación de paquetes, coherente con `02-RESEARCH.md` (Package Legitimacy Audit: no aplica).

### Hallazgos

- **HIGH — El actor prioritario se llama "Motocicleta" en el catálogo, no "Motociclista".** El plan ordena "resolver `Motociclista` por nombre del catálogo" (`02-01-PLAN.md` Task 1 action) y el research fija `ACTOR_PRIORITARIO = "Motociclista"`. Pero el catálogo real cargado por la fuente simulada es `{"actor": "Motocicleta"}` (`Idea/Context/Datos/datos-cgm-jun-ago-2026.json:29`; el test de catálogos afirma el set `{Camión, Bus, Van, Automóvil, Motocicleta, Bicicleta}` en `backend/tests/test_api.py:22-28`). Resolver "Motociclista" devuelve `None` y el fallback del patrón (`else literal(0)`, `02-RESEARCH.md` Pattern 1) **degrada la cascada a solo-PET silenciosamente** — exactamente el fallo que PRIOR-01 no se puede permitir. Corrección: buscar por "Motocicleta" (el copy de UI sigue diciendo "motociclista", eso no cambia), y hacer que la ausencia del actor prioritario en el catálogo sea un fallo ruidoso (excepción o log + test que afirme que el fallback NO se activó en los tests de cascada).
- **HIGH — `App.test.tsx` se rompe y no está en `files_modified`.** El test de la ruta `/` afirma `screen.getByText(/Bienvenido a Cali Previene/i)` (`frontend/src/App.test.tsx:37-41`), texto que renderiza `Inicio.tsx` (`frontend/src/pages/Inicio.tsx:12`), que Task 3 elimina. El frontmatter `files_modified` de 02-01 y los `files` de Task 3 NO incluyen `frontend/src/App.test.tsx` — la suite de Vitest queda roja en el mismo paso que migra la ruta. Ni 02-02 ni 02-03 lo reparan. Corrección: añadir `frontend/src/App.test.tsx` a Task 3 con la actualización de la aserción (p. ej. que `/` renderice la prioridad recibida, que ya es el propósito de `Tablero.test.tsx`).
- **MEDIUM — Los tests deterministas de cascada necesitan filas artesanales, no el dataset generado.** `cliente_con_datos` carga miles de eventos con PET ~ lognormal (`backend/tests/test_api.py:11-15`; `backend/app/services/generador.py:43-46`): encontrar por casualidad "motociclista PET 3,80 vs no-motociclista PET 1,40 en la misma intersección/mes" es frágil. El plan debe decir explícitamente que los tests insertan filas específicas vía la fixture de sesión (patrón `_ids` de `backend/tests/test_api.py:22-29`) en vez de depender del dataset del generador.
- **LOW — Mapeo de la fuente institucional sin especificar.** La BD guarda `fuente="simulado"` (`backend/app/providers/simulado_cgm.py:65`), pero el DTO debe exponer "Plataforma central CGM Cali y analítica de tráfico (simulada)" (Task 2). Falta definir el mecanismo (constante de mapeo en el servicio) y qué muestra una fuente no simulada.
- **LOW — Tensión menor entre tareas sobre `schemas/api.py`.** Task 1 dice "sin editar `schemas/api.py`" y Task 3 extrae condicionalmente `PaginaEventosDTO` ahí. Está documentada la condición, pero conviene fijar dónde viven los campos enriquecidos AL FINAL del plan (se moverán otra vez si se resuelve el hallazgo cross-plan del endpoint duplicado).

### Sugerencias

- Añadir un test negativo: con `orden` ausente, la respuesta de `/api/eventos` es byte-idéntica al contrato actual (ya está en Task 3; hacerlo explícito en Task 1 evita regresiones tempranas).
- Nombrar la constante del actor prioritario en el servicio con comentario que cite el catálogo real ("Motocicleta") para prevenir la regresión del nombre.

### Riesgo

**MEDIUM** — la lógica es correcta y verificable, pero tal como está escrito el plan falla en ejecución por el nombre del actor y por el test roto de la app. Con las dos correcciones HIGH aplicadas, el riesgo baja a LOW.

---

## 02-02

### Resumen

El plan de filtros/indicadores es el más riguroso de los tres en manejo de bordes temporales (mes semiabierto probado por ambos lados, noche cruzando medianoche con límites excluidos probados, desempate de franja determinista) y la decisión de indicadores nullable (Test 2: "sin datos ≠ cero") es exactamente la honestidad que el producto exige. Su problema central es que institucionaliza un segundo endpoint de prioridades sin resolver el que 02-01 deja creado.

### Fortalezas

- Test 4 de Task 1 (`02-02-PLAN.md`): "Noche incluye 18:00–23:59 y 00:00–05:59; excluye 06:00 y 17:59" — prueba ambos lados del límite, coherente con el tooltip bloqueado "noche 18–6 h" de `02-UI-SPEC.md` (Tooltips educativos).
- Los indicadores se calculan server-side con los MISMOS filtros que la lista (key_links y Task 2) — la coherencia lista↔resumen de D-02/D-11 queda garantizada por contrato, no por convención.
- Indicadores nullable (`eventos_criticos`, `pet_minimo`, … `| None`): un mes/filtro sin datos devuelve null y no un "0 críticos" engañoso. Alineado con la honestidad de D-12.
- Desempate de franja crítica totalmente determinado (críticos desc → volumen total desc → mañana/tarde/noche): reproducible en test y explicable al funcionario.
- T-02-04 acota el page size a 1000, igual que el contrato existente (`backend/app/routers/eventos.py:49`, `le=1000`).

### Hallazgos

- **HIGH (cross-plan, se materializa aquí) — Dos endpoints de prioridades conviven al terminar la fase.** 02-01 crea `GET /api/eventos?orden=prioridad` con DTO enriquecido inline; 02-02 crea `routers/prioridades.py` con `GET /api/prioridades` + `/api/indicadores` + `/api/periodos`. El research recomienda explícitamente el endpoint NUEVO y "/api/eventos queda intacto" (`02-RESEARCH.md`, Alternatives Considered) — pero ningún plan elimina el modo `orden=prioridad`, revierte los campos inline de `EventoAPIDTO`, migra los tests de `test_api.py` ni re-cablea el frontend de un endpoint al otro (los `key_links` de 02-02 lo implican y las actions no lo dicen). Consecuencias: lógica de cascada duplicada que diverge con el tiempo, dos DTOs con los mismos campos, y tests de 02-01 que congelan el endpoint provisional. Corrección (elegir UNA): (a) 02-01 crea directamente el router nuevo y no toca `/api/eventos`; o (b) 02-02 añade una tarea explícita de migración/remoción del modo `orden=prioridad` con sus tests y el re-cable de `cliente.ts`/`Tablero`.
- **MEDIUM — Forma del DTO de indicadores incompleta.** La action de Task 2 menciona "`franja_critica` y rango horario", pero los must_haves solo hablan de "cuatro indicadores" y "una línea textual". Definir ya la forma exacta (p. ej. `franja_critica: {franja: str, rango: str} | null`) evita que el chip "Franja más crítica: tarde (14–18 h)" (copy bloqueado en UI-SPEC) se arme concatenando en el frontend con formato libre.
- **LOW — Ambigüedad sobre `catalogos.py`.** Task 1 lista `backend/app/routers/catalogos.py` en files y dice "Añadir GET /api/intersecciones y GET /api/actores a filtros activos si aún no se consumen" — esos endpoints ya existen con su shape (`backend/app/routers/catalogos.py:37-46`); el trabajo es 100% frontend (consumirlos en `FiltrosTablero`). Quitar el archivo backend de la lista o aclarar "sin cambios backend".
- **LOW — `func.extract` sobre `fecha_hora` naive.** Correcto y portable (ADR 0001); solo documentar en el test que las fechas de prueba son naive locales Colombia (Supuesto A8) para que el filtro nocturno no se pruebe con UTC.

### Sugerencias

- Test de coherencia lista↔indicadores: con los mismos query params, `total` de la página y la suma de eventos críticos del indicador provienen del mismo WHERE (una aserción simple de mismo-conjunto evita divergencias futuras al añadir filtros).
- El "mes más reciente con datos" debe venir de `/api/periodos` (ya está en key_links); añadir test de que un mes sin eventos pero solicitado explícitamente devuelve página vacía con 200 (patrón ya existente en `test_api.py:96-103`).

### Riesgo

**MEDIUM** — el diseño de filtros/indicadores es correcto; el riesgo está casi todo concentrado en la convivencia de dos endpoints (hallazgo cross-plan). Resuelto eso, LOW.

---

## 02-03

### Resumen

Plan de acabado frontend muy completo: cierre triple del modal con restauración de foco, degradación segura ante localStorage corrupto/denegado, estados vacíos global vs. filtrado con acciones distintas, copy bloqueado tomado literalmente del UI-SPEC, y backstop del nombre largo. El hallazgo principal es de verificación manual del video, no de diseño.

### Fortalezas

- Los textos exactos del plan coinciden verbatim con el Copywriting Contract de `02-UI-SPEC.md`: "Video no disponible para este evento", "CLIP DE DEMOSTRACIÓN", "Cargando eventos…", "Ningún evento coincide con los filtros", "Limpiar filtros", "Ir a administración", "DATOS SIMULADOS", "Entendido", fuente institucional — cero desviaciones de copy.
- Test 2 de Task 1 cubre los TRES mecanismos de cierre (Esc / ✕ / backdrop) + foco devuelto al activador: la interacción más propensa a romperse en accesibilidad está blindada por prueba.
- T-02-05 trata `cp:intersecciones-fijadas` como dato no confiable (validar array de IDs, atrapar parse/Storage errors, sin valor de autorización) — correcto y proporcional.
- La distinción de estados (BD vacía con enlace a /admin vs. filtro sin resultados con "Limpiar filtros" vs. error con "Reintentar") coincide con las dos situaciones de vacío que el UI-SPEC declara cubiertas.
- El `<human-check>` de verificación complementa (no reemplaza) las pruebas automáticas para lo visual — correcto para jerarquía de PET, modal sin scroll y nombre largo.

### Hallazgos

- **MEDIUM — Reproducibilidad real de los clips en el navegador objetivo.** Los clips en disco son `.ogv` (Theora) y `.webm` (`backend/app/services/generador.py:94-97`; `backend/static/clips/*.ogv`); el research ya lo flagió ("Safari no reproduce Theora"). Los tests jsdom solo pueden afirmar la presencia del `<video>`, no la reproducción. El `<human-check>` de Task 2/verificación final debería nombrar explícitamente el navegador de la demo (Chrome reproduce .ogv; Safari NO) y, si Safari está en el público de la demo, decidir si se transcodifica o se prioriza .webm — decisión barata hoy, incómoda en la demo de aprobación.
- **LOW — `formato.ts` aparece en la action de Task 1 pero en `files` de Task 2.** `formatoPet`/`formatoFechaHora`/`bandaDe` se centralizan en Task 1 (`frontend/src/utils/formato.ts`) pero el archivo solo se lista en Task 2. Moverlo a Task 1 evita fricción del ejecutor.
- **LOW — Color de estrella vs. token ámbar.** El tema actual define `--cp-amber: #b9791a` (`frontend/src/index.css:11`) y el UI-SPEC reasigna ese valor a "Fijar (estrella activa)" mientras el alto de severidad pasa a `#C2571A`. Task 2 declara la nueva paleta correctamente; conviene dejar el token viejo renombrado (p. ej. `--cp-fijar`) para que el nombre "amber" no arrastre el color de severidad equivocado.
- **LOW — Traceabilidad VIDEO-02.** El requisito dice "CLIP DE DEMOSTRACIÓN — no corresponde al evento real" (`.planning/REQUIREMENTS.md`, VIDEO-02) y el UI-SPEC bloquea solo "CLIP DE DEMOSTRACIÓN". El UI-SPEC gobierna (aprobado con la usuaria), pero la SUMMARY del plan debería registrar la delta para que la trazabilidad de requisitos no parezca un olvido.

### Sugerencias

- En el test de storage corrupto, cubrir ambas claves (`cp:intersecciones-fijadas` Y `cp:coach-visto`) con JSON malformado y con `localStorage` que lanza — la degradación sin excepción es criterio de aceptación explícito.
- El manual (Task 3) debería documentar también el comportamiento de PET > 5 s una vez se decida la banda (ver hallazgo cross-plan), porque el funcionario lo verá en la tabla.

### Riesgo

**LOW-MEDIUM** — el diseño es fiel al contrato visual aprobado; el único riesgo material es el de reproducción de video en el navegador de la demo, que es una decisión, no un defecto.

---

## Comparación cross-plan y consenso

| Tema | 02-01 | 02-02 | 02-03 | Veredicto |
|------|-------|-------|-------|-----------|
| Endpoint de prioridades | crea `orden=prioridad` en `/api/eventos` | crea `/api/prioridades` nuevo | consume el que exista | **CONTRADICCIÓN** — resolver antes de ejecutar (HIGH) |
| Nombre del actor prioritario | "Motociclista" | "eventos_con_motociclista" (mismo riesgo) | copy UI "motociclista" (OK) | catálogo real = "Motocicleta" — corregir lookup (HIGH) |
| Cascada en backend, orden total con id | ✓ | ✓ (conserva) | n/a | consenso, alineado con decisión de stack |
| Bandas fijas 1/3/5 server-side | ✓ calcula | ✓ reutiliza | ✓ solo pinta | consenso; falta definir PET > 5 s (MEDIUM) |
| Copy bloqueado UI-SPEC | ✓ | ✓ | ✓ verbatim | consenso |
| Cero paquetes nuevos | ✓ | ✓ | ✓ (solo Google Fonts links) | consenso con research y threat models |

**Hallazgo transversal adicional — MEDIUM: PET > 5 s no tiene banda definida.** Las bandas cubren `<1`, `1–<3`, `3–5` (02-01 Task 2; UI-SPEC Severidad). El generador produce PET ~ lognormal(sigma 0.6, media = TTC del actor) sin clamp superior (`backend/app/services/generador.py:43-46`): con media ≈ 2,7 s, P(PET > 5) ≈ 9% — uno de cada ~10 eventos quedará sin banda. Decidir ahora: moderado abierto hacia arriba (`>=3`) o cuarta banda "bajo"; ajustar el tooltip "Moderado: 3 a 5 s" del UI-SPEC en consecuencia. El test de bordes 1/3/5 de 02-01 debe incluir un caso > 5.

**Hallazgo transversal — LOW: el bloque "Artifacts this phase produces" está copiado íntegro en los tres planes** (lista el router `prioridades.py`, `IndicadoresDTO`, `CoachMark` y el manual en 02-01, cuyas tareas no los producen). Riesgo de confusión del ejecutor; recortar por plan.

## Evaluación de riesgo global

**MEDIUM** — Los planes están excepcionalmente bien anclados al código real (versiones de `frontend/package.json` y `backend/pyproject.toml`, fixtures de `backend/tests/`, índice `ix_evento_actor_principal_pet` de `backend/app/models/evento.py:16-19`, montaje `/media` de `backend/app/main.py`, ausencia de fuentes en `frontend/index.html`: todo verificado y correcto). Los tres riesgos accionables antes de ejecutar son:

1. **Resolver la contradicción de endpoints** entre 02-01 y 02-02 (recomendado: 02-01 crea directamente `routers/prioridades.py` según el research, dejando `/api/eventos` intacto).
2. **Corregir el nombre del actor prioritario** a "Motocicleta" con fallo ruidoso si el catálogo no lo trae.
3. **Añadir `frontend/src/App.test.tsx`** a 02-01 Task 3.

Con esas tres correcciones incorporadas vía `/gsd-plan-phase --reviews`, la fase queda en riesgo LOW para ejecución.

---

# Round 2 — @working-tree-round-2 (revisión post-replan; sin CLIs externos disponibles, revisión propia source-grounded)

**Contexto:** tras el replan `--reviews` (Round 1 incorporada + 3 iteraciones de gsd-plan-checker → VERIFICATION PASSED), esta ronda re-revisa los 3 planes revisados buscando regresiones y hallazgos nuevos. Cobertura: 3/3 (`02-01`, `02-02`, `02-03`).

## Regresiones de la Round 1

**Ninguna detectada.** Verificado: `/api/eventos` intacto con guardia (02-01 Task 3); "Motocicleta" con fallo ruidoso (02-01 Task 1); `App.test.tsx` en files y aserción actualizada; banda moderado abierta coherente entre 02-01 (cálculo), 02-03 (tooltip/manual) y la enmienda datada de `02-UI-SPEC.md`; ledgers append-only respetados; `Tablero.tsx` montado en 02-02 Task 2 con `bandaDe` como mapeador puro en 02-03.

## Hallazgos Round 2 (todos incorporados inmediatamente)

| # | Severidad | Hallazgo | Evidencia | Incorporación |
|---|-----------|----------|-----------|---------------|
| R2-1 | LOW | Excepción de dominio sin nombre ni política HTTP | `02-01-PLAN.md` Task 1 decía "excepción de dominio" genérica; el patrón del proyecto nombra sus excepciones (`FuenteYaCargada(ValueError)`, `backend/app/services/ingesta.py:23-24`) | 02-01 Task 1: `ActorPrioritarioAusente(ValueError)` con docstring; el router NO la captura — 500 ruidoso intencional para fallo de integridad de catálogo |
| R2-2 | LOW | Semántica del periodo None no definida para la recurrencia | `02-01-PLAN.md` Task 1: `prioridades(anio=None, mes=None, ...)` — la subconsulta de recurrencia necesita ventana; sin mes queda ambigua | 02-01 Task 1: sin anio/mes la ventana cubre todos los eventos, documentado en docstring; la UI siempre envía mes (D-09) |
| R2-3 | LOW-MEDIUM | Ubicación del selector de mes ambigua | `02-02-PLAN.md` Task 1 creaba el selector "en FiltrosTablero" y Task 2 montaba FiltrosTablero "arriba de la lista" — pero `02-UI-SPEC.md` Screen Contract paso 2 ubica el selector en el ENCABEZADO (arriba a la derecha junto al título) y los filtros grandes en el paso 5 | 02-02 Task 1/Task 2: selector de mes montado en el encabezado; fila de filtros solo intersección/actor/franja |
| R2-4 | LOW | Tokens de fondo de pills sin declarar tras el rename | `02-03-PLAN.md` Task 2 renombraba `--cp-amber` pero dejaba `--cp-amber-fondo` (#faf1e2, `frontend/src/index.css:12`) huérfano; la UI-SPEC pide pill Alto `#FBEEE2` y Moderado `#FAF3D9` | 02-03 Task 2: `--cp-alto-fondo` (#FBEEE2) + `--cp-moderado-fondo` (#FAF3D9); fondo del token viejo reasignado |

## Evaluación de riesgo Round 2

**LOW** — los planes heredan la verificación del checker (3 iteraciones, 0 blockers/0 warnings) y esta ronda solo añadió precisión de bajo riesgo. Listos para `/gsd-execute-phase 2`.
