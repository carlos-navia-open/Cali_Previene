# Plan 03-04: Pantalla dedicada /evento/:id — video, recomendaciones y decisión

**Fase:** 03 — Flujo del usuario: video, recomendaciones y decisión
**Ejecutado:** 2026-11-22 (ejecución inline secuencial — runtime Copilot)
**Requisitos:** VIDEO-01..03, REC-01..03 (D-01..D-11; contratos C-1/C-2)

## Resumen

El flujo de decisión completo funciona en el navegador: entrada única desde el panel del tablero con el botón "Decidir este caso" (D-01), pantalla dedicada `/evento/:id` con video embebido y velocidades 1×/0,5×/0,25× vía `playbackRate` (D-02/D-03), explicación completa repetida (D-04), chips de causa con "Sugerida" y un solo elemento marcado (D-11, sketch 006), tarjetas REC-02 sin prellenado (D-10), formulario con datalists de personas y apoyo externo (D-09), registro con confirmación VISIBLE + regreso automático (D-05), historial de versiones y anulación por herencia (D-07/D-08, contrato C-1).

## Tasks Completed

| Task | Name | Result |
|------|------|--------|
| 1 | Entrada al flujo + pantalla con video y explicación (tracer TDD) | 6 pruebas (navegación D-01, encabezado, rótulo/aviso video, playbackRate, Pitfall 6, error de carga) |
| 2 | Causa + recomendaciones + registro con confirmación visible (TDD) | 5 pruebas (un solo chip marcado, re-consulta ?causa_id, sin prellenado, confirmación+temporizador, un solo POST) |
| 3 | Historial + anulación C-1 + bordes (TDD) | 4 pruebas (historial v1/v2, POST {estado:"anulada"} exacto, sin historial, error de catálogo) |

## Files Created

- `frontend/src/pages/Evento.tsx` — pantalla dedicada completa (migas, encabezado, 3 pasos, historial, anulación)
- `frontend/src/pages/Evento.test.tsx` — 15 pruebas
- `frontend/src/components/ReproductorEvidencia.tsx` — video nativo + velocidades + rótulo largo
- `frontend/src/components/SelectorCausa.tsx` — chips de causa con regla de oro del sketch 006
- `frontend/src/components/TarjetaRecomendacion.tsx` — tarjeta REC-02 completa
- `frontend/src/components/FormularioDecision.tsx` — sin prellenado, datalists, validación

## Files Modified

- `frontend/src/api/cliente.ts` — tipos `DetalleEvento`/`CausaProbable`/`Recomendacion`/`Persona`/`Decision`/`DatosDecision` + `obtenerDetalleEvento(id, causaId?)`, `obtenerCausas`, `obtenerPersonas`, `registrarDecision`; `Prioridad` con los 3 campos del chip (03-03)
- `frontend/src/App.tsx` — ruta `/evento/:id`
- `frontend/src/components/PanelExplicacion.tsx` — ÚNICO cambio: pie con "Decidir este caso" (D-01)
- `frontend/src/index.css` — clases de los sketches 004/006 (`cp-btn-decidir`, `cp-crumb`, `cp-tarjeta`, `pet-num` 44px, `cp-cchip`, `cp-tag-sug`, `cp-sugcard`, formulario, historial) con tokens existentes
- `frontend/src/test/setup.ts` — stub defensivo de `HTMLMediaElement.play` (Pitfall 3) con comentario de la división de superficies
- `frontend/src/pages/Tablero.test.tsx`, `frontend/src/App.test.tsx` — fixtures con los 3 campos nuevos del chip (TypeScript)

## Verification

- `npm --prefix frontend test -- --run src/pages/Evento.test.tsx` → 15 passed
- `npm --prefix frontend test -- --run` → **51 passed** (5 archivos — sin regresiones)
- `npm --prefix frontend run build` → ✓ built (TypeScript + Vite verdes)

## Deviations from Plan

- **[Rule 1 - código] aria-pressed de velocidades en estado:** la asignación por ref sola no re-renderiza; el botón activo vive en estado `velocidad` (el ref sigue recibiendo el playbackRate). Verificado: Test 4.
- **[Rule 1 - código] Mensajes de carga diferenciados:** 404 del detalle → pantalla "Evento no encontrado" (Pitfall 6); otros errores del detalle → "No se pudo cargar el evento…"; error de causas/personas → "No se pudo cargar el catálogo de recomendaciones…" (Test 15 lo exigía; el plan dejaba un solo copy).
- **[Rule 1 - prueba] Formato de fecha:** `formatoFechaHora` (centralizado, Fase 2) produce "12 de oct de 2026 · 17:42" (es-CO Intl); la prueba afirma el formato real del formateador en lugar de duplicar otra variante.
- **[Rule 1 - prueba] Stub de API unificado:** el stub cubre tablero + detalle para afirmar la navegación post-registro (tras `navigate("/")` el tablero remonta y su fila reaparece — el botón "Decidir este caso" solo existe con el panel abierto).

**Total deviations:** 4 auto-fixed (2 código, 2 pruebas). **Impact:** ninguno sobre el contrato visual — los copies bloqueados se usan literalmente.

## Nota de proceso (commits)

Por regla global del usuario, NO se ejecutan `git commit` ni `git add`: los cambios quedan en el working tree para revisión y commit manual.

## Issues Encountered

Ninguno pendiente.

## Next Phase Readiness

- **Para 03-05:** la ruta `/evento/:id` recibe el "Ver" de la memoria y el chip del tablero consume `estado_decision`/`decision_resumen` ya servidos por 03-03.
