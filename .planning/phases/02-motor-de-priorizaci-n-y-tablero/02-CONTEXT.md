# Phase 2: Motor de priorización y tablero - Context

**Gathered:** 2026-11-18
**Status:** Ready for planning

<domain>
## Phase Boundary

Motor de priorización en el backend + tablero (pantalla 1) en el frontend: top de eventos priorizados con la regla cascada (motociclista primero → PET ascendente → recurrencia), cada prioridad explica su criterio, vista completa con filtros simples (intersección, actor vial, mes, franja horaria) y opción de fijar intersecciones. Requisitos cubiertos: PRIOR-01, PRIOR-02, PRIOR-03, PRIOR-04.

NO incluye: video embebido completo ni recomendaciones/decisión (Fase 3), ni comparativo antes/después (Fase 4). El panel de detalle al hacer clic en una tarjeta es una vista previa — la pantalla de decisión completa llega en Fase 3.

**Nota de proceso:** todo lo VISUAL del tablero (layout de la lista, diseño de tarjeta, ubicación del panel de explicación, KPIs) se decidirá con **sketches HTML de cada opción antes de planificar** — ver "Decisiones pendientes de sketch". El sketch de referencia es el PMV (`Idea/Context/Panel de Decision - PMV interactivo.html`).

</domain>

<decisions>
## Implementation Decisions

### Unidad y estructura del tablero
- **D-01:** Una prioridad = **un evento nearness concreto** (casi-accidente con PET, fecha/hora, intersección, actores). NO tarjetas por intersección como el PMV. Coherente con la decisión de Fase 1 "la unidad de datos es el evento" y con PRIOR-01. — **Reversibility:** costly — la forma del ranking y del endpoint del motor depende de esto; cambiar a intersecciones tocaría API, motor y UI.
- **D-02:** El tablero es **una sola lista** ordenada por la regla cascada y paginada. No hay sección "Top 10" separada ni pestañas: el "top" es el inicio de la misma lista. Los filtros re-filtran esa lista manteniendo el orden cascada dentro del resultado filtrado ("el filtro define qué se ve; el orden interno es siempre la cascada — PET ascendente").
- **D-03:** La ruta `/` (Inicio) **se convierte en el tablero**: el funcionario entra y ve directamente las prioridades, con un encabezado breve de bienvenida/marca arriba. El texto de bienvenida actual de `Inicio.tsx` desaparece o se reduce. Objetivo del usuario: "que entre y vea lo realmente importante y dedique su tiempo al análisis" (PRIOR-03/PRIOR-04).
- **D-04:** Al hacer clic en una tarjeta se abre un **panel de detalle en la misma página** (explicación completa + vista previa del video). La pantalla de decisión completa llega en Fase 3.

### Tarjeta y bandas de severidad
- **D-05:** La tarjeta muestra el **PET como cifra titular grande con color por bandas**: Crítico < 1 s (rojo, como el 0,74 s de la demo), Alto 1–3 s (naranja), Moderado 3–5 s (amarillo). Abajo: intersección, fecha/hora, actores, franja.
- **D-06:** Las bandas 1/3/5 s se usan **desde Fase 2** (consistencia visual con el comparativo de Fase 4); los umbrales **configurables** (COMP-03) se construyen en Fase 4. El umbral 1 s es el propio de la plataforma CGM; 3/5 s siguen [POR VALIDAR] con Observatorio/ENRUTA.
- **D-07:** Evento **sin video**: la tarjeta/panel muestra el aviso "Video no disponible para este evento" en el lugar del video (los clips demo se asignan por intersección; puede haber eventos huérfanos).

### Estado vacío
- **D-08:** Si la BD no tiene eventos: mensaje **"No se han presentado eventos en las intersecciones. Verifique que la base de datos esté correctamente enlazada y cargada."** + botón de acceso a `/admin`. (El usuario: "eventos hay todo el tiempo" — el vacío real es raro; el caso típico es BD sin cargar.)

### Periodo y filtros
- **D-09:** El ranking y la recurrencia consideran un **periodo seleccionable por mes**: selector con los meses cargados (feb…oct 2026). Al entrar se muestra el **mes más reciente con datos**, con el selector de mes **siempre visible y destacado** para que el usuario sepa que puede elegir otro ("me gusta la 1 pero que el usuario sepa que puede elegir el mes que quiera ver").
- **D-10:** La **franja horaria (mañana/tarde/noche) es filtro del tablero** en Fase 2. Motivación del usuario: poder ver las horas más críticas para que la Secretaría decida, por ejemplo, operativos diarios a cierta hora en cierta intersección. Las horas pico del generador (D-05 de Fase 1) respaldan el dato; el catálogo de recomendaciones (Fase 3) usará la misma franja.
- **D-11:** **Mini-resumen de horas críticas**: texto destacado con la franja más crítica del periodo/filtro actual (ej: "Franja más crítica: tarde (14–18 h)"). Un dato, sin gráficas ni mini-barras.

### Explicación de la prioridad (PRIOR-02)
- **D-12:** **NO hay nivel de confianza calculado ni insignia Alto/Medio/Bajo.** La honestidad es un mensaje **"Datos simulados"** en la explicación de cada prioridad (lee `es_simulado` que Fase 1 ya guarda por evento). Cuando se conecte la BD real de la plataforma de seguridad vial, el mensaje desaparece solo. Palabra del usuario: "simplemente un mensaje que diga datos simulados y ya".
- **D-13:** PRIOR-02 se cumple con: **fuente + periodo (mes) + criterio aplicado + mensaje "Datos simulados"** (+ limitaciones si aplica). El "nivel de confianza" del requisito se materializa como ese mensaje — decisión deliberada del usuario.
  - **ENMIENDA 2026-11-20 (G-02-16, UAT):** la fuente y las limitaciones dejan de mostrarse **por evento** en el panel de explicación y pasan a un **aviso único a nivel de página/tablero** (pie del tablero, siempre visible). El panel conserva la pill de D-12, el periodo, el criterio reducido a "Prioritario: {actor} · PET {pet} s" y la recurrencia como número. PRIOR-02 sigue cubierto: fuente y limitaciones siguen visibles en el producto, una sola vez. El PrioridadDTO conserva los campos — cambia el render, no el contrato de datos.
- **D-14:** Lenguaje **no técnico**: "casi-accidente" (no "near-miss"), PET en segundos con decimales (0,74 s), bandas "crítico/alto/moderado". Coherente con los manuales de Fase 1.
- **D-15:** **Ubicación de la explicación completa → SE DECIDE CON SKETCH** (opciones: panel expandible por tarjeta / siempre visible bajo la tarjeta / solo en el panel de detalle). Igual que la mini-frase de criterio en la tarjeta: mostrar solo datos vs. datos + frase "Prioritario: motociclista · PET 0,74 s" se resuelve en el sketch.

### KPIs
- **D-16:** **KPIs concretos y su forma visual → SE DECIDE CON SKETCH.** Candidatos documentados: eventos críticos del mes (PET < 1 s), PET mínimo del mes (cifra titular, ej: 0,74 s), intersección más crítica (la de más críticos), eventos con motociclista (foco del piloto).

### Fijar intersecciones (PRIOR-03)
- **D-17:** **Fijar = filtrar**: fijar una intersección hace que el tablero muestre solo esa intersección (filtro rápido persistente del día a día).
- **D-18:** La fijación persiste **en el navegador (localStorage)** — cada funcionario tiene sus intersecciones fijadas; sin login en Fase 2 (los roles llegan en Fase 5). La fijación sobrevive entre visitas.

### Decisiones pendientes de sketch (bloquean el detalle visual, no el motor)
- **S-01:** Layout de la lista: tabla densa (tipo PMV) / tarjetas grandes / tabla→tarjetas en móvil (responsive).
- **S-02:** Diseño de la tarjeta y si lleva mini-frase de criterio.
- **S-03:** Ubicación del panel de explicación (D-15).
- **S-04:** KPIs concretos y su presentación (D-16).
- **S-05:** Mini-resumen de franja crítica (forma visual del texto destacado).
- **Proceso acordado:** hacer sketches HTML de cada opción (throwaway) y decidir sobre ellos antes de planificar — siguiente actividad sugerida: `/gsd-sketch`. El motor de priorización (backend) NO depende de estos sketches y puede planificarse en paralelo.

### the agent's Discretion
- Diseño del endpoint del motor (ej: `/api/prioridades` vs extender `/api/eventos` con orden por prioridad) y dónde vive la lógica de la cascada (servicio backend, sin lógica de priorización en el navegador — decisión de stack ya fijada).
- Interpretación práctica del desempate por recurrencia a nivel SQL/ORM (los PET con decimales casi nunca empata exactamente; la recurrencia puede mostrarse como dato de la explicación).
- Mecánica de paginación (offset/limit ya existe en `/api/eventos`) y caching si se necesita.
- Cálculo del "mes más reciente con datos" (query vs. metadatos de ingesta).

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Alcance y dominio
- `Idea/Context/ALCANCE_PANEL_DECISION.md` — documento maestro del producto (flujo, reglas, preguntas abiertas).
- `Idea/Context/como calcular nearmiss.md` — definición de la métrica PET / near-miss.
- `.planning/REQUIREMENTS.md` — requisitos PRIOR-01..04 (esta fase) y bandas de severidad COMP-01..03 para consistencia.

### Contexto de fases previas (decisiones heredadas)
- `.planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-CONTEXT.md` — D-15 (catálogos), D-16/D-17 (actor principal/secundario y regla de priorización), D-18 (agregados), D-05 (horas pico), D-09 (es_simulado), D-19 (cascarón).
- `docs/manuales/consulta.md` — esqueleto del manual del tablero; se redacta completo en esta fase (D-27 de Fase 1).

### Datos y referencia visual
- `Idea/Context/Datos/datos-cgm-jun-ago-2026.json` — ranking de peligrosidad y pesos por actor (respaldo de la cascada).
- `Idea/Context/Panel de Decision - PMV interactivo.html` — sketch del PMV: referencia visual y de lenguaje para el tablero (la tabla de prioridades y los KPIs del sketch son el punto de partida visual).

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `backend/app/routers/eventos.py` — `/api/eventos` ya pagina (offset/limit) y filtra por intersección, actor (con `solo_actor_principal`), rango de fechas con manejo inclusivo de medianoche (IN-08). El motor puede extender o reutilizar este patrón.
- `backend/app/routers/catalogos.py` — `/api/intersecciones` y `/api/actores` listos para poblar los filtros (D-15 de Fase 1).
- `backend/app/models/evento.py` — índice `ix_evento_actor_principal_pet` ya creado exactamente para esta fase (D-17 de Fase 1); `es_simulado` disponible para el mensaje "Datos simulados".
- `backend/app/models/agregados.py` — agregados por intersección×periodo×actor útiles para el mini-resumen de franjas y KPIs.
- `frontend/src/pages/Inicio.tsx` — placeholder a reemplazar por el tablero (D-03); `frontend/src/api/cliente.ts` — cliente fetch tipado con `ErrorApi` y mensajes en español (IN-09) para extender.
- `frontend/src/components/Layout.tsx` — cascarón/navegación que el tablero reutiliza (D-19 de Fase 1).

### Established Patterns
- Pydantic v2 valida toda la frontera (`from_attributes`, `model_config`); DTOs en `schemas/api.py`.
- React + Bootstrap 5 con navegación por cliente (`react-router-dom`, IN-05); literales en español centralizados.
- SQLAlchemy parametrizado, sin SQL con f-strings (T-1-01); índices pensados para las consultas de priorización.

### Integration Points
- El motor de priorización se enchufa como router/servicio backend con prefijo `/api` (patrón de `main.py`).
- El tablero consume catálogos + eventos/prioridades por el cliente fetch tipado existente.
- La fijación en localStorage es frontend puro — no toca backend (D-18).

</code_context>

<specifics>
## Specific Ideas

- **El PET titular manda:** el funcionario debe ver de un vistazo qué tan cerca estuvo el accidente (0,74 s = casi una colisión). El color por bandas refuerza esto sin leer nada más.
- **El tiempo de uso es para analizar, no para navegar:** "que entre y vea lo realmente importante y dedique su tiempo al análisis" — cero clics hasta la lista priorizada, selector de mes y filtros siempre a la vista.
- **Franjas horarias para operativos:** la motivación del filtro de franja es que la Secretaría pueda decidir operativos diarios a cierta hora en cierta intersección para evitar casi-accidentes.
- **Honestidad simple:** mientras los datos sean simulados (proceso de creación), un mensaje "Datos simulados" en la explicación; con la BD real de la plataforma de seguridad vial, desaparece.
- **Sketches antes de decidir lo visual:** la usuaria pidió explícitamente ver un sketch de cada opción (lista, tarjeta, explicación, KPIs) para tomar las decisiones visuales.

</specifics>

<deferred>
## Deferred Ideas

- Sketches HTML del tablero (S-01..S-05) — siguiente actividad antes de planificar: `/gsd-sketch`. No es un requerimiento diferido de producto, sino el paso de diseño acordado.
- Cómo opera exactamente la recurrencia en el orden (empates de PET casi imposibles con decimales) — a discreción del agente; la recurrencia queda como dato explicativo del top.
- Mini-gráficas / análisis visual de franjas horarias — el usuario eligió texto destacado; gráficas quedan fuera de esta fase.
- Reportes de "horas más críticas" como entregable propio — hoy el análisis se hace viendo la lista filtrada; podría ser su propia feature después.
- Configurabilidad de umbrales de bandas (COMP-03) — Fase 4.
- Pantalla de decisión completa desde el panel de detalle — Fase 3.

</deferred>

---

*Phase: 2-Motor de priorización y tablero*
