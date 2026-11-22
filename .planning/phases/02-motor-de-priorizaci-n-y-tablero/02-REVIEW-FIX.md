---
phase: 02-motor-de-priorizaci-n-y-tablero
iteration: 1
fix_scope: all
findings_in_scope: 11
findings_fixed: 11
findings_deferred: 0
status: clean
date: 2026-11-20
---

# Fase 2: Informe de correcciones (REVIEW-FIX)

**Fecha:** 2026-11-20 · **Ámbito:** all (4 warnings + 7 infos) · **Resultado:** 11/11 corregidos, 0 diferidos · **Estado:** clean

**Nota de proceso:** el agente corrector aplicó las correcciones de código y murió antes de escribir este informe; el orquestador verificó cada hallazgo contra el código vigente, corrigió dos pruebas afectadas por el nuevo orden de carga (WR-01) y ejecutó las suites completas. Sin `git commit` ni `git add` — todo quedó en el working tree (regla global del usuario, `commit_docs: false`).

## Evidencia de pruebas

| Suite | Comando | Resultado |
|-------|---------|-----------|
| Backend | `backend\.venv\Scripts\python.exe -m pytest backend/tests -q` | **54 passed** (1 warning benigno de deprecación de starlette), 167 s |
| Frontend | `npm test -- --run` (vitest, en `frontend/`) | **34 passed** (4 archivos), 11 s |

## Correcciones por hallazgo

### WR-01 — Carrera de respuestas en el tablero · CORREGIDO
- **Archivos:** `frontend/src/pages/Tablero.tsx` · `frontend/src/pages/Tablero.test.tsx`
- **Cambio:** (1) gate de catálogos — el efecto de datos no corre hasta `catalogosListos`; con meses con datos, no se pide nada sin periodo (`if (filtros.anio === null) return` vía la condición del efecto), eliminando la tanda inicial sin periodo; (2) guard de vigencia `solicitudVigente = useRef(0)` — cada `cargarDatos` incrementa el id y solo la solicitud vigente aplica `setPrioridades`/`setIndicadores`/`setError`; respuestas obsoletas se descartan en éxito, error y `finally`.
- **Pruebas:** nueva prueba "carga inicial presenta 'Cargando eventos…' (WR-01)" que afirma que la tanda 1 son SOLO catálogos y la tanda 2 va con `mes=10`.

### WR-02 — Paginación real · CORREGIDO
- **Archivos:** `frontend/src/pages/Tablero.tsx` · `frontend/src/pages/Tablero.test.tsx`
- **Cambio:** `EVENTOS_POR_PAGINA = 25`, `offset` en `Filtros` (reiniciado al cambiar mes/filtros), componente `Pagination` de react-bootstrap debajo de la tabla (UI-SPEC paso 8) con First/Prev/rango con elipsis/Next/Last y `data-testid="paginacion"`; helper `rangoPaginas` con ventana de 7 páginas.

### WR-03 — Fijación singular coherente con aria-pressed · CORREGIDO
- **Archivo:** `frontend/src/pages/Tablero.tsx`
- **Cambio:** `alternarFijado` usa el comportamiento contractual singular de D-17: `fijadas.includes(id) ? [] : [id]` — fijar B reemplaza a A; una sola estrella encendida = un solo filtro efectivo. La restauración de `leerFijadas()` toma la última del array persistido (tolera datos viejos multi-fijados).

### WR-04 — "Limpiar filtros" ya no destruye la fijación · CORREGIDO
- **Archivo:** `frontend/src/pages/Tablero.tsx`
- **Cambio:** `limpiarFiltros` restablece solo los filtros de consulta; el filtro de intersección vuelve a la fijación vigente (`fijadas[0] ?? null`) y localStorage `cp:intersecciones-fijadas` queda intacto (D-18).

### IN-01 — Formato centralizado y código muerto · CORREGIDO
- **Archivos:** `frontend/src/components/IndicadoresMes.tsx` · `frontend/src/components/TablaPrioridades.tsx` · `frontend/src/utils/formato.ts`
- **Cambio:** `petTexto` eliminado — `formatoPet` (Intl) formatea el PET mínimo del mes; mapa local de etiquetas de franja eliminado — se usa `etiquetaFranja` de `utils/formato.ts`; `TOOLTIP.franja` eliminado de `TablaPrioridades` (la tabla no tiene columna Franja).

### IN-02 — Mojibake en comentarios de test_priorizacion.py · CORREGIDO
- **Archivo:** `backend/tests/test_priorizacion.py` (líneas 258 y 282)
- **Cambio:** reescritos con UTF-8 correcto ("explicación auditable", "datos simulados — sin confianza calculada"); verificado: sin caracteres U+FFFD en el archivo.

### IN-03 — Pill del mes en "Resumen de indicadores" · CORREGIDO
- **Archivos:** `frontend/src/components/IndicadoresMes.tsx` · `frontend/src/pages/Tablero.tsx`
- **Cambio:** nueva prop `etiquetaMes`; pill `data-testid="pill-mes"` junto al título (UI-SPEC paso 3).

### IN-04 — Frontera tipada estricta en el cliente · CORREGIDO
- **Archivo:** `frontend/src/api/cliente.ts`
- **Cambio:** `franja?: FranjaValor` en `ParametrosPrioridades` y `banda: Banda` en `Prioridad` — las uniones ya definidas por el propio código ahora tipan la frontera API.

### IN-05 — Updater de setFijadas puro · CORREGIDO
- **Archivo:** `frontend/src/pages/Tablero.tsx`
- **Cambio:** el cálculo de `nuevas` sale del updater (calculado desde el estado `fijadas` vigente); `guardarFijadas` y `setFiltros` son sentencias normales que se ejecutan una sola vez — seguro bajo StrictMode/renderizado concurrente.

### IN-06 — hourCycle h23 · CORREGIDO
- **Archivo:** `frontend/src/utils/formato.ts`
- **Cambio:** `hour12: false` → `hourCycle: "h23"` en `Intl.DateTimeFormat` — la medianoche renderiza "00:xx" en cualquier motor.

### IN-07 — Pruebas D-08 fusionadas · CORREGIDO
- **Archivo:** `frontend/src/pages/Tablero.test.tsx`
- **Cambio:** una sola prueba "estado BD vacía: copy contractual, enlace a administración y sin Limpiar filtros (D-08, IN-07)" con las tres afirmaciones (copy, enlace `/admin`, ausencia de "Limpiar filtros" — Pitfall 9).

## Ajuste colateral de pruebas (secuela del fix WR-01)

Dos pruebas quedaron obsoletas frente al nuevo orden de carga y se corrigieron en `Tablero.test.tsx`:
1. **"muestra los cuatro indicadores, la pill del mes y el chip" (IN-03):** esperaba las tarjetas tras el título de la sección, que está presente desde el primer render; ahora espera la primera tarjeta de datos (`findByText(/Eventos críticos del mes/i)`).
2. **Backstop "nombre largo íntegro":** `findAllByText` resolvía con la única aparición de la fila de tabla antes de que llegara la tarjeta de indicadores; ahora espera ambas apariciones con `waitFor`.

No hay cambios de comportamiento de producto en este ajuste — solo sincronización de aserciones con la secuencia catálogos → datos del fix WR-01.

## Hallazgos no abordados

Ninguno — los 11 hallazgos del ámbito `all` quedaron corregidos.
