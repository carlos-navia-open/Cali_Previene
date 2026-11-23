# Phase 4: Ejecución, seguimiento y comparativo antes/después - Context

**Gathered:** 2026-11-22
**Status:** Ready for planning

<domain>
## Phase Boundary

Pantalla 6 del flujo (seguimiento y comparativo) + formulario de registro de ejecución con evidencia: el ejecutor registra la ejecución con fotos y nota explicativa con fecha real; el caso pasa a seguimiento; el decisor cierra (o exige nueva intervención); el comparativo por intersección intervenida muestra bandas de severidad y PET mínimo de las ventanas antes/después, con umbrales de bandas configurables sin tocar código. Requisitos: EXEC-01..03, COMP-01..03.

NO incluye: login/roles ni control de acceso real (Fase 5 — ADR-0002 sigue vigente), exportación de documentos (Fase 5), notificaciones por email (V2).

**Nota de proceso:** lo visual fino (ubicación del comparativo — S-09, forma de la lista de seguimiento, presentacion antes/después) se confirma con **sketches pequeños antes de/durante la planificación** — mismo proceso que las Fases 2 y 3 (`/gsd-sketch`). El modelo de datos y la API NO dependen de estos sketches.

**Nota de coordinación:** esta discusión se hizo con la Fase 3 aún en ejecución (plan 1/5). El modelo de Decisión, el enum de estados y el catálogo de ejecutores que aquí se heredan se están construyendo en los planes 03-01..03-05; el investigador/planner de Fase 4 debe verificar contra el código real de Fase 3 ya implementado.

</domain>

<decisions>
## Implementation Decisions

### Registro de ejecución y evidencia (EXEC-01)
- **D-01:** La evidencia es **una o varias fotografías que muestren el cambio de la situación puntual + un texto obligatorio de quien ejecutó explicando qué se hizo**. No se exige documento PDF: la visión del usuario es foto(s) + nota.
- **D-02:** **Cantidad de fotos: las que el ejecutor estime convenientes, mínimo una obligatoria**; la nota de texto también es obligatoria. — **Reversibility:** costly — la foto es la evidencia central de EXEC-01 y de la trazabilidad del cierre; hacerla opcional después debilitaría datos ya registrados.
- **D-03:** Las fotos se guardan **como archivos en el backend (carpeta de estáticos, ej. `static/evidencias/`) y la BD guarda la ruta** — mismo patrón que `video_url` de los clips (D-23 de Fase 1).
- **D-04:** Sin login (ADR-0002): el formulario de ejecución **sugiere el responsable de ejecución ya registrado en la decisión** (catálogo de ejecutores, D-09 de Fase 3) **y permite cambiarlo** si quien ejecutó fue otra persona. Trazable sin fricción.

### Máquina de estados y cierre del caso (EXEC-02, EXEC-03)
- **D-05:** **Transición automática de estados:** Decidida → **En curso** apenas queda registrada la decisión (el trabajo quedó encargado) → **Seguimiento** cuando el ejecutor sube foto + texto (ejecutada) → **Cerrado** solo por el decisor. Coincide con la vista de "en proceso" pedida para esta fase (D-08 de Fase 3).
- **D-06:** **Separación de funciones — "no juez y parte":** quien ejecuta registra la evidencia; **solo una persona con otro rol (el decisor) cierra el caso**, porque puede determinarse que lo ejecutado no fue suficiente para atacar la causa. En Fase 4 sin login la identidad es autodeclarada de los catálogos, pero el flujo mantiene ejecutar y cerrar como acciones e identidades separadas.
- **D-07:** Al cerrar, el decisor tiene **dos opciones: "Cerrar caso" o "Requiere nueva intervención"** — en el segundo caso **el sistema sugiere/guía el registro de una nueva decisión** (versión nueva del historial D-07 de Fase 3) y el caso vuelve a **En curso** con nuevo responsable y fecha objetivo.
- **D-08:** **Nota al cerrar: opcional** (campo de observaciones). Quien cierra valida lo que el ejecutor dejó (foto + mensaje) sin necesidad de escribir; el campo existe por si desea dejar algo.
- **D-09:** **"Vencido" es una vista computada, no un estado en BD:** fecha objetivo pasada y el caso sin ejecución registrada. Aparece como filtro/vista y resaltado; si luego se ejecuta, deja de estar vencido solo.
- **D-10:** Los vencidos se destacan con **contador + filtro rápido "solo vencidos"** — mismo patrón que el filtro "solo sin decisión" del tablero (D-17 de Fase 3).
- **D-11:** La **"próxima revisión" (EXEC-03) se pide al registrar la ejecución** (al pasar a seguimiento), **sugerida a +4 semanas** de la ejecución y **editable** por quien registra.

### Comparativo antes/después (COMP-01, COMP-02)
- **D-12:** **Ventanas fijas de 4 semanas**: Antes = 4 semanas previas a la fecha real de ejecución; Después = 4 semanas posteriores. Es el ejemplo del propio COMP-01 y hace las ventanas comparables entre casos.
- **D-13:** Si la ventana "después" aún no cumple las 4 semanas, el comparativo **muestra el dato parcial con un aviso de que aún no se cumple el tiempo estimado de comparación** (el caso está en seguimiento; honestidad de trazabilidad).
- **D-14:** El comparativo muestra: **conteo de eventos por banda de severidad (crítico/alto/moderado) antes vs. después + PET mínimo como cifra titular** (ej: "el evento más peligroso pasó de 0,74 s a 1,8 s"). No se pide desglose por actor en esta fase.
- **D-15:** **Ubicación del comparativo (dentro del caso en seguimiento / vista aparte "Comparativos" / ambos) → SE DECIDE CON SKETCH (S-09)** — la usuaria pidió ver las opciones en sketch antes de decidir. El modelo de datos y la API no dependen de esto.

### Umbrales de bandas configurables (COMP-03)
- **D-16:** Los umbrales viven en una **tabla de parámetros de la BD y se editan desde la pantalla `/admin`** (la misma de la ingesta). Cumple "configurable sin tocar código" y es operable por ENRUTA.
- **D-17:** Alcance **global**: un solo set de umbrales para toda la aplicación (tablero, tarjeta, comparativo). Simple y explicable para el piloto.
- **D-18:** **Congelación con recalculo del comparativo:** cada evento **guarda la banda con que fue clasificado** — trazabilidad del porqué en algún momento eso había sido considerado crítico (palabra de la usuaria); los umbrales nuevos solo aplican a eventos que lleguen después. **PERO el comparativo de una intervención recalcula ambas ventanas con los umbrales vigentes**, para que antes/después usen la misma vara. El PET guardado nunca cambia. — **Reversibility:** costly — la banda congelada añade una columna/semántica de clasificación histórica al modelo de eventos; quitarla exige migración y rompe la trazabilidad ya registrada.

### Datos simulados para la demo del comparativo
- **D-19:** **Escenario demo sembrado:** la carga simulada crea **1–2 intervenciones ya ejecutadas en fechas pasadas, con mejora visible en la ventana después** (menos eventos críticos, PET mínimo que sube), todo marcado "Datos simulados" — así la demo muestra la historia completa del producto.
- **D-20:** La ejecución demo lleva **fecha pasada**, dejando ambas ventanas (4+4 semanas) **dentro del rango de datos cargado (feb–oct 2026)** para que el comparativo nazca completo desde el primer día.

### the agent's Discretion
- Mecánica de archivos: nombres de archivo, validación de tipos/tamaño, manejo de errores de subida, limpieza de huérfanos.
- Modelo de datos exacto (tabla de ejecución/evidencias, tabla de parámetros), endpoints y DTOs — patrones de Fase 1–3.
- Cálculo SQL/ORM de las ventanas y del recalculo de bandas del comparativo con umbrales vigentes.
- Valor y mecánica de la sugerencia de próxima revisión (+4 semanas) y su edición.
- Estructura de la lista de seguimiento (columnas, orden, paginación) siguiendo los patrones de las tablas existentes.
- Cómo el caso demo sembrado aparece en Decisiones y Seguimiento sin romper la ingesta normal.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Alcance y dominio
- `Idea/Context/ALCANCE_PANEL_DECISION.md` — documento maestro del producto (pantalla 6, ejecución, comparativo, preguntas abiertas).
- `.planning/REQUIREMENTS.md` — requisitos EXEC-01..03 y COMP-01..03 (esta fase); ROLE-01..03 y EXPORT-01..04 (Fase 5, para no cerrar puertas); V2-03 (notificaciones, fuera de v1).

### Contexto de fases previas (decisiones heredadas)
- `.planning/phases/03-flujo-del-usuario-video-recomendaciones-y-decisi-n/03-CONTEXT.md` — D-06/D-07 (modelo de decisión e historial de versiones), D-08 (enum completo de estados: decidida/en curso/seguimiento/cerrado/anulada + vencido), D-09 (catálogo de ejecutores + apoyo externo), D-10 (sin prellenado), S-08 (estados visuales).
- `.planning/phases/02-motor-de-priorizaci-n-y-tablero/02-CONTEXT.md` — D-05/D-06 (bandas 1/3/5 s con colores desde Fase 2), D-17 (patrón de filtro rápido), D-14 (lenguaje no técnico), D-08 (estado vacío).
- `.planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-CONTEXT.md` — D-23 (archivos por referencia en estáticos — patrón que reutiliza la evidencia), D-15 (catálogos como tablas propias), D-09 (`es_simulado`).

### Decisiones institucionales y diseño
- `docs/adr/0002-admin-sin-autenticacion-brecha-transitoria.md` — sin login en Fase 4: el ejecutor y el decisor se identifican de catálogos; la separación de funciones es de flujo, no de seguridad.
- `.github/skills/sketch-findings-movial/SKILL.md` — design system validado (paleta, tipografías, cifras titulares, pills) OBLIGATORIO para el front de esta fase.
- `Idea/Context/como calcular nearmiss.md` — definición de la métrica PET (base del comparativo).
- `docs/datos/generador.md` — cómo funciona el generador de datos (base del escenario demo D-19/D-20).

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- Modelo Decisión de Fase 3 (en construcción en los planes 03-01..03-05): entidad persistente con estado, responsable de ejecución, fecha objetivo e historial de versiones — punto de partida directo para la ejecución y el seguimiento.
- `backend/app/routers/admin_ingesta.py` + `frontend/src/pages/Admin.tsx` — pantalla /admin existente donde entra el formulario de umbrales (D-16).
- `backend/app/services/generador.py` + `backend/app/cli_ingesta.py` — generador/ingesta simulada donde se siembra el escenario demo con ejecuciones pasadas (D-19/D-20).
- `backend/app/static/clips/` — patrón de archivos servidos como estáticos; la carpeta de evidencias lo replica (D-03).
- `frontend/src/utils/formato.ts` — formato de cifras con coma decimal (PET titular del comparativo).
- `frontend/src/api/cliente.ts` — cliente fetch tipado con mensajes en español para los nuevos endpoints.
- Componentes de confirmación y coach-mark (`ConfirmacionAccion.tsx`, `CoachMark.tsx`) reutilizables para el flujo de cierre y las ayudas de la pantalla nueva.

### Established Patterns
- SQLAlchemy parametrizado + Pydantic v2 en toda la frontera (`schemas/api.py`); routers por dominio con prefijo `/api`.
- React + Bootstrap 5 + design system propio (sketch-findings); navegación por cliente con `react-router-dom` — la pantalla 6 se enchufa al Layout existente.
- Literales en español centralizados; lenguaje no técnico ("casi-accidente", PET con coma decimal, bandas crítico/alto/moderado).
- Filtros rápidos persistentes (localStorage) — patrón del filtro "solo vencidos" (D-10).

### Integration Points
- El registro de ejecución se ancla a la decisión vigente del evento (Fase 3) y mueve su estado según D-05.
- El comparativo consulta eventos por intersección y ventana temporal; recalcula bandas con los umbrales vigentes (D-18) y usa el PET mínimo por ventana (D-14).
- La pantalla /admin gana la sección de parámetros de umbrales (D-16) junto a la de ingesta.
- El generador/seed añade el escenario demo de ejecuciones (D-19) sin alterar la carga normal.

</code_context>

<specifics>
## Specific Ideas

- **"No juez y parte":** quien sube la foto y el texto queda como ejecutado, pero **solo una persona con otro rol cierra** — puede determinarse que lo hecho no fue suficiente para atacar la causa (D-06).
- **La foto cuenta la historia:** debe verse el cambio de la situación puntual; el texto del ejecutor explica qué se hizo (D-01).
- **Trazabilidad del porqué:** un evento conserva la banda con que fue clasificado — "se debe dejar trazabilidad del porqué en algún momento eso había sido considerado como crítico" (D-18).
- **Mejora visible:** la demo debe mostrar "el evento más peligroso pasó de 0,74 s a 1,8 s" — menos críticos y PET mínimo que sube después de la intervención (D-19).
- **El aviso honesto:** con la ventana después incompleta, un aviso claro de que aún no se cumple el tiempo estimado de comparación (D-13).

</specifics>

<deferred>
## Deferred Ideas

- **Email en el catálogo de ejecutores + alerta de vencimiento (< 1 semana) al responsable:** el usuario decidió llevarlo **completo a V2** (email + envío juntos), coherente con V2-03 "notificaciones, fuera de v1". No se agrega el campo email en esta fase.
- **S-09 — Ubicación del comparativo** (dentro del caso / vista aparte / ambos) y el detalle visual de la pantalla 6 (lista de seguimiento, forma del antes/después, pills de estado): sketches HTML con `/gsd-sketch` antes de planificar el front, mismo proceso de Fases 2–3.
- **Cuentas y roles reales** (quién puede de verdad ejecutar/cerrar, control de acceso, seguridad de evidencias con Ley 1581): Fase 5 (ROLE-01..03).
- **Exportación del comparativo a PDF/Excel:** Fase 5 (EXPORT-03/04).

</deferred>

---

*Phase: 4-Ejecución, seguimiento y comparativo antes/después*
