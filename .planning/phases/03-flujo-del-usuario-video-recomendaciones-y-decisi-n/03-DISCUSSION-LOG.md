# Phase 3: Flujo del usuario: video, recomendaciones y decisión - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-11-21
**Phase:** 3-Flujo del usuario: video, recomendaciones y decisión
**Mode:** `--all --analyze` (todas las áreas auto-seleccionadas; tabla de trade-offs antes de cada pregunta)
**Areas discussed:** Recorrido al detalle y pantalla del evento, Modelo de decisión (estados/re-decidir/responsables), Catálogo de recomendaciones, Visibilidad de la decisión

---

## Recorrido al detalle y pantalla del evento

| Option | Description | Selected |
|--------|-------------|----------|
| Pantalla dedicada | Nueva ruta /evento/:id con flujo completo; el panel actual queda como vista previa | ✓ (tras validar sketches) |
| Panel en pasos | Wizard dentro de la máscara actual | |
| Híbrido | Panel + botón que abre la pantalla dedicada | (absorbido en la opción ganadora) |

**User's choice:** "quiero ver como se vería el 1" → se creó y validó el sketch `opcion-1-pantalla-dedicada.html`. Luego: "no me queda claro el sketch versus la fase anterior" → se anotó el sketch con etiquetas YA EXISTE/NUEVO y leyenda. Luego: "entiendo lo que es la fase 2 y esta, lo que no entiendo es cómo lo va a ver el usuario, cómo va a ver el usuario el botón de recomendaciones" → se creó `opcion-1b-entrada-desde-panel.html` mostrando el panel de Fase 2 con el botón nuevo y el recorrido en 5 pasos.
**Notes:** Punto de entrada elegido: **Botón en el panel** ("Decidir este caso" al pie del panel de Fase 2; única opción marcada). Controles del video: "si están bien los botones de la 1, no te dije nada porque ya los vi puesto allí" → 1×/0,5×/0,25× (sin cuadro a cuadro). Tras registrar: **Confirmar y volver** (confirmación breve + regreso al tablero con fila marcada).

## Modelo de decisión

| Option | Description | Selected |
|--------|-------------|----------|
| Solo 'Decidida' | Un estado único hasta Fase 4 | |
| Decidida + Anulada | Permite revertir registro erróneo | |
| Estados completos | Enum completo desde ya | (ver Notes) |

**User's choice:** "en la fase 4 la idea es ver todos los estados, los que están en proceso, los que están vencidos, los cerrados, los anulados, no crees?" → sí. Pidió "ver un ejemplo del 1 y el 2 antes de decidir" y luego "quiero ver un sketch de ejemplo" para el modelo del enum → quedó como **S-08 (sketch pequeño pendiente)**; la intención validada (Fase 4 con todos los estados y vistas por estado) se registra en D-08 con recomendación de enum completo desde Fase 3.
**Notes:** Re-decidir: **Con historial** (v1/v2/v3, vigente = última) — elección explícita. Responsables: "debe existir ya una lista de personas con rol de decisión y los nombres de los posibles ejecutores, además puede haber un ejecutor de la Secretaría de Movilidad en la lista, pero debería haber un campo de 'apoyo' externo, para copiar el nombre, cargo o institución que se requiere también participe, por ejemplo si la solución requiere que el equipo de la Secretaría de Infraestructura apoye arreglando un hueco que hay en esa intersección" → D-09.

## Catálogo de recomendaciones

| Option | Description | Selected |
|--------|-------------|----------|
| Propuesto + validación | Agente propone, usuaria valida antes del código | ✓ |
| Lo provee Melissa | Listado entregado antes de planificar | |
| Mínimo de ejemplo | 3–5 ítems de ejemplo | |

**User's choice:** "quiero la 1 para efectos del trabajo de grado, pero en el roadmap la idea es que ese catálogo lo podamos parametrizar con los mismos funcionarios de la Secretaría de Movilidad a partir de su experiencia técnica" → D-12.
**Notes:** Administración: "sí es la 1, así como vamos a tener un rol de decisión y otro de ejecutores, también existirá uno de administrador que tiene la opción de crear o editar el catálogo" → CRUD en Fase 5 con rol administración (D-13). Match: "es importante analizar y entender el evento, para que cuando salgan las recomendaciones sean lógicas para ese tipo de evento, ejemplo, si según el video el casi accidente fue por problemas con el semáforo, pues las recomendaciones no puede ser mejorar el separador vial, tendrá que ser mejorar el temporizador del semáforo, mejorar la fuente de energía del semáforo para que con los bajones no deje de funcionar, o poner un semáforo peatonal, o algo así" → organización por CAUSA PROBABLE (D-11). Forma del selector: pidió ver chips vs desplegable en sketch → S-07. Seed: **6–8 causas** con 2–3 ítems cada una. Prellenado: **Sin prellenado** (elección explícita contra la recomendación).

## Visibilidad de la decisión

| Option | Description | Selected |
|--------|-------------|----------|
| Modo en el tablero | Filtro/pestaña que cambia la tabla a 'modo decisiones' | |
| Pantalla nueva | 'Decisiones' en la navegación con tabla y filtros | ✓ |
| Solo por evento | Consulta abriendo cada evento decidido | |

**User's choice:** "una pantalla nueva, que muestre las decisiones que se han tomado, que se pueda filtrar por responsable, estado, intersección" → D-15.
**Notes:** Chip en tablero: "podría ser un chip para no ponerle más columnas y abajo ponemos la nomenclatura, ejemplo si es decidida un dibujo en forma de chulo, una X en caso de estar anulada o un círculo pequeño vacío en caso de no tener ninguna decisión, no sé algo así, pero podemos ver esto en sketch y decidimos mejor" → D-16 + S-06 (sketch pendiente). Filtro rápido 'solo sin decisión': **Sí** (D-17).

## the agent's Discretion

- Modelo de datos exacto (tablas, versiones del historial), endpoints, DTOs, orden interno de sugerencias, estructura de columnas de la pantalla Decisiones, detalles del reproductor.

## Deferred Ideas

- Vistas por estado y "vencidos" con seguimiento → Fase 4 (EXEC-02/03).
- Notificaciones a responsables → V2-03.
- Gestión de personas/usuarios reales con roles → Fase 5 (ROLE-01..02).
