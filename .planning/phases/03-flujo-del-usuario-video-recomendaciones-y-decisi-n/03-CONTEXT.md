# Phase 3: Flujo del usuario: video, recomendaciones y decisión - Context

**Gathered:** 2026-11-21
**Status:** Ready for planning

<domain>
## Phase Boundary

Pantallas 2–5 del flujo del usuario sobre el tablero de la Fase 2: entrada al flujo de decisión desde el panel de explicación existente, **pantalla dedicada del evento** con evidencia en video embebido (clips demo marcados, VIDEO-01..03), **catálogo de recomendaciones** organizado por causa probable con ajuste/texto libre (REC-01..03) y **registro persistente de la decisión** con responsable, fecha, estado e historial (REC-04). Incluye una **pantalla nueva de "Decisiones"** (memoria de decisión con filtros) y la **marca de decisión en el tablero** (chip + filtro rápido).

NO incluye: registro de ejecución con evidencia ni seguimiento/comparativo (Fase 4), login/roles ni CRUD del catálogo en la UI (Fase 5 — aunque el modelo ya se diseña para esos roles).

**Nota de proceso:** lo visual fino (nomenclatura del chip de estado, forma del selector de causa, ejemplo de estados del caso) se confirma con **sketches pequeños antes de/durante la planificación** — mismo proceso que la Fase 2 (S-01..S-05). Los sketches validados de esta sesión están en `.planning/sketches/004-detalle-decision/`.

</domain>

<decisions>
## Implementation Decisions

### Recorrido al detalle y pantalla del evento (validado con sketches)
- **D-01:** El panel de explicación de la Fase 2 (máscara + panel centrado, sin scroll) **queda intacto como vista previa rápida** y gana **un único elemento nuevo: el botón "Decidir este caso" al pie** (color de acción teal). Es el único punto de entrada al flujo de decisión. Validado con sketch `opcion-1b-entrada-desde-panel.html`.
- **D-02:** Al pulsar el botón se abre una **pantalla dedicada `/evento/:id`** (página completa, con scroll) con el flujo completo: encabezado del evento (PET titular + banda + pill DATOS SIMULADOS), video grande, explicación completa, recomendaciones y registro de decisión. Validada con sketch `opcion-1-pantalla-dedicada.html`. — **Reversibility:** costly — la ruta, la navegación y el layout de la pantalla se vuelven el contrato mental del flujo; mover el flujo de vuelta al panel rehace la pantalla completa.
- **D-03:** El reproductor de evidencia lleva **controles de velocidad 1× / 0,5× / 0,25×** sobre el `<video>` nativo (playbackRate). Sin cuadro a cuadro. El clip conserva el rótulo "CLIP DE DEMOSTRACIÓN — no corresponde al evento real" (D-10 de Fase 1) y la nota de los ~10 segundos previos al casi-accidente (D-08 de Fase 1). Evento sin clip → aviso "Video no disponible para este evento" (D-07 de Fase 2).
- **D-04:** La pantalla dedicada **repite la explicación completa** (fuente, periodo, criterio, recurrencia, limitación, pill DATOS SIMULADOS) en tamaño completo — consistencia con el panel del tablero (PRIOR-02).
- **D-05:** Tras registrar la decisión: **confirmación breve "Decisión registrada ✓" y regreso automático al tablero**, donde la fila queda marcada como decidida (chip — ver D-16).

### Modelo de decisión (REC-04)
- **D-06:** La decisión es **una entidad persistente propia** (tabla nueva en SQLite vía SQLAlchemy, patrón de Fase 1). Cada registro lleva: evento, recomendación elegida (ítem del catálogo y/o texto final), responsable de ejecución, quién registró la decisión, fecha de registro, fecha objetivo y estado.
- **D-07:** **Historial de decisiones por evento**: cambiar la decisión de un evento ya decidido **no reemplaza el registro — crea una versión nueva** (v1, v2, v3…); la vigente es la última. El usuario: "la decisión queda como historial". Trazabilidad total de la memoria de decisión. — **Reversibility:** costly — el historial es la promesa central de la memoria de decisión; quitarlo después rompería datos ya registrados.
- **D-08:** **Estados del caso:** la visión del usuario es que **en Fase 4 se vean TODOS los estados con vistas por estado** — "los que están en proceso, los que están vencidos, los cerrados, los anulados" (incluye la idea de **vencido** = fecha objetivo pasada sin ejecución). El enum de estados se diseña completo desde Fase 3 (decidida / en curso / seguimiento / cerrado / anulada) pero **en Fase 3 solo se usan "Decidida" y "Anulada"** (anular = revertir un registro erróneo); los demás los mueve la ejecución en Fase 4. En Fase 3 la UI muestra la pill "● Decidida — pendiente de ejecución". El ejemplo visual de estados que la usuaria pidió se resuelve en sketch pequeño (ver Pendientes).
- **D-09:** **Responsables desde listas existentes, no texto suelto:** el modelo ya contempla personas con **rol de decisión** (quienes registran) y **lista de posibles ejecutores** (agentes de tránsito y personal de la Secretaría). Además, el formulario incluye un campo de **"apoyo externo"** para copiar nombre/cargo/institución que también participa — ejemplo de la usuaria: "si la solución requiere que el equipo de la Secretaría de Infraestructura apoye arreglando un hueco en esa intersección". Sin login en Fase 3 (ADR-0002): las listas son catálogos simples; la identidad real de usuario llega con los roles en Fase 5.
- **D-10:** El formulario **NO llega prellenado** (elección explícita, distinta a la sugerencia inicial de REC-03): el usuario llena responsable, fecha objetivo y texto cada vez. El catálogo muestra los datos del ítem (responsable típico, plazo típico) como **referencia informativa**, no como valores precargados. REC-03 se cumple con la referencia a la vista + edición libre.

### Catálogo de recomendaciones (REC-01..02)
- **D-11:** **Organización por CAUSA PROBABLE, no solo por patrón de datos:** la recomendación debe ser lógica según qué provocó el casi-accidente. Palabra de la usuaria: "si según el video el casi accidente fue por problemas con el semáforo, las recomendaciones no pueden ser mejorar el separador vial — tendrán que ser mejorar el temporizador del semáforo, mejorar la fuente de energía del semáforo para que con los bajones no deje de funcionar, o poner un semáforo peatonal". El ítem del catálogo declara su **causa probable** (semáforo, señalización, separador vial, velocidad, prioridad de vía, estado de la vía, iluminación…) y el sistema filtra las sugerencias por la causa marcada en el evento; los datos automáticos (actor principal, franja) complementan el patrón pero no bastan solos.
- **D-12:** **Contenido semilla:** el agente **propone el catálogo y la usuaria lo valida antes de que quede en el código** (importante para el trabajo de grado). Alcance acordado: **6–8 causas probables con 2–3 ítems cada una**. Visión de roadmap: el catálogo será **parametrizado con los funcionarios de la Secretaría a partir de su experiencia técnica** (por eso D-13).
- **D-13:** **Administración del catálogo = Fase 5 con el rol de administración:** así como existirán el rol de decisión y el de ejecutores, habrá un **rol de administrador con la opción de crear/editar el catálogo**. En Fase 3 el catálogo es seed de solo lectura (código/BD); sin CRUD en la UI. Consistente con ROADMAP Fase 5.
- **D-14:** Cada ítem del catálogo lleva los campos de REC-02 (tipo de intervención, patrón/riesgo que ataca, descripción clara, responsable típico, plazo típico, prerrequisitos) **+ la causa probable** como clave de organización. Estructura de tarjeta como en el sketch validado.

### Visibilidad de la decisión (tablero y memoria)
- **D-15:** **Pantalla nueva "Decisiones"** en la navegación (memoria de decisión, REC-04): lista de las decisiones tomadas con **filtros por responsable, estado e intersección** (elección explícita de la usuaria). Muestra evento, decisión, responsable, fecha y estado.
- **D-16:** El tablero marca el estado con un **chip en la fila (sin añadir más columnas)**: ✓ decidida, ✕ anulada, **círculo pequeño vacío** sin decisión — con **nomenclatura/leyenda al pie** de la tabla. Palabra de la usuaria: "un dibujo en forma de chulo, una X en caso de estar anulada o un círculo pequeño vacío en caso de no tener ninguna decisión… podemos ver esto en sketch y decidimos mejor". La forma exacta del chip y su leyenda se confirman en sketch pequeño (ver Pendientes).
- **D-17:** El tablero lleva **filtro rápido "solo sin decisión"** para trabajar lo pendiente (validado).

### Decisiones pendientes de sketch pequeño (no bloquean la planificación del backend)
- **S-06:** Nomenclatura y forma del chip de estado en el tablero (✓ / ✕ / ○ + leyenda al pie) — D-16.
- **S-07:** Forma del selector de causa probable en la pantalla del evento: chips de causa sobre las sugerencias vs. desplegable — la usuaria pidió ver ambas en sketch antes de decidir.
- **S-08:** Ejemplo visual de los estados del caso (pill, lista de estados de Fase 4) para cerrar la confirmación del enum — D-08.
- **Proceso:** mismo patrón de Fase 2 — sketches HTML desechables con `/gsd-sketch` antes de planificar el front; el modelo de datos y la API NO dependen de estos sketches y pueden planificarse en paralelo.

### the agent's Discretion
- Modelo de datos exacto (tablas Decisión / versión de decisión / catálogo / personas-ejecutores), nombres de endpoints y DTOs — patrones de Fase 1–2.
- Mecánica del historial de versiones (misma tabla con versión vs. tabla de auditoría) — técnica.
- Comportamiento del reproductor con navegación/teclado y el detalle del aviso sin clip.
- Orden interno de las sugerencias dentro de una causa (severidad del evento, orden del catálogo).
- Estructura interna de la pantalla "Decisiones" (columnas exactas, paginación) siguiendo los patrones de la tabla del tablero.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Alcance y dominio
- `Idea/Context/ALCANCE_PANEL_DECISION.md` — documento maestro del producto (flujo de pantallas 2–5, reglas de recomendación y decisión, preguntas abiertas).
- `.planning/REQUIREMENTS.md` — requisitos VIDEO-01..03, REC-01..04 (esta fase) y EXEC-01..03 / COMP-01..03 (Fase 4, para no cerrar puertas).

### Contexto de fases previas (decisiones heredadas)
- `.planning/phases/02-motor-de-priorizaci-n-y-tablero/02-CONTEXT.md` — D-02 (lista única + panel de detalle), D-04 (panel de explicación), D-07 (aviso sin video), D-12/D-13 + ENMIENDA (pill DATOS SIMULADOS; fuente/limitaciones a nivel página), D-14 (lenguaje no técnico), D-10 (franja horaria — la usa el catálogo).
- `.planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-CONTEXT.md` — D-08 (video pre-evento ~10 s), D-10 (rótulo CLIP DE DEMOSTRACIÓN), D-15/D-16 (catálogos y actor principal), D-23 (video por referencia en carpeta estática).
- `.github/skills/sketch-findings-movial/SKILL.md` (+ `references/002-explicacion-prioridad.md`) — design system validado (paleta, tipografías, máscara + panel centrado, patrones CSS) OBLIGATORIO para el front de esta fase.
- `docs/manuales/consulta.md` — esqueleto del manual; se redacta completo en esta fase (D-27 de Fase 1).

### Sketches validados de esta sesión
- `.planning/sketches/004-detalle-decision/opcion-1-pantalla-dedicada.html` — pantalla dedicada del evento validada (D-02, D-03, D-04).
- `.planning/sketches/004-detalle-decision/opcion-1b-entrada-desde-panel.html` — punto de entrada validado: botón "Decidir este caso" al pie del panel de Fase 2 (D-01) + recorrido completo del usuario en 5 pasos.
- `Idea/Context/Panel de Decision - PMV interactivo.html` — referencia de lenguaje y flujo (no su código).

### Decisiones institucionales
- `docs/adr/0002-admin-sin-autenticacion-brecha-transitoria.md` — sin login en Fase 3: las listas de decisores/ejecutores son catálogos simples (D-09); la identidad real llega en Fase 5.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `backend/app/models/evento.py` — modelo Evento con `video_url` (por referencia) y `es_simulado`; punto de partida para las tablas nuevas de decisión/catálogo.
- `backend/app/routers/eventos.py` + `backend/app/services/priorizacion.py` — patrón de routers/servicios y DTOs (`schemas/api.py`, Pydantic v2) a extender con `/api/eventos/{id}`, decisiones y catálogo.
- `frontend/src/components/PanelExplicacion.tsx` — panel de Fase 2 donde se añade el botón "Decidir este caso" (D-01).
- `frontend/src/components/TablaPrioridades.tsx` + `FiltrosTablero.tsx` — tabla y filtros donde entran el chip de estado (D-16) y el filtro "solo sin decisión" (D-17).
- `frontend/src/utils/preferencias.ts` — patrón localStorage ya usado por "fijar"; reutilizable si la pantalla Decisiones recuerda filtros.
- `frontend/src/api/cliente.ts` — cliente fetch tipado con mensajes en español para los nuevos endpoints.
- `backend/static/clips/` — clips demo existentes; la pantalla del evento los reproduce con controles de velocidad (D-03).

### Established Patterns
- React + Bootstrap 5 + CSS propio del design system (sketch-findings); navegación por cliente con `react-router-dom` — la pantalla nueva `/evento/:id` y "Decisiones" se enchufan al Layout existente.
- SQLAlchemy parametrizado, índices pensados por consulta; Pydantic valida toda la frontera.
- Literales en español centralizados; lenguaje no técnico (D-14 de Fase 2).

### Integration Points
- Botón "Decidir este caso" → `navigate('/evento/:id')` (react-router).
- Nueva pantalla "Decisiones" → entrada en la navegación del Layout (visible desde Fase 3; el control por roles llega en Fase 5).
- Al registrar decisión: el tablero re-consulta el estado de decisión por evento (endpoint de decisiones) para pintar el chip.
- El catálogo semilla se carga con el seed/ingesta existente (patrón D-15 de Fase 1: catálogos de referencia como tablas propias).

</code_context>

<specifics>
## Specific Ideas

- **La recomendación debe ser lógica según la causa:** el ejemplo guía es el semáforo — si la causa es el semáforo, las sugerencias son temporizador, fuente de energía, semáforo peatonal… nunca "mejorar el separador vial" (D-11).
- **Apoyo externo:** la solución puede requerir una institución que no está en la lista (ej. Secretaría de Infraestructura arreglando un hueco) — el campo de apoyo externo lo captura (D-09).
- **Parametrización con funcionarios:** el catálogo semilla propuesto por el agente se valida con Melissa, y en el roadmap la parametrización final la harán los funcionarios de la Secretaría desde su experiencia técnica — por eso el rol de administrador en Fase 5 (D-12/D-13).
- **Historial, no reemplazo:** cambiar de opinión no borra la decisión anterior; la memoria conserva las versiones (D-07).
- **Sin prellenado:** el usuario llena el formulario cada vez; el catálogo solo referencia responsable típico y plazo típico (D-10).
- **Fase 4 verá todos los estados** (en proceso, vencidos, cerrados, anulados) con vistas por estado — el modelo de Fase 3 ya nace para eso (D-08).

</specifics>

<deferred>
## Deferred Ideas

- **Vistas por estado y "vencidos" con alertas:** la pantalla de seguimiento con estados en proceso/vencidos/cerrados y sus vistas es Fase 4 (EXEC-02/03). El enum y la fecha objetivo de Fase 3 ya lo dejan listo.
- **Notificaciones a responsables:** fuera de v1 (V2-03 en REQUIREMENTS.md).
- **Gestión de personas/usuarios reales:** crear y mantener las cuentas con roles es Fase 5 (ROLE-01..02); en Fase 3 las listas de decisores/ejecutores son catálogos simples sin login.

</deferred>

---

*Phase: 3-Flujo del usuario: video, recomendaciones y decisión*
