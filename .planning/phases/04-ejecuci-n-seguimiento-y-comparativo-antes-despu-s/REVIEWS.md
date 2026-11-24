# Reviews — Phase 04: Ejecución, seguimiento y comparativo antes/después

**Date:** 2026-11-23
**Mode:** Revisión inline (sin CLIs externos — solicitud explícita del usuario: "realiza la revisión tú")
**Reviewer:** GitHub Copilot (GLM-5.3) — revisión source-grounded contra el código real de Fases 1–3
**Plans reviewed:** 4/4 (`04-01`, `04-02`, `04-03`, `04-04` — cobertura completa)
**Method:** Verificación de cada claim contra los archivos reales del repo (models, services, routers, tests, frontend). Hallazgos con evidencia `path:line`.

**Veredicto global:** los 4 planes son coherentes entre sí, cubren EXEC-01..03 y COMP-01..03 y respetan las decisiones D-01..D-20. Hay **1 hallazgo HIGH** (payload `estado: "decidida"` que el backend de 04-01 pasará a rechazar — el plan 04-03 no lo corrige explícitamente) y **1 hallazgo MEDIUM-alto** (columna `banda` NOT NULL que rompe 8 fixtures de prueba existentes fuera del alcance declarado de 04-02). Ambos se corrigen barato a nivel de plan y son caros/peligrosos a nivel de ejecución.

---

## Reviewer: copilot-inline

### 04-01

**Summary:** Plan sólido que construye la máquina de estados completa del caso (en_curso → seguimiento → cerrada, re-intervención por versiones) con contratos verificables, cerradura compartida y un checkpoint de legitimidad para la única dependencia nueva. Los must_haves son trazables a EXEC-01/02/03 y a D-01..D-11. Los hallazgos son de especificación incompleta en bordes (versiones históricas, matriz de vencida), no de diseño.

**Strengths**
- Enum y etiquetas ya existen y el plan no los duplica: `backend/app/models/decision.py:29` (`ESTADOS_DECISION` con los 5 valores) y `:33-39` (`ETIQUETAS_ESTADO` servidas por el backend) — coherente con el claim del RESEARCH.
- Prohibiciones canon bien elegidas: path traversal por `archivo.filename` (T-04-01), "vencida" jamás almacenada (verificado que el comentario ya lo anticipa en `backend/app/models/decision.py:26-27`), cerradura compartida reutilizada de `backend/app/services/ingesta.py:35`.
- La enmienda D-05 (nacimiento `en_curso`) es coherente con D-05 del 04-CONTEXT ("Decidida → En curso apenas queda registrada") y el plan asume el costo real: actualizar asserts de `tests/test_decisiones.py` (incluido en `files_modified`).
- `files_modified` incluye `schemas/decisiones.py` y `routers/detalle_evento.py` — el detalle con evidencia queda dentro del contrato de una sola fase.

**Concerns**
- **MEDIUM — Comportamiento no especificado cuando `decision_id` es una versión histórica.** `POST /api/decisiones/{decision_id}/ejecucion` y `/cierre` reciben un id de fila; `ServicioDecisiones.decision_vigente` (`backend/app/services/decisiones.py:67`) resuelve por `evento_id`, no por id de fila. El plan dice "localiza la decisión y su VIGENTE" pero no define qué pasa si el id pertenece a v1 cuando existe v2: ¿opera sobre la vigente, responde 409, 404? Un ejecutor puede implementar cualquiera de las tres.
- **MEDIUM — `es_vencida` sin matriz estado×cómputo puede contar "anulada" como vencida.** La fórmula D-09 ("fecha objetivo pasada + sin ejecución registrada") aplicada literalmente a la fila vigente marca como vencida una decisión **anulada** con `fecha_objetivo` pasada (no tiene ejecución). Los KPIs y el filtro `solo_vencidos` de `GET /api/seguimiento` mostrarían un vencido inexistente. Falta la especificación: `es_vencida` solo aplica a estados `("decidida", "en_curso")`.
- **LOW — D-06 ("no juez y parte") no se fuerza server-side.** `cerrar_caso` valida existencia de `cerrada_por_id` pero no que sea distinta del responsable de la ejecución. Coherente con ADR-0002 (es separación de flujo), pero el guard es una línea y eliminaría la dependencia de que la UI lo exija.
- **LOW — Mecanismo de redirección de `evidencias_dir` a tmp_path no especificado.** `backend/app/config.py:52` usa `get_settings()` con `@lru_cache` (`config.py:57-59`); el patrón `clips_dir` no tiene precedente de redirección en pruebas (`backend/tests/test_tracer.py:86` solo lo lee). El plan debe indicar el mecanismo (monkeypatch del atributo o env var + `cache_clear` en conftest).
- **LOW — Ambigüedad de código de estado del cierre.** La prueba (a) de Task 3 dice "200/201" — fijar uno (sugerido: 200, es una actualización de la fila vigente).

**Suggestions**
- Añadir al action de Task 2/3: "si `decision_id` no es la fila vigente del evento → 409 operable ('Solo la decisión vigente acepta ejecución/cierre')" + prueba correspondiente.
- Especificar en Task 2 la matriz de `es_vencida`: true solo para `decidida`/`en_curso` con `fecha_objetivo < hoy` y sin ejecución; false para `seguimiento`/`cerrada`/`anulada`.
- Añadir el guard server-side D-06 (`cerrada_por_id == ejecucion.responsable_id → 409`) o documentar explícitamente su omisión como decisión.

**Risk Assessment:** MEDIUM — el diseño es correcto; los dos MEDIUM son huecos de especificación que un ejecutor puede resolver mal sin que las pruebas lo detecten (la matriz de vencida sí tendría prueba si se especifica).

### 04-02

**Summary:** El plan resuelve bien la tensión congelar/recalcular (D-18) y la honestidad de la ventana parcial (D-13). Sin embargo, la columna `banda` NOT NULL **rompe 8 fixtures de prueba existentes que insertan `EventoNearness` directamente** y esas suites no están en `files_modified` — el claim de regresión "sin tocar sus llamadas" es incorrecto para los fixtures.

**Strengths**
- Diseño D-18 correcto y bien delimitado: congelada para trazabilidad, recálculo con `banda_de(pet, *leer_parametros(session))` para la misma vara en ambas ventanas; el PET nunca se reescribe.
- Ventanas semiabiertas con normalización date→datetime (Pitfall 7) — coherente con `rango_mes` de `backend/app/services/priorizacion.py`.
- La migración `create_all`-no-añade-columnas está enfrentada con la ruta honesta (reset de SQLite documentado en el manual), apropiada para el piloto.
- Decisión documentada sobre la pregunta abierta 2 (recurrencia por banda congelada) — coherencia tablero↔ranking.

**Concerns**
- **HIGH — Columna `banda` NOT NULL sin default rompe fixtures existentes fuera del alcance del plan.** El modelo actual no tiene la columna (`backend/app/models/evento.py:23-56`) y "misma mecánica que `es_simulado`" no aplica: `es_simulado` tiene default ORM (`evento.py:37` `default=True`), mientras que la banda se calcula en `_persistir_fuente` (servicio de ingesta). Los inserts directos de prueba fallarán con IntegrityError:
  - `backend/tests/test_priorizacion.py:49` y `:317` (`_insertar_evento`)
  - `backend/tests/test_decisiones.py:78` y `:287`
  - `backend/tests/test_ingesta.py:36`
  - `backend/tests/test_recomendaciones.py:261`, `:389`, `:420`
  
  `files_modified` de 04-02 solo incluye `test_ingesta.py` (por los casos demo) — **no** `test_priorizacion.py`, `test_decisiones.py` ni `test_recomendaciones.py`. El claim "los tests de Fase 2 siguen verdes sin tocar sus llamadas" es cierto para las llamadas a `banda_de` pero falso para los fixtures. La regresión (f) del Task 2 lo detectará en ejecución, pero el plan declara un alcance menor al real.
- **MEDIUM — Tablero leyendo la banda congelada: fixtures sin banda producen `None`.** Si se resuelve el punto anterior haciendo la columna nullable, los DTOs del tablero que pasan a leer la columna congelada mostrarían banda vacía para los eventos de prueba. La solución debe ser una sola: o default ORM explícito o fixtures actualizados — el plan debe elegir y decirlo.
- **LOW — Duplicación latente de umbrales.** Tras el refactor, `PET_CRITICO_SEGUNDOS = 1.0` (`backend/app/services/priorizacion.py:41`) queda como "valor del seed por defecto" y los defaults de `banda_de` son 1.0/3.0: dos fuentes del mismo número. Fijar una sola (el seed lee de las constantes de `banda_de`, o viceversa).
- **LOW — Eventos del escenario demo.** Task 3 permite "ajustar los eventos artesanales del sembrado": especificar que esos eventos nacen `es_simulado=True` y que la idempotencia por marca determinista cubre también los eventos sembrados (no solo ejecuciones/evidencias).

**Suggestions**
- Añadir a `files_modified` de 04-02: `backend/tests/test_priorizacion.py`, `backend/tests/test_decisiones.py`, `backend/tests/test_recomendaciones.py`, y al action de Task 2: "actualizar los 8 inserts directos para setear `banda=banda_de(pet_segundos)`" — o bien declarar un default ORM explícito y documentar por qué es seguro.
- Unificar la fuente de los umbrales por defecto (una sola constante módulo).

**Risk Assessment:** MEDIUM — el hallazgo HIGH es de alcance/plan, no de diseño: TDD lo hará estallar temprano en ejecución, pero el plan debe reflejar el costo real para no romper la estimación ni sorprender al ejecutor con archivos que "no le tocaban".

### 04-03

**Summary:** Excelente fidelidad a los sketches 007/008 y a las reglas de copy/accesibilidad, con el mejor manejo de fallos del flujo (WR-03: el formulario sobrevive al error). Pero tiene **un hueco de integración HIGH con 04-01**: el cuerpo del POST de decisión sigue enviando `estado: "decidida"`, que el backend de 04-01 pasa a rechazar con 422 — y el plan solo corrige la pill, no el payload.

**Strengths**
- Contrato C-2 respetado al pie de la letra: KPIs, etiquetas, `es_vencida`/`dias_vencido` y conteos llegan servidos; el cliente solo mapea (verificado que `ESTADOS_DECISION_FILTRO` hoy solo trae decidida/anulada en `frontend/src/api/cliente.ts:309-312` y que el tipo `EstadoDecision` ya incluye los 5 valores en `:221` — no hace falta cambio de tipo).
- WR-03/Pitfall 8 como regla bloqueada con prueba (nota y chips sobreviven al fallo del POST) — el detalle que más duele en campo.
- Sin dependencias nuevas (dropzone propia accesible por teclado) y foco visible/aria-pressed especificados por componente.
- La renumeración de threat IDs entre planes (T-04-04 → T-04-11) está resuelta con notas explícitas.

**Concerns**
- **HIGH — El payload del registro de decisión no se actualiza y el backend lo rechazará.** `backend/app/schemas/decisiones.py:31` hoy tiene `estado: EstadoDecision = "decidida"`; 04-01 Task 3 (punto 4) cambia el default a `en_curso` **y añade un validador que rechaza crear filas con "decidida" (422)**. El front envía explícitamente `estado: "decidida"` en el POST (`frontend/src/pages/Evento.tsx:147`). El plan 04-03 Task 3 punto 2 solo cubre la **pill** ("● En curso al registrar", reemplazando `frontend/src/components/FormularioDecision.tsx:137`), no el **cuerpo del POST**. Consecuencia: con el backend de 04-01 y el front de 04-03 sin ese sub-item, **el registro de decisiones queda roto de punta a punta** y las pruebas de componente NO lo detectan (los stubs de `Evento.test.tsx` no validan la semántica del body).
- **LOW — La pestaña "Decidida" quedará vacía en una demo fresca.** Con el nacimiento `en_curso`, ninguna fila nueva será "decidida" (solo históricas; en BD reseteada, ninguna). No es bug — es fiel al sketch — pero conviene que el empty state de esa pestaña esté cubierto por el copy genérico de filtro.

**Suggestions**
- Añadir a 04-03 Task 3 un sub-item explícito: "actualizar el cuerpo del POST en `Evento.tsx` (y cualquier otro punto que registre decisión): omitir `estado` (el backend nace `en_curso`) o enviar `estado: "en_curso"`", más un assert en `Evento.test.tsx` de que el body del POST **no** lleva `"decidida"`.
- Alternativa a valorar en 04-01 (si se prefiere tolerancia): mapear `"decidida"` → `"en_curso"` en el servicio en lugar de rechazarla — pero el plan ya eligió rechazar; entonces el fix del payload es obligatorio, no opcional.

**Risk Assessment:** HIGH mientras no se corrija — es exactamente el tipo de rotura silenciosa entre planes de waves distintas que la revisión debe cazar: el backend nuevo + front nuevo + suites verdes + producto inservible.

### 04-04

**Summary:** Plan de cierre bien construido: el checkpoint S-09 materializa D-15 (la usuaria confirma la ubicación — nada se adopta en silencio), el componente props-only permite las tres opciones sin rediseño, y las prohibiciones de sketch 009 (sin gráficos, sin configurador en la pantalla, teal solo con mejora real) están bien blindadas.

**Strengths**
- El checkpoint de decisión (Task 1) con opciones, pros/cons y recomendación es exactamente lo que D-15 exige; el modelo y la API no dependen de la elección.
- Honestidad de datos bien especificada: aviso D-13 con días restantes, datos parciales visibles, notas al pie siempre presentes, tendencia en neutro (nunca color de severidad).
- El teal condicionado a mejora real ("el teal jamás comunica algo que no ocurrió") con prueba que afirma la ausencia de la clase — excepción de sketch bloqueada y verificable.
- Cierre de fase con build de producción + suites completas de front y back — listo para UAT.

**Concerns**
- **LOW — Query param `interseccion_id` de la entrada contextual sin validación especificada.** Si llega un id de intersección sin ejecuciones (p. ej. enlace viejo tras un reset), el GET de detalle responde 404; el plan no dice si la página muestra el error operable o cae al empty state. Una línea de especificación lo resuelve.
- **LOW — Dependencia de `04-02-SUMMARY.md` en `read_first`.** Correcto dado el orden de waves (04-04 es wave 3), pero si el SUMMARY de 04-02 no registra los mensajes 422 reales, la sección de admin mostrará textos inventados. Ya está en la verificación de 04-02; solo señalarlo como contrato de entrada.

**Suggestions**
- Especificar el manejo del 404 del detalle cuando el `interseccion_id` contextual no tiene intervenciones: tratarlo como empty state con el copy bloqueado, no como error de red.

**Risk Assessment:** LOW — plan maduro, con el único checkpoint humano donde corresponde y sin dependencias nuevas.

---

### Cross-plan findings

1. **HIGH — Integración 04-01 ↔ 04-03 (payload `estado`).** Descrito en 04-03: `Evento.tsx:147` envía `"decidida"`, 04-01 lo rechaza desde la enmienda D-05. Corrección: sub-item explícito + assert en 04-03 (o relajación en 04-01). Es el único hallazgo que rompe un flujo completo sin que las suites lo detecten.
2. **MEDIUM — Alcance real de la columna `banda` (04-02) excede `files_modified`.** 4 suites de prueba necesitan fixture updates que el plan no declara (detalle en 04-02).
3. **Nota — Ventana transitoria entre waves.** Tras ejecutar 04-01 (wave 1) y antes de 04-03 (wave 2), el front actual queda roto para el registro de decisiones (422). Aceptable en desarrollo, pero conviene ejecutar 04-03 inmediatamente después de 04-01 si se va a demostrar algo entre waves.
4. **Nota — Cobertura de requisitos completa.** EXEC-01/02/03 ← 04-01 + 04-03; COMP-01/02/03 ← 04-02 + 04-04; los 3 success criteria del goal de la fase en ROADMAP quedan cubiertos; nada del Out of Scope (login/roles, exportación) se cuela.
5. **Nota — Coherencia institucional.** Los 4 planes mantienen la denominación "Plataforma central CGM Cali y analítica de tráfico" y las prohibiciones (Vialyzer/KPI) con grep de verificación — sin observaciones.

### Consensus & overall risk

**Riesgo global de la fase: MEDIUM** — diseño y decisiones sólidos, trazables a D-01..D-20 y a los requisitos; los dos hallazgos principales son de **especificación entre planes**, no de arquitectura, y se corrigen con ediciones menores a 04-02 y 04-03 antes de ejecutar. Recomendación: incorporar estos hallazgos vía `/gsd-plan-phase 4 --reviews` (o editar los planes directamente) **antes** de arrancar la ejecución de la fase.
