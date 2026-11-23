# Plan 03-05: Memoria de decisión, chip en el tablero y manuales

**Fase:** 03 — Flujo del usuario: video, recomendaciones y decisión
**Ejecutado:** 2026-11-22 (ejecución inline secuencial — runtime Copilot)
**Requisitos:** REC-04 (D-15, D-16, D-17; contratos C-2 y datos del chip de 03-03)

## Resumen

La fase queda cubierta de punta a punta: pantalla **Decisiones** (/decisiones) con filtros por responsable/estado/intersección y paginación (D-15), consumiendo los campos RESUELTOS del DTO de lista (C-2 — el cliente nunca resuelve nombres ni fechas); chip "icono + palabra" en la celda Intersección del tablero con sub-línea resumen · v{n}, leyenda al pie y sin columnas nuevas (D-16, sketch 005); filtro rápido "Solo sin decisión" con aria-pressed y offset reseteado (D-17); y manuales actualizados con el flujo completo y la purga segura (restricción institucional).

## Tasks Completed

| Task | Name | Result |
|------|------|--------|
| 1 | Pantalla Decisiones (tracer TDD) | 7 pruebas (datos resueltos C-2, filtros con query params + offset, Limpiar filtros, vacíos con copies bloqueados, Ver → /evento/:id, enlace de navegación, error) |
| 2 | Chip de decisión + filtro rápido (TDD) | 5 pruebas (3 variantes de chip, sub-línea + versión, leyenda, solo_sin_decision=true en URL, backstop long-text con title) |
| 3 | Manuales de consulta y administración | Asserts de verificación OK (flujo, historial, filtro, marca simulada, 409, sin términos prohibidos) |

## Files Created

- `frontend/src/pages/Decisiones.tsx` + `frontend/src/pages/Decisiones.test.tsx`
- `frontend/src/components/ChipDecision.tsx`

## Files Modified

- `frontend/src/api/cliente.ts` — `DecisionFila`/`DecisionLista` (espejo exacto de DecisionListaDTO, C-2), `listarDecisiones`, constante espejo `ESTADOS_DECISION_FILTRO` (patrón FRANJAS), `solo_sin_decision` en `ParametrosPrioridades`
- `frontend/src/components/Layout.tsx` — enlace "Decisiones" entre Inicio y Administración (D-15)
- `frontend/src/App.tsx` — ruta /decisiones
- `frontend/src/components/TablaPrioridades.tsx` — chip en la celda Intersección + sub-línea con truncado elipsis+title (backstop)
- `frontend/src/components/FiltrosTablero.tsx` — control "Solo sin decisión" (props controladas)
- `frontend/src/pages/Tablero.tsx` — estado `soloSinDecision`, consulta con el parámetro, reset de offset, leyenda al pie
- `frontend/src/index.css` — `cp-chip` (dec/anu/sin), `cp-sublinea`, `cp-texto-truncado`, `cp-filtro-rapido` — tokens existentes
- `docs/manuales/consulta.md` — secciones "Decidir un caso", "Historial y anulación", "Consultar las decisiones"
- `docs/manuales/administracion.md` — sección "Purga con decisiones registradas" (409 + gestión)
- `frontend/src/pages/Eventо.tsx` — defensa ante respuestas sin `decisiones`/`fecha_hora` (unhandled error de la suite)

## Verification

- `npm --prefix frontend test -- --run src/pages/Decisiones.test.tsx src/pages/Tablero.test.tsx` → 36 passed
- `npm --prefix frontend test -- --run` → **63 passed** (6 archivos)
- `npm --prefix frontend run build` → ✓ built
- Asserts de manuales (Task 3): OK — flujo/historial/filtro/marca/409 presentes, cero términos prohibidos
- `uv run --directory backend pytest tests -q` → 89 passed (backend intacto)

## Deviations from Plan

- **[Rule 1 - código] Defensa de respuesta sin `decisiones`/`fecha_hora` en Evento.tsx:** la navegación "Ver" desde la memoria remonta la pantalla del evento; el stub del test de Decisiones responde `{}` y el formateo de fecha crasheaba (RangeError: Invalid time value, unhandled). Fix: guardas defensivas. Verificado: suite completa verde sin unhandled errors.
- **[Rule 1 - prueba] Stub de Decisiones consciente del filtro:** `estado=anulada` → página vacía, para que los tests de vacío-con-filtros ejerzan el camino real.

**Total deviations:** 2 auto-fixed. **Impact:** ninguno sobre el contrato — los copies bloqueados se usan literalmente.

## Nota de proceso (commits)

Por regla global del usuario, NO se ejecutan `git commit` ni `git add`: los cambios quedan en el working tree para revisión y commit manual.

## Issues Encountered

Ninguno pendiente.

## Next Phase Readiness

- Fase 3 completa: los manuales quedan listos para la UAT de fin de fase; la verificación humana (reproducción real del clip con velocidades y el recorrido de 5 pasos) se consolida en el UAT end-of-phase.
