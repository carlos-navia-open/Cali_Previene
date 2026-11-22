---
phase: 02-motor-de-priorizaci-n-y-tablero
verified: 2026-11-21T05:00:00Z
status: passed
score: 13/14 must-haves verified
covered_files: [".planning/phases/02-motor-de-priorizaci-n-y-tablero/02-01-PLAN.md", ".planning/phases/02-motor-de-priorizaci-n-y-tablero/02-01-SUMMARY.md", ".planning/phases/02-motor-de-priorizaci-n-y-tablero/02-02-PLAN.md", ".planning/phases/02-motor-de-priorizaci-n-y-tablero/02-02-SUMMARY.md", ".planning/phases/02-motor-de-priorizaci-n-y-tablero/02-03-PLAN.md", ".planning/phases/02-motor-de-priorizaci-n-y-tablero/02-03-SUMMARY.md", ".planning/phases/02-motor-de-priorizaci-n-y-tablero/02-04-PLAN.md", ".planning/phases/02-motor-de-priorizaci-n-y-tablero/02-04-SUMMARY.md", "backend/app/main.py", "backend/app/routers/prioridades.py", "backend/app/schemas/api.py", "backend/app/services/priorizacion.py", "backend/tests/test_api.py", "backend/tests/test_priorizacion.py", "docs/manuales/consulta.md", "frontend/index.html", "frontend/package.json", "frontend/src/App.test.tsx", "frontend/src/App.tsx", "frontend/src/api/cliente.ts", "frontend/src/components/CoachMark.tsx", "frontend/src/components/FiltrosTablero.tsx", "frontend/src/components/IndicadoresMes.tsx", "frontend/src/components/PanelExplicacion.tsx", "frontend/src/components/TablaPrioridades.tsx", "frontend/src/index.css", "frontend/src/pages/Tablero.test.tsx", "frontend/src/pages/Tablero.tsx", "frontend/src/utils/formato.ts", "frontend/src/utils/preferencias.ts", "frontend/tsconfig.json"]
covered_digest: "v4:sha256:143cd45fdd0975bf3e4b24e7a58a91120974ad118b8757095a0f851f988f8be7"
behavior_unverified: 1
overrides_applied: 0
re_verification:
  previous_status: human_needed
  previous_score: 8/9
  gaps_closed:
    - "G-02-16 (UAT): panel de explicación rediseñado — video centrado arriba, texto debajo en UNA columna, sin Fuente/Limitaciones por evento (aviso único al pie), criterio corto 'Prioritario: {actor} · PET {pet} s', recurrencia numérica"
    - "G-02-18 (UAT): max-height: 92vh implementado en .cp-panel y .cp-panel-contenido con overflow-y de seguridad — el modal deja de crecer sin límite"
  gaps_remaining: []
  regressions: []
advisory:
  - finding: "WR-01 (code review, open): docs/manuales/consulta.md:79-81 ejemplifica la mini-frase en el formato largo pre-enmienda ('… · 12 crítico(s) en la intersección · octubre 2026'), contradiciendo el criterio corto que sirve el backend y que el propio manual documenta en su sección del panel"
    category: other
    reason: "Incoherencia documental de una sola cadena de ejemplo; la UI y el backend son consistentes entre sí y el manual describe correctamente dónde está cada cosa. No falla ninguna must-have: el artefacto del manual exigía actualizar la descripción del panel y del aviso de página (hecho). Queda open para triage del usuario."
    evidence_status: "none provided"
  - finding: "WR-02 (code review, open): 'Reintentar' del estado de error recarga lista/indicadores pero no repara un fallo de catálogos; en ese caso compuesto el tablero queda consultando sin mes (contradice D-09) sin reparación desde la UI"
    category: other
    reason: "Degradación de un caso de borde de error (fallo de catálogos + reintento); el must-have D-08 (estados diferenciados con copy y acción 'Reintentar') sí se cumple. Baja escala operativa según 02-REVIEW-DISPOSITION. Queda open para triage del usuario."
    evidence_status: "none provided"
behavior_unverified_items:
  - truth: "Un usuario nuevo identifica la prioridad principal sin ayuda y explica por qué es prioritaria (SC-3 del roadmap, PRIOR-04)"
    test: "Sesión con un funcionario nuevo (o juicio de Melissa): abrir el tablero, pedir que señale el evento que atendería primero y que verbalice el motivo"
    expected: "Identifica la fila #1 sin ayuda y explica el porqué con la mini-frase de criterio, la pill de severidad y/o el panel de explicación, sin recurrir al manual"
    why_human: "La usabilidad ('sin ayuda') es un juicio humano sobre el flujo completo; las pruebas automatizadas prueban que los componentes están presentes y cableados, no que un usuario nuevo los entienda"
human_verification:
  - test: "Re-test visual en navegador real (escritorio + viewport móvil) del panel rediseñado — cierra los tests 16 y 18 del UAT: video CENTRADO ARRIBA con texto debajo en una columna, el espacio bajo el video ya no se ve desperdiciado, el modal completo cabe SIN scroll (max-height 92vh) en escritorio y móvil, recurrencia como número y aviso único de fuente/limitaciones al pie del tablero"
    expected: "La usuaria confirma que el rediseño resuelve lo reportado en G-02-16 y G-02-18; el contenido reducido cabe sin barra de scroll en los viewports de la demo"
    why_human: "La altura renderizada, el centrado del video y la ausencia de scroll son layout real del navegador; la red de seguridad CSS y jsdom no calculan dimensiones"
  - test: "Sesión de usuario nuevo para SC-3/PRIOR-04: identificar la prioridad principal sin ayuda y explicar por qué"
    expected: "El funcionario nuevo señala el evento #1 y verbaliza el criterio (motociclista primero, PET menor, recurrencia) usando la interfaz sola"
    why_human: "Usabilidad y comprensión son juicio humano; los tests prueban presencia y cableado, no comprensión"
  - test: "Reproducibilidad del video de vista previa en el navegador de la demo (los clips son .ogv/Theora)"
    expected: "El clip se reproduce en el navegador usado en la demo (Chrome/Edge/Firefox sí; Safari NO reproduce Theora — decisión abierta registrada en el ledger de 02-03)"
    why_human: "Depende del navegador y del equipo de la demo; la decisión de transcodificar o no queda abierta y requiere humano"
---

# Phase 2: Motor de priorización y tablero — Informe de Verificación (re-run tras gap closure 02-04)

**Phase Goal:** As a funcionario de la Secretaría de Movilidad, I want to ver el tablero con el top de eventos priorizados por la regla cascada, con su explicación, filtros y fijar intersecciones, so that puedo decidir qué casi-accidente atender primero y entender por qué.
**Verified:** 2026-11-21T05:00:00Z
**Status:** human_needed
**Re-verification:** Sí — tras el cierre de brechas G-02-16/G-02-18 (02-04-PLAN)
**Modo:** MVP (user story válida)

## Cobertura del Flujo de Usuario (MVP)

| Paso de la user story | Esperado | Evidencia en el código | Estado |
| --------------------- | -------- | ---------------------- | ------ |
| Ver el tablero con el top de eventos priorizados por la regla cascada | La ruta `/` muestra UNA lista única ordenada por la cascada calculada en el backend: "Motocicleta" primero, PET ascendente, recurrencia crítica desc, id asc | `backend/app/services/priorizacion.py` (`prioridades()` con `order_by` de 4 claves; subconsulta correlacionada `_recurrencia_critica`; `ActorPrioritarioAusente` sin fallback silencioso); `backend/app/routers/prioridades.py` (GET /api/prioridades); `frontend/src/App.tsx:30` (ruta `/` → Tablero); tests `test_actor_prioritario_va_primero_aun_con_pet_mayor` (PET 3,80 antes que 1,40), `test_orden_total_pet_ascendente_y_desempates`, `test_rank_1_based_y_paginacion_estable_sin_solapamiento` — todos en la suite 54 passed | ✓ CUBIERTO |
| Con su explicación | Cada fila lleva criterio llano "Prioritario: {actor} · PET {pet} s", periodo, recurrencia y marca DATOS SIMULADOS por evento (D-12); fuente y limitaciones se leen UNA vez al pie del tablero (D-13 enmendado) | `_dto()` en `priorizacion.py:417` construye el criterio corto server-side; `PanelExplicacion.tsx` (modal centrado, video arriba, dl sin Fuente/Limitaciones, pill DATOS SIMULADOS); `TablaPrioridades.tsx` pinta `p.criterio` sin transformarlo; `Tablero.tsx:409` aviso-fuente SIEMPRE renderizado con el literal EXACTO; tests backend de igualdad exacta (líneas 285 y 308) y tests UI (líneas 451-469) | ✓ CUBIERTO |
| Con filtros | Filtros de mes (selector destacado en el encabezado), intersección, actor y franja; la cascada se conserva dentro del resultado filtrado; indicadores con los MISMOS filtros | `FiltrosTablero.tsx` (3 selects siempre visibles) + selector de mes en `Tablero.tsx` (encabezado, D-09); `_aplicar_filtros` compartido por lista/conteo/indicadores; franja noche cruza medianoche con `func.extract('hour')`; tests `test_filtros_interseccion_y_actor_preservan_cascada`, `test_franja_noche_cruza_medianoche_con_limites_excluidos`, `test_rango_mensual_incluye_inicio_y_excluye_mes_siguiente`, `test_indicadores_respetan_los_mismos_filtros_de_la_lista`, `lista e indicadores se piden con los MISMOS filtros (Pitfall 8)` | ✓ CUBIERTO |
| Fijar intersecciones | Fijar = filtrar por esa intersección (D-17); persiste en localStorage entre visitas (D-18); degradación silenciosa | `preferencias.ts` (claves `cp:intersecciones-fijadas` / `cp:coach-visto` con try/catch + validación de shape); `Tablero.tsx` `alternarFijado` (fijar acota la consulta); `TablaPrioridades.tsx` estrella ☆/★ con aria-pressed; tests `fijar intersección persiste IDs y limita la consulta (D-17/D-18, Test 4)`, `fijación previa se restaura entre visitas`, `storage corrupto o denegado degrada sin excepción en AMBAS claves` | ✓ CUBIERTO |
| so that: decidir qué casi-accidente atender primero y entender por qué | El funcionario reconoce el orden, ve el porqué por fila y puede abrir la explicación completa con vista previa de video o aviso | Indicadores del mes (4 tarjetas + chip de franja crítica, D-11/D-16, medidas nullable); coach-mark de primera visita; tooltips educativos; panel con video + marca CLIP DE DEMOSTRACIÓN o aviso exacto D-07. La comprensión real por un usuario nuevo es juicio humano → verificado a humano (SC-3) | ⚠️ PARCIAL — código completo; comprensión de usuario nuevo requiere humano |

## Logro del Objetivo

### Verdades Observables

Must-haves fusionados: los 3 Success Criteria del ROADMAP (contrato no negociable) + las verdades de los 4 PLANs (02-01..02-04), deduplicados. Las filas 1-9 son la regresión de la verificación anterior (todas siguen en verde); las filas 10-13 son las verdades nuevas del cierre de brechas 02-04, verificadas a fondo (existencia, sustancia, cableado y prueba).

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | **[SC-1]** El orden del tablero es motociclista primero, luego PET ascendente, con recurrencia como desempate — verificable con datos de prueba | ✓ VERIFIED | `priorizacion.py:214-222` (`order_by` es_prioritario → PET asc → recurrencia desc → id asc); `test_actor_prioritario_va_primero_aun_con_pet_mayor` (3,80 s antes que 1,40 s, y afirma `es_actor_prioritario=False` en el segundo — el caso prioritario quedó ACTIVO); `test_orden_total_pet_ascendente_y_desempates`; `test_rank_1_based_y_paginacion_estable_sin_solapamiento`; actor resuelto por nombre EXACTO "Motocicleta" con `ActorPrioritarioAusente` ruidoso (`test_actor_prioritario_ausente_lanza_excepcion_de_dominio`) |
| 2 | **[SC-2]** Cada prioridad muestra fuente, periodo, criterio, nivel de confianza y limitaciones | ✓ VERIFIED | `PrioridadDTO` expone fuente/periodo/criterio/limitaciones/es_simulado. Nota D-12/D-13 ENMENDADA (2026-11-20, G-02-16, registrada en 02-CONTEXT.md:42 y 02-UI-SPEC.md:224): el "nivel de confianza" NO se calcula — se materializa como el mensaje "DATOS SIMULADOS" por evento; fuente y limitaciones se muestran UNA vez al pie del tablero (verdad 11). Tests `test_prioridad_simulada_expone_fuente_periodo_y_criterio` y `test_evento_no_simulado_expone_fuente_de_bd_sin_marca` pasan; el manual lo documenta (`consulta.md:96-99`) |
| 3 | **[SC-3]** Un usuario nuevo identifica la prioridad principal sin ayuda y explica por qué | ⚠️ PRESENT_BEHAVIOR_UNVERIFIED | Todos los componentes del contrato están presentes y cableados: mini-frase de criterio siempre visible (`TablaPrioridades.tsx`), tooltips educativos con copy bloqueado, coach-mark de primera visita (`CoachMark.tsx`, test "aparece una sola vez hasta Entendido"), panel de explicación completo, ayuda de clic bajo el título. Ninguna prueba automatizada puede probar que un usuario nuevo "identifica sin ayuda" — juicio humano (ver Human Verification) |
| 4 | **[PRIOR-03]** Vista completa con filtros grandes y simples (intersección, actor, periodo) que preservan la cascada | ✓ VERIFIED | `FiltrosTablero.tsx` + selector de mes en encabezado (D-09, inicializado al más reciente con datos — `test_periodos_devuelve_meses_con_datos_orden_descendente`, test UI "inicializa el selector de mes en el más reciente"); filtros SQL compartidos; `test_filtros_interseccion_y_actor_preservan_cascada`; `test_franja_invalida_rechazada_con_422` |
| 5 | **[PRIOR-03]** Fijar una intersección filtra la lista y la preferencia persiste entre visitas | ✓ VERIFIED | `Tablero.tsx` `alternarFijado` → `interseccionId` en filtros → query acotada; `preferencias.ts` con claves contractuales; tests UI "fijar intersección persiste IDs y limita la consulta" y "fijación previa se restaura entre visitas" pasan |
| 6 | Los indicadores del mes (4) y la franja crítica se calculan en el backend con los MISMOS filtros que la lista; sin datos → null | ✓ VERIFIED | `indicadores()` con `_aplicar_filtros` compartido y `IndicadoresDTO` nullable; `franja_critica { franja, rango }` servida completa; tests `test_indicadores_cuentran_criticos_minimo_interseccion_y_moto`, `test_indicadores_sin_datos_devuelven_null_no_cero`, `test_indicadores_respetan_los_mismos_filtros_de_la_lista`, `test_franja_critica_desempata_por_criticos_volumen_y_orden`; UI `IndicadoresMes.tsx` muestra "—" ante null |
| 7 | Estados de carga, error, BD vacía y filtros sin resultados son distintos, con copy y acciones contractuales (D-08) | ✓ VERIFIED | `Tablero.tsx`: Spinner "Cargando eventos…", Alert de error con "Reintentar", vacío global con copy D-08 + "Ir a administración" (Link), "Ningún evento coincide con los filtros." + "Limpiar filtros"; tests UI de los 4 estados + zero-one-many pasan |
| 8 | El panel de explicación es un modal centrado accesible: cierre triple (Esc/✕/capa), foco devuelto al activador, video con marca CLIP DE DEMOSTRACIÓN o aviso exacto | ✓ VERIFIED | `PanelExplicacion.tsx` (Modal centered, aria-labelledby, CloseButton aria-label="Cerrar", efecto de foco — intactos tras el rediseño); tests "los TRES mecanismos de cierre funcionan y el foco vuelve a la fila", "video con URL muestra player con marca; null muestra el aviso exacto (D-07)", "fila accesible por teclado: Enter abre el panel" pasan |
| 9 | `/api/eventos` conserva intacto su contrato cronológico tras la llegada del motor | ✓ VERIFIED | Router NUEVO sin tocar `eventos.py`; guardia `test_eventos_contrato_cronologico_intacto_tras_motor_prioridades` en `test_api.py` pasa en la suite |
| 10 | **[G-02-16]** El panel muestra el video CENTRADO ARRIBA y el texto debajo, en UNA columna en todos los viewports | ✓ VERIFIED | `index.css`: `.cp-panel-grid { grid-template-columns: 1fr }` (sin la regla de dos columnas 210px), `.cp-panel-video` con `justify-content: center` e hijo acotado a `min(100%, 280px)`; `PanelExplicacion.tsx` renderiza video primero y explicación debajo; test "red de seguridad CSS: panel 1 columna con max-height 92vh (G-02-18)" afirma el CSS real vía `import.meta.url` + node:fs |
| 11 | **[G-02-16 / D-13 enmendado]** El panel ya NO muestra Fuente ni Limitaciones por evento; se leen UNA vez en el aviso al pie del tablero | ✓ VERIFIED | `PanelExplicacion.tsx`: dl sin Fuente/Limitaciones; test UI afirma `queryByText("Fuente")` ausente dentro del panel (Tablero.test.tsx:454); `Tablero.tsx:52` constante `AVISO_FUENTE_LIMITACIONES` con el literal EXACTO del spec, renderizada SIEMPRE (línea 409, sin condicional, `data-testid="aviso-fuente"`); test UI afirma el literal completo (línea 467-470) |
| 12 | **[G-02-16]** El criterio visible (panel y fila) es exactamente "Prioritario: {actor} · PET {pet} s" — construido por el backend | ✓ VERIFIED | `priorizacion.py:417`: `criterio = f"Prioritario: {actor_texto} · PET {pet_con_coma(...)} s"` (sin sufijos de recurrencia ni periodo); tests de igualdad exacta: línea 285 ("Prioritario: motociclista · PET 0,74 s") y línea 308 (`test_criterio_corto_con_actor_no_prioritario`, "Prioritario: otro actor vial · PET 1,40 s"); `TablaPrioridades.tsx` y `PanelExplicacion.tsx` pintan `p.criterio` sin transformarlo; mocks de Tablero.test.tsx:24 y App.test.tsx:44/62 alineados |
| 13 | **[G-02-16/G-02-18]** La recurrencia en el panel es solo el número con etiqueta llana, y el modal respeta max-height: 92vh con red de seguridad de overflow | ✓ VERIFIED | `PanelExplicacion.tsx`: `<dt>Casi-accidentes críticos en el periodo</dt><dd>{prioridad.recurrencia_critica}</dd>` (número puro, sin repetir "intersección"; test afirma "12" dentro del panel con `within`); `index.css`: `.cp-panel` y `.cp-panel-contenido` con `max-height: 92vh` + `overflow-y: auto` de seguridad (líneas 213-225); test de red de seguridad afirma ambas declaraciones en el archivo real. La ausencia de scroll renderizada se verifica a humano (ítem 1 de Human Verification) |
| 14 | **[02-04]** El DTO conserva fuente/periodo/limitaciones/recurrencia_critica; la pill DATOS SIMULADOS (D-12) sigue apareciendo por evento | ✓ VERIFIED | `_dto()` (líneas 431-434): `fuente=FUENTE_SIMULADA if es_simulado else evento.fuente`, `periodo`, `limitaciones=LIMITACIONES_PILOTO if es_simulado else ""`, `recurrencia_critica` — todos intactos; `PanelExplicacion.tsx` conserva la pill condicional a `es_simulado`; tests "evento no simulado no lleva la marca DATOS SIMULADOS" y de fuente pasan |

**Score:** 13/14 verdades verificadas (1 present-but-behavior-unverified → SC-3, juicio humano de usabilidad). Sin regresiones: la suite backend creció 54→55 passed y la frontend 32→36 passed tras el rediseño.

### Elementos Diferidos

Ninguno. Lo que queda fuera de esta fase (pantalla de decisión completa → Fase 3; umbrales configurables → Fase 4) nunca fue must-have de la Fase 2: el panel actual es la vista previa D-04 acordada, no un hueco. Los warnings WR-01/WR-02 del code review NO se difieren a fases posteriores (ninguna fase futura los cubre en su goal); quedan como asesorías para triage del usuario.

### Asesorías (Nuevo Alcance, Sin Evidencia)

Re-verificación: los hallazgos de nuevo alcance de esta ronda son los 2 warnings abiertos del code review (WR-01 y WR-02), registrados en el frontmatter `advisory:` — sin evidencia determinista que los bloquee y sin must-have que fallen. Ninguno alcanza para `gaps_found`: el GOAL de la fase se cumple a pesar de ellos (juicio contra los must_haves: la UI, el backend y los tests son consistentes entre sí; las dos incidencias son de coherencia documental y de un caso de borde de error).

### Artefactos Requeridos

| Artefacto | Esperado | Status | Details |
| --------- | -------- | ------ | ------- |
| `backend/app/services/priorizacion.py` | ServicioPriorizacion con cascada PRIOR-01, recurrencia, banda, indicadores y periodos | ✓ VERIFIED | 460 líneas; sustantivo (SQL CASE + subconsulta correlacionada + agregaciones); WIRED (importado por `routers/prioridades.py` y `main.py:47`) |
| `backend/app/routers/prioridades.py` | GET /api/prioridades, /api/periodos, /api/indicadores con validación Pydantic | ✓ VERIFIED | 3 endpoints con validación (anio+mes juntos → 422; franja Literal); registrado en `main.py` antes del montaje /media |
| `backend/app/schemas/api.py` | PrioridadDTO, PaginaPrioridadesDTO, PeriodoDTO, IndicadoresDTO (+ FranjaCriticaDTO, InterseccionCriticaDTO) | ✓ VERIFIED | 6 DTOs con docstrings de decisión; `model_config = ConfigDict(from_attributes=True)` |
| `backend/tests/test_priorizacion.py` | Cascada, bandas sin huecos, paginación, filtros, franja nocturna, indicadores, criterio corto con igualdad exacta | ✓ VERIFIED | 26 pruebas (26 passed en la corrida de 02-04; todas en la suite 55 passed); incluye `test_criterio_corto_con_actor_no_prioritario` (NUEVO) |
| `backend/tests/test_api.py` | Guardia de contrato cronológico de /api/eventos | ✓ VERIFIED | `test_eventos_contrato_cronologico_intacto_tras_motor_prioridades` presente y pasando |
| `frontend/src/pages/Tablero.tsx` | Pantalla `/` que consume prioridades, indicadores, periodos y catálogos reales | ✓ VERIFIED | WIRED: `App.tsx:30` monta la ruta; `Promise.all` de lista+indicadores con parámetros idénticos; estados diferenciados |
| `frontend/src/components/{TablaPrioridades,PanelExplicacion,CoachMark,FiltrosTablero,IndicadoresMes}.tsx` | Tabla densa, modal accesible, coach-mark, filtros, indicadores | ✓ VERIFIED | Los 5 existen, son sustantivos y WIRED (importados y montados en Tablero.tsx) |
| `frontend/src/utils/{formato,preferencias}.ts` | Formato es-CO con Intl; localStorage con degradación silenciosa | ✓ VERIFIED | `bandaDe`→`claseBanda` SOLO mapea la banda del backend (nunca deriva del PET); try/catch en AMBAS claves |
| `frontend/src/index.css`, `frontend/index.html` | Tema de sketches, fuentes (Inter, Space Grotesk, IBM Plex Mono), foco visible, panel de 1 columna con max-height 92vh | ✓ VERIFIED | Google Fonts preconnect + css2; CSS con foco #1A73E8, pills de banda, `.cp-panel-grid` a `1fr`, video centrado/acotado, `max-height: 92vh` en `.cp-panel` y `.cp-panel-contenido` con overflow de seguridad (G-02-18) |
| `frontend/src/pages/Tablero.test.tsx` + `App.test.tsx` | Pruebas de comportamiento del tablero, incl. red de seguridad CSS del panel | ✓ VERIFIED | Tests del contrato nuevo: criterio corto en panel (línea 458), panel sin Fuente (454), recurrencia "12" con `within` (456), aviso-fuente con literal EXACTO (467), red de seguridad CSS (473-484); mocks al formato corto en App.test.tsx; 36 passed en 4 archivos |
| `docs/manuales/consulta.md` | Manual del funcionario completo y coherente con la UI | ✓ VERIFIED (con nota WR-01) | Sección del panel actualizada (video centrado arriba, criterio corto, recurrencia numérica, fuente/limitaciones al pie del tablero — líneas 85-99); sin "Vialyzer" ni "KPI". Nota: el ejemplo de la mini-frase en las líneas 79-81 quedó en el formato largo pre-enmienda — warning WR-01 del code review, advisory |
| `frontend/package.json` + `frontend/tsconfig.json` | Sin dependencias nuevas de runtime (prohibición T-02-SC) | ✓ VERIFIED | `@types/node` es SOLO devDependency de tipos (desviación documentada en 02-04-SUMMARY, necesaria para el test de red de seguridad CSS); `dependencies` intactas |

### Verificación de Enlaces Clave

| De | A | Vía | Status | Details |
|----|---|-----|--------|---------|
| App ruta `/` | Tablero → cliente tipado → GET /api/prioridades | `App.tsx:30` + `obtenerPrioridades` (`cliente.ts:168`) | ✓ WIRED | Test "la ruta / renderiza el tablero con la prioridad recibida (D-03)" afirma la fila "Prioridad 1: PET 0,74 s" |
| GET /api/prioridades | router → ServicioPriorizacion → SQLAlchemy → DTO | `routers/prioridades.py:18` → `main.py:47` | ✓ WIRED | Consulta real con `order_by` y paginación; sin retornos estáticos |
| Catálogo ActorVial "Motocicleta" | id resuelto → CASE de la cascada | `_id_actor_prioritario()` | ✓ WIRED | Ausencia → `ActorPrioritarioAusente` (500 ruidoso intencional); test de excepción de dominio pasa |
| `es_simulado` + fuente | DTO → explicación visible | `_dto()` → PanelExplicacion | ✓ WIRED | "Plataforma central CGM Cali y analítica de tráfico (simulada)" + pill DATOS SIMULADOS condicional a `es_simulado` |
| `video_url` | player embebido con marca / aviso null | PanelExplicacion.tsx | ✓ WIRED | Test 3 de 02-03 cubre ambos lados |
| localStorage `cp:intersecciones-fijadas` / `cp:coach-visto` | inicialización controlada sin bloquear | `preferencias.ts` → Tablero/CoachMark | ✓ WIRED | Test de degradación en AMBAS claves pasa |
| Fila → PanelExplicacion | clic/Enter abre; Esc/✕/capa cierran; foco vuelve | TablaPrioridades → Tablero (`seleccionada`) → PanelExplicacion | ✓ WIRED | Tests de apertura por clic y teclado, cierre triple y restauración de foco |
| GET /api/periodos | selector de mes inicializado al más reciente | `periodos()` DISTINCT extract → Tablero | ✓ WIRED | Test UI D-09 pasa; nunca el reloj del navegador (Pitfall 11) |
| `priorizacion.py::_dto` | criterio corto → TablaPrioridades (fila) y PanelExplicacion (panel) pintan el MISMO campo sin transformarlo | `p.criterio` | ✓ WIRED | Tests backend de igualdad exacta (líneas 285/308) + tests UI (Tablero.test.tsx:132/458, App.test.tsx:143); sin transformación en el frontend |
| `es_simulado` | pill DATOS SIMULADOS en el panel (D-12) + fuente con marca "(simulada)" en el aviso de página | `_dto()` → PanelExplicacion / Tablero.tsx | ✓ WIRED | Pill condicional conservada; aviso-fuente siempre visible con el literal EXACTO |
| UI-SPEC 221 (max-height: 92vh) | regla CSS real en `.cp-panel` / `.cp-panel-contenido` | test de red de seguridad CSS | ✓ WIRED | Tablero.test.tsx:473-484 lee el archivo real (`import.meta.url` + node:fs) y afirma ambas declaraciones + `1fr` |

### Trazabilidad de Datos (Nivel 4)

| Artefacto | Variable de datos | Source | ¿Produce datos reales? | Status |
| --------- | ----------------- | ------ | ---------------------- | ------ |
| TablaPrioridades (filas) | `prioridades` | GET /api/prioridades → `ServicioPriorizacion.prioridades()` → consulta SQLAlchemy sobre `evento_nearness` | Sí | ✓ FLOWING |
| IndicadoresMes (4 tarjetas + chip) | `indicadores` | GET /api/indicadores → agregaciones SQL (`func.count/min`, group by intersección) sobre el conjunto filtrado | Sí | ✓ FLOWING |
| Selector de mes | `periodos` | GET /api/periodos → DISTINCT año-mes de eventos en BD | Sí | ✓ FLOWING |
| Nombres de intersección/actor | `nombresIntersecciones` / `nombresActores` | GET /api/intersecciones y /api/actores (catálogos persistidos) | Sí | ✓ FLOWING |
| PET/pill de severidad | `pet_segundos` / `banda` | Calculados en el backend (`banda_de`); el frontend SOLO pinta (`claseBanda`) | Sí | ✓ FLOWING |

### Pruebas Conductuales (Spot-Checks)

| Comportamiento | Command | Result | Status |
| -------------- | ------- | ------ | ------ |
| Suite backend completa (cascada, filtros, indicadores, guardia de contrato, criterio corto) | `uv run --directory backend pytest -q` | 55 passed, 1 warning (deprecación httpx/TestClient, no bloqueante) — re-ejecutada en esta re-verificación | ✓ PASS |
| Suite frontend completa (tablero, panel rediseñado, storage, accesibilidad, red de seguridad CSS) | `npm --prefix frontend test -- --run` | 4 archivos, 36 passed — re-ejecutada en esta re-verificación | ✓ PASS |
| Typecheck + build de producción | `npm --prefix frontend run build` | tsc + vite OK (343 módulos) — re-ejecutado en esta re-verificación | ✓ PASS |
| Formato de user story (modo MVP) | `gsd-tools query user-story.validate --story "..."` | `true` | ✓ PASS |

### Ejecución de Sondas (Probes)

Ninguna sonda declarada para esta fase (no es fase de migración/tooling); las suites pytest/vitest son la evidencia conductual. SKIPPED (sin sondas que ejecutar).

### Cobertura de Requisitos

| Requirement | Source Plan | Description | Status | Evidence |
| ----------- | ---------- | ----------- | ------ | -------- |
| PRIOR-01 | 02-01, 02-02 | Cascada: actor prioritario al tope, PET ascendente, desempate por recurrencia crítica | ✓ SATISFIED | Verdades 1 y 4; 26 pruebas backend deterministas con filas artesanales |
| PRIOR-02 | 02-01, 02-03, 02-04 | Explicación transparente: fuente, periodo, criterio, confianza, limitaciones | ✓ SATISFIED | Verdad 2 (D-12: la "confianza" se materializa como mensaje DATOS SIMULADOS — decisión de usuario aprobada) + verdades 10-12 y 14 (D-13 enmendado: criterio corto, panel sin Fuente/Limitaciones, aviso único al pie); panel + mini-frase + manual |
| PRIOR-03 | 02-02, 02-03 | Vista completa priorizada con filtros simples y opción de fijar | ✓ SATISFIED | Verdades 4 y 5; filtros + fijación persistente probados |
| PRIOR-04 | 02-02, 02-03, 02-04 | El usuario identifica la prioridad principal sin ayuda y explica por qué | ? NEEDS HUMAN | Componentes completos y cableados (mini-frase corta, tooltips, coach-mark, panel rediseñado); la comprensión "sin ayuda" es juicio humano — ítem 2 de Human Verification |

Requisitos huérfanos: ninguno. REQUIREMENTS.md mapea PRIOR-01..04 a la Phase 2 y los cuatro PLANs los declaran todos en `requirements:` (02-01: PRIOR-01/02; 02-02: PRIOR-01/03/04; 02-03: PRIOR-02/03/04; 02-04: PRIOR-02/04). (Nota menor: la tabla Traceability de REQUIREMENTS.md aún dice "Pending" para PRIOR-01..04 — estado de documento, no de código.)

### Prohibiciones (must_haves.prohibitions — veredicto LLM, NO autoritativo)

| Prohibición | Veredicto | Evidencia |
| ----------- | --------- | --------- |
| No calcular ni mostrar nivel de confianza ni insignias Alto/Medio/Bajo | ✓ respetada (juicio) | `PrioridadDTO` sin campo de confianza; `formato.ts`/panel sin insignias de confianza; manual lo declara explícitamente |
| No usar el nombre ni el logo Vialyzer | ✓ respetada (juicio) | grep en `frontend/src/**` y `docs/manuales/consulta.md`: solo el test que afirma la AUSENCIA de "Vialyzer"; la fuente se llama "Plataforma central CGM Cali y analítica de tráfico" |
| No presentar cifras simuladas como datos reales | ✓ respetada (juicio) | Marca DATOS SIMULADOS por evento (`es_simulado`) + fuente "(simulada)"; indicadores muestran "—" ante null |
| No crear Top 10 separado ni pestañas | ✓ respetada (juicio) | Una sola lista paginada (`TablaPrioridades`); sin pestañas en Tablero |
| No añadir configuración de umbrales en esta fase | ✓ respetada (juicio) | `banda_de` con umbrales fijos 1/3 s en backend; sin UI de configuración |
| No mostrar gráficas ni mini-barras en la franja crítica | ✓ respetada (juicio) | Chip textual único en `IndicadoresMes.tsx` |
| No usar el término "KPI" en interfaz o documentación de usuario | ✓ respetada (juicio), con nota ℹ️ | Interfaz y manual limpios; el comentario de desarrollador `index.css:299` dice "KPIs 2×2" (vocabulario interno de la propia UI-SPEC, no texto de interfaz) |
| No añadir dependencias nuevas (T-02-SC, 02-04) | ✓ respetada con desviación documentada | `@types/node` añadido como devDependency de TIPOS (no runtime) — desviación Rule 1 documentada en 02-04-SUMMARY, necesaria para el test de red de seguridad CSS; `dependencies` de runtime intactas |
| No eliminar fuente/limitaciones del producto ni del DTO — solo del render por evento (02-04) | ✓ respetada (juicio) | `PrioridadDTO` conserva fuente/periodo/limitaciones/recurrencia_critica (`_dto()` líneas 431-434); aviso único al pie del tablero siempre visible; PRIOR-02 sigue cubierto (02-CONTEXT.md:42) |
| No usar el nombre ni el logo Vialyzer (02-04) | ✓ respetada (juicio) | grep en código nuevo y manual: solo el test que afirma la AUSENCIA de "Vialyzer"; sin cambios por 02-04 |

## Warnings Abiertos del Code Review (Advisory — no bloquean)

| ID | Severidad | Ubicación | Descripción | Por qué NO es gap |
| -- | --------- | --------- | ----------- | ----------------- |
| WR-01 | warning | `docs/manuales/consulta.md:79-81` | El manual ejemplifica la mini-frase en el formato largo pre-G-02-16 ("… · 12 crítico(s) en la intersección · octubre 2026"), contradiciendo el criterio corto que sirve el backend y que el propio manual documenta en su sección del panel (línea 91) | El must-have de 02-04 para el manual exigía actualizar la descripción del panel y del aviso de página — hecho (líneas 85-99). La fila de la tabla (líneas 79-81) quedó fuera del alcance de la Task 1 y fue detectada después por el code review. La UI y el backend son consistentes entre sí; ninguna must-have falla. Queda open para triage del usuario |
| WR-02 | warning | `frontend/src/pages/Tablero.tsx:115-137,280` | "Reintentar" no repara catálogos; fallo de catálogos deja el tablero consultando sin mes (contradice D-09) y no reparable desde la UI | El must-have D-08 (estados diferenciados con copy y acción "Reintentar") se cumple; la incidencia es la completitud del reintento en un caso compuesto de fallo (catálogos). 02-REVIEW-DISPOSITION la clasifica de baja escala operativa. Queda open para triage del usuario |

**Juicio del verificador:** los dos warnings NO alcanzan para `gaps_found`. El GOAL de la fase (tablero con cascada, explicación, filtros y fijar intersecciones para decidir y entender) se cumple en el producto: backend, UI, tests y contratos son consistentes entre sí tras el rediseño. Ambos warnings son de coherencia documental y de un caso de borde de error, sin must-have que fallen.

## Verificación Humana Requerida

3 ítems (detalle en el frontmatter `human_verification:`):

1. **Re-test visual del panel rediseñado (cierra tests 16 y 18 del UAT)** — video centrado arriba, una columna, modal sin scroll en escritorio y móvil, aviso único al pie. La red de seguridad CSS y la suite automatizan las declaraciones, pero la altura renderizada y la ausencia de scroll son layout real del navegador.
2. **Sesión de usuario nuevo (SC-3/PRIOR-04)** — identificar la prioridad principal sin ayuda y explicar por qué.
3. **Video .ogv/Theora en el navegador de la demo** — Safari no reproduce Theora; decisión de transcodificar o no sigue abierta.

## Resumen de Huecos

Ningún hueco estructural. Las brechas G-02-16 y G-02-18 del UAT quedaron cerradas en código y contratos: UI-SPEC enmendado antes del código (líneas 163 y 224), D-13 reinterpretado (02-CONTEXT.md:42), manual actualizado, criterio corto server-side con igualdad exacta probada en ambos actores, panel de 1 columna con video centrado y max-height 92vh con red de seguridad automatizada. La verificación anterior (human_needed 8/9) no tenía `gaps:` estructurales y no hay regresiones: las 9 verdades previas siguen en verde y la suite creció (55 backend / 36 frontend). El estado sigue siendo `human_needed` porque los 3 ítems de verificación humana siguen abiertos — ahora con el re-test visual del panel rediseñado como ítem 1.

---

_Verified: 2026-11-21T05:00:00Z_
_Verifier: the agent (gsd-verifier)_
| No hacer la pantalla de decisión completa en el panel | ✓ respetada (juicio) | Panel = explicación + vista previa; sin formulario de decisión (llega en Fase 3) |

Estos veredictos son inspección LLM no autoritativa; el checkpoint humano de fin de fase los cubre al revisar la pantalla.

### Anti-Patrones Encontrados

| File | Line | Pattern | Severity | Impact |
| ---- | ---- | ------- | -------- | ------ |
| frontend/src/index.css | 299 | Comentario de desarrollador usa "KPIs" (prohibición aplica a interfaz/documentación de usuario) | ℹ️ Info | Cero impacto en usuario; opcional renombrar a "indicadores" en un mantenimiento futuro |
| — | — | Marcadores de deuda (TBD/FIXME/XXX/TODO/HACK/PLACEHOLDER) | — | Ninguno en los archivos modificados por la fase |
| — | — | Stubs (retornos estáticos, handlers vacíos, props huecas) | — | Ninguno: todos los datos fluyen de consultas SQLAlchemy reales |

### Verificación Humana Requerida

### 1. Verificación visual en navegador real (human-check del plan 02-03)

**Test:** Abrir el tablero con datos cargados en navegador real, escritorio y viewport móvil (<640px): jerarquía del PET como cifra titular, tabla desplazable horizontal, modal centrado SIN scroll, copy bloqueado (DATOS SIMULADOS / CLIP DE DEMOSTRACIÓN / Video no disponible para este evento), nombre largo "Carrera 56 - Calle 9" íntegro, foco visible al navegar con Tab y apertura con Enter.
**Expected:** La pantalla cumple el Screen & Interaction Contract de 02-UI-SPEC.md en ambos viewports.
**Why human:** La jerarquía visual, el responsive y el foco en navegador real no son observables por grep ni por jsdom.

### 2. Sesión de usuario nuevo (SC-3 / PRIOR-04)

**Test:** Con un funcionario nuevo (o juicio de Melissa), pedirle que señale qué casi-accidente atendería primero y que explique por qué, usando solo la interfaz.
**Expected:** Identifica la fila #1 sin ayuda y verbaliza el criterio (motociclista primero · PET menor · recurrencia) apoyándose en la mini-frase, la severidad o el panel.
**Why human:** "Sin ayuda" es un juicio de usabilidad; los tests prueban presencia y cableado, no comprensión.

### 3. Reproducibilidad del clip de vista previa en el navegador de la demo

**Test:** Abrir el panel de un evento con video y reproducir el clip en el navegador que se usará en la demo.
**Expected:** El clip .ogv se reproduce con la marca CLIP DE DEMOSTRACIÓN (Chrome/Edge/Firefox sí; Safari NO reproduce Theora — decisión abierta registrada en el ledger de 02-03).
**Why human:** Depende del navegador/equipo de la demo; la decisión de transcodificar requiere humano.

### Resumen de Brechas

No hay brechas bloqueantes (gaps_found no aplica): todos los artefactos existen, son sustantivos y están cableados; la cascada, los filtros, la fijación, los indicadores, los estados y el panel están demostrados por 54 pruebas backend + 32 frontend + build limpio.

Lo pendiente es de verificación humana, no de construcción: (1) el juicio de usabilidad del SC-3 ("un usuario nuevo identifica la prioridad principal sin ayuda"), (2) la comprobación visual del human-check del plan 02-03 en navegador real, y (3) la reproducibilidad del clip .ogv en el navegador de la demo. La desviación de SC-2 sobre el "nivel de confianza" no es brecha: es la decisión de usuario D-12/D-13 (aprobada en sketches y UI-SPEC) que materializa la confianza como el mensaje "DATOS SIMULADOS", declarada en los must_haves de los planes y documentada en el manual.

Estado `human_needed` (no `passed`): el ítem SC-3 queda ⚠️ PRESENT_BEHAVIOR_UNVERIFIED y los 3 ítems humanos deben registrarse en 02-UAT.md antes del cierre de la fase.

---

_Verified: 2026-11-20T17:05:00Z_
_Verifier: the agent (gsd-verifier)_
