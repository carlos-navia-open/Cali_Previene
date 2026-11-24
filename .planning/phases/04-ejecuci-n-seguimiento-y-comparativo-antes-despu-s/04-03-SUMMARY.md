---
phase: 04-ejecuci-n-seguimiento-y-comparativo-antes-despu-s
plan: 03
subsystem: frontend-ejecucion
tags: [seguimiento, ejecucion, dropzone, cierre, enmienda-d05]
requires: [04-01 (contratos multipart/seguimiento/cierre/detalle)]
provides:
  - /seguimiento (pantalla 6 sketch 007: KPIs, pestañas con contador, fila vencida naranja, filtro persistente)
  - /ejecucion/:decisionId (tarjeta enfocada sketch 008 con dropzone propia, WR-03 conservación)
  - Cierre del caso en /evento/:id (bloque de evidencia + acciones del decisor D-06/D-07/D-08)
  - Chip del enum completo + filtro de Decisiones ampliado + POST de decisión con estado en_curso
affects: [04-04 (navegación al comparativo desde seguimiento/evento)]
tech-stack:
  added: []
  patterns: [computados-servidos, formdata-sin-content-type, dropzone-nativa-accesible, preferencias-persistentes]
key-files:
  created:
    - frontend/src/pages/Seguimiento.tsx
    - frontend/src/pages/Seguimiento.test.tsx
    - frontend/src/pages/RegistroEjecucion.tsx
    - frontend/src/pages/RegistroEjecucion.test.tsx
    - frontend/src/components/DropzoneEvidencia.tsx
  modified:
    - frontend/src/App.tsx
    - frontend/src/components/Layout.tsx
    - frontend/src/api/cliente.ts
    - frontend/src/utils/preferencias.ts
    - frontend/src/pages/Evento.tsx
    - frontend/src/pages/Evento.test.tsx
    - frontend/src/components/ChipDecision.tsx
    - frontend/src/pages/Decisiones.tsx
    - frontend/src/index.css
key-decisions:
  - "Enmienda D-05 aplicada en la pantalla: el POST de decisión envía estado 'en_curso' y JAMÁS 'decidida' (el backend 04-01 responde 422) — assert en Evento.test.tsx"
  - "El campo 'Cierra (quien valida)' se controla por NOMBRE (no por id): la resolución del id ocurre al confirmar o al escribir el nombre exacto — un input controlado por id borraba cada tecla (hallazgo de depuración)"
  - "Dropzone propia sin librería: botón accesible + drag&drop nativo + input oculto con accept — la validación cliente es UX, la real server-side (04-01)"
  - "Filtro 'Solo vencidos' persiste en cp:solo-vencidos con la degradación silenciosa de preferencias.ts (D-10)"
  - "RegistroEjecucion resuelve el evento de la decisión consultando el seguimiento (el backend no expone GET de decisión por id) — contrato C-2 reutilizado"
requirements-completed: [EXEC-01, EXEC-02, EXEC-03]
duration: 85 min
completed: 2026-11-23
---

# Plan 04-03 Summary: Pantallas de seguimiento, ejecución y cierre (EXEC-01/02/03)

## What Was Built

1. **/seguimiento** (sketch 007): KPIs servidos (En curso/En seguimiento/Vencidos con alerta naranja/Cerrados), pestañas `<button>` con aria-pressed y contador mono — "● Vencida" SEGUNDA con contador naranja —, vista "Todas" agrupada por urgencia (vencidos primero), tabla densa desplazable con sub-línea recomendación·v{n} y PET con coma, fila vencida con banda lateral naranja + tag "▲ N días vencido" + fecha naranja (datos computados del backend, D-09), filtro "Solo vencidos" persistente (cp:solo-vencidos) que viaja como solo_vencidos, paginación, leyenda D-09 y pill DATOS SIMULADOS. Botón "Registrar ejecución" solo en Decidida/En curso; "Ver" en las demás; la fila navega a /evento/:id.
2. **/ejecucion/:decisionId** (sketch 008): tarjeta enfocada 620px con sub-línea/pill/"Objetivo:", dropzone propia (botón + drag&drop nativo + input oculto con aria-label, chips con miniatura y ✕ aria-label), nota*/fecha real*/próxima revisión sugerida +28d editable (D-11)/responsable prellenado editable (D-04), validación bajo el campo con los 3 copies bloqueados, pill "● Seguimiento al registrar" + botón teal. **WR-03/Pitfall 8**: el fallo del POST se muestra DENTRO de la tarjeta ("Las fotos y la nota se conservan.") con el formulario montado; éxito con bloque ✓ + copy del comparativo antes de navegar. FormData SIN header Content-Type (afirmado por el stub).
3. **Cierre en /evento/:id**: bloque de evidencia (fotos en cuadrícula con URLs /media/evidencias/, nota, fecha real, próxima revisión, ejecutó) cuando DetalleEvento.ejecucion llega poblado; acciones del decisor SOLO en seguimiento: "Cerrar caso" (modal con "Cierra (quien valida)" del catálogo de decisores — D-06 — y "Observaciones (opcional)" — D-08; guard "no juez y parte" en el hint) y "Requiere nueva intervención" que guía al registro de v{n+1} (D-07). Confirmación "Caso cerrado ✓".
4. **Enmienda D-05 transversal**: POST de decisión envía estado "en_curso" (assert de que JAMÁS "decidida" — hallazgo HIGH de revisión), pill "● En curso al registrar" en la vigente, ChipDecision con el enum completo (● En curso azul, ● Seguimiento teal, ● Cerrada gris — texto + punto, nunca solo color), filtro de Decisiones con los estados nuevos desde ESTADOS_DECISION_FILTRO.
5. **Rutas/nav**: /seguimiento y /ejecucion/:decisionId en App.tsx; enlace "Seguimiento" entre Decisiones y Administración.

## Tasks Completed

| Task | Name | Result |
|------|------|--------|
| 1 | Camino vertical de /seguimiento (tracer) | 7 pruebas verdes |
| 2 | Tarjeta enfocada con dropzone propia | 5 pruebas verdes |
| 3 | Cierre en Evento + enum transversal | 19 pruebas verdes (4 nuevas) |

## Verification Results

- `npm --prefix frontend test -- --run` → **79 passed (8 archivos)**
- `npm --prefix frontend run build` → ✓ built (tsc + vite sin errores)

## Self-Check: PASSED

- Todos los `<acceptance_criteria>` afirmados por pruebas (KPIs servidos, fila vencida, filtro persistente, FormData sin Content-Type, WR-03 conservación, cierre con identidad separada, payload en_curso).

## Deviations from Plan

- **[Rule 2 - Input controlado por id] Campo "Cierra (quien valida)" por NOMBRE** — Found during: Task 3 | Issue: el input controlado por `quienCierraId` borraba cada tecla (el value volvía a "" hasta que el nombre completo matcheara) y el POST de cierre nunca salía | Fix: estado local `quienCierraNombre` + resolución del id al confirmar (o al escribir el nombre exacto) | Files: `pages/Evento.tsx` | Verification: Test B verde.
- **[Rule 3 - RegistroEjecucion sin GET de decisión] Resuelve el evento vía seguimiento** — Found during: Task 2 | Issue: el backend no expone GET /api/decisiones/{id} y la tarjeta necesita el detalle del evento para la sub-línea | Fix: consulta listarSeguimiento({limit:1000}) y resuelve la fila por decision_id (contrato C-2 de 04-01) | Files: `pages/RegistroEjecucion.tsx` | Verification: 5 pruebas verdes.
- **[Rule 3 - ConfirmacionAccion con children] Campos del cierre dentro del modal** — Found during: Task 3 | Issue: el componente no soportaba contenido extra para "Cierra (quien valida)"/"Observaciones" | Fix: prop `children?: ReactNode` renderizada en Modal.Body (compatible con los 3 usos previos) | Files: `components/ConfirmacionAccion.tsx` | Verification: suite completa verde.

**Total deviations:** 3 auto-fixed (1 Rule 2, 2 Rule 3). **Impact:** bajo — usabilidad del formulario de cierre y composición de la tarjeta; sin cambios de alcance.

## Authentication Gates

None.

## Notes for Next Plans

- **04-04** añade la vista del comparativo (consumiendo GET /api/comparativos) y la sección de umbrales en /admin (GET/PUT /api/parametros/bandas) — la navegación desde /seguimiento y /evento/:id ya existe.
- El chip "● En curso" azul (#E8EEF8/#1D4F9C) y las pills del enum viven en index.css (pill-*).
- La fila vencida navega a /evento/:id — el bloque de evidencia y las acciones del decisor están listos para la demo.
