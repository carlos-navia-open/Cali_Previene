---
phase: 02-motor-de-priorizaci-n-y-tablero
reviewed: 2026-11-20T18:00:00Z
depth: standard
files_reviewed: 22
files_reviewed_list:
  - backend/app/services/priorizacion.py
  - backend/app/routers/prioridades.py
  - backend/app/schemas/api.py
  - backend/app/main.py
  - backend/tests/test_priorizacion.py
  - backend/tests/test_api.py
  - frontend/src/api/cliente.ts
  - frontend/src/App.tsx
  - frontend/src/App.test.tsx
  - frontend/src/pages/Tablero.tsx
  - frontend/src/pages/Tablero.test.tsx
  - frontend/src/components/FiltrosTablero.tsx
  - frontend/src/components/IndicadoresMes.tsx
  - frontend/src/components/TablaPrioridades.tsx
  - frontend/src/components/PanelExplicacion.tsx
  - frontend/src/components/CoachMark.tsx
  - frontend/src/utils/formato.ts
  - frontend/src/utils/preferencias.ts
  - frontend/src/index.css
  - frontend/index.html
  - frontend/tsconfig.json
  - docs/manuales/consulta.md
findings:
  critical: 0
  warning: 2
  info: 3
  total: 5
  necessity: 0
status: issues_found
---

# Fase 2: Informe de revisión (cierre de fase)

**Revisado:** 2026-11-20 · **Profundidad:** standard · **Archivos revisados:** 22 · **Estado:** issues_found

## Resumen ejecutivo

Revisión adversarial de cierre de la Fase 2 (motor de priorización + tablero) sobre el WORKING TREE — la fase no tiene commits (regla del usuario: nunca `git commit`/`git add`), así que el scope proviene de los key-files de los 4 SUMMARY. Se revisó contra las decisiones D-01..D-18 de `02-CONTEXT.md`, el contrato visual del UI-SPEC y los ADR 0001/0003. Se leyó la rúbrica de necesidad (`necessity-review.md`): sin hallazgos de esa categoría. No se recibieron `<structural_findings>` ni evidencia de revisores externos.

**Verificado y sólido:**

- **Cascada PRIOR-01 en backend** (`priorizacion.py`): orden total paginable (prioritario → PET asc → recurrencia crítica desc → id asc), subconsulta correlacionada parametrizada, sin SQL con f-strings (T-1-01). El navegador NUNCA deriva severidad: `claseBanda`/`textoBanda` solo mapean el campo `banda` del backend (decisión de stack honrada).
- **Frontera Pydantic** (`schemas/api.py`, `routers/prioridades.py`): query params con `Query(ge/le)`, franja como `Literal`, `anio`+`mes` juntos o 422 en ambos endpoints; DTOs de salida tipados; indicadores nullable (sin datos ≠ cero, D-12).
- **Seguridad**: catch-all del SPA resuelve y valida `is_relative_to(_DIST)` (sin path traversal, `main.py:76-81`); `/media` vía `StaticFiles` de Starlette; sin secretos hardcodeados; sin `dangerouslySetInnerHTML`/`eval`; React escapa todo lo interpolado (sin XSS).
- **Contrato `/api/eventos` intacto** con guardia explícita en `test_api.py` (shape exacto de `EventoAPIDTO`, orden cronológico, paginación sin solapamiento).
- **localStorage con degradación silenciosa en AMBAS claves** (`preferencias.ts`), validación de shape, sin valores de autorización (T-02-05).
- **Fallo ruidoso del catálogo**: `ActorPrioritarioAusente` sin captura en el router (500 intencional y documentado).
- **Coherencia lista↔indicadores por construcción**: `_aplicar_filtros` compartido; desempate de franja crítica determinista.

**Preocupaciones principales (2 Warnings, 0 críticos):** el manual del funcionario conserva un ejemplo de la mini-frase de criterio en su formato LARGO pre-G-02-16, que ya no coincide con lo que la UI pinta; y el botón "Reintentar" del tablero solo reintenta lista+indicadores — un fallo de catálogos/periodos deja el tablero consultando SIN mes (ranking global, contradice D-09) y el reintento no repara los selectores.

**Notas de alcance:** el rendimiento queda fuera de alcance (v1). La ausencia de autenticación en `/admin` sigue aceptada por ADR 0002. `02-UI-SPEC.md` y `02-CONTEXT.md` son artefactos de planeación (excluidos por scope); del trío documental solo `docs/manuales/consulta.md` es producto y se revisó por coherencia con el código.

## Warnings

### WR-01: El manual muestra la mini-frase de criterio en el formato largo retirado (pre-G-02-16)

**File:** `docs/manuales/consulta.md:79-81`
**Issue:** El manual ejemplifica la mini-frase visible bajo la intersección como `"Prioritario: motociclista · PET 0,74 s · 12 crítico(s) en la intersección · octubre 2026"`. Ese formato largo fue RETIRADO por la enmienda D-13 (G-02-16): el backend sirve EXACTAMENTE `criterio = "Prioritario: {actor} · PET {pet} s"` (`priorizacion.py:417`, afirmado por igualdad exacta en `test_priorizacion.py`) y la tabla lo pinta sin transformar (`TablaPrioridades.tsx:113`); la recurrencia vive como número aparte en el panel y el periodo en la pill del encabezado. El funcionario que lea el manual buscará datos (críticos, mes) que no están en la fila — documentación que contradice la UI es un defecto de coherencia, y el manual es el contrato de operación para ENRUTA.
**Fix:** Actualizar el ejemplo del bullet a la forma corta vigente y reubicar la mención de recurrencia/periodo:

```markdown
- **Intersección** con la **mini-frase de criterio** siempre visible debajo
  (ej.: "Prioritario: motociclista · PET 0,74 s"). La **recurrencia de
  críticos** y el **periodo** se leen en el panel de explicación del evento.
```

### WR-02: "Reintentar" no reintenta los catálogos y deja el tablero consultando sin mes (D-09)

**File:** `frontend/src/pages/Tablero.tsx:115-137,280`
**Issue:** Si `Promise.all` de catálogos falla (cualquiera de `/api/intersecciones`, `/api/actores`, `/api/periodos`), el `catch` de `cargarCatalogos` marca error y deja los TRES catálogos vacíos con `catalogosListos=true` (líneas 132-134). El efecto de datos entonces consulta una vez SIN periodo (`periodos.length === 0` pasa el guard de la línea 183) y el backend responde el ranking GLOBAL de todos los meses — violando el contrato D-09 ("la UI siempre envía mes") mientras el selector dice "Sin meses cargados" y la pill del mes desaparece. El botón "Reintentar" (línea 280) solo re-ejecuta `cargarDatos` (lista+indicadores): aunque el backend se recupere, los selectores de filtro y el selector de mes siguen vacíos hasta un reload completo de la página. Estado degradado persistente y no reparable desde la UI.
**Fix:** Extraer `cargarCatalogos` a un `useCallback` y hacer que "Reintentar" repare el origen del fallo — reintentar catálogos cuando `periodos.length === 0` (o siempre ambos):

```tsx
const reintentar = useCallback(() => {
  if (periodos.length === 0) void cargarCatalogos(); // repara selector de mes/filtros
  void cargarDatos();
}, [cargarCatalogos, cargarDatos, periodos.length]);
```

Alternativa mínima: en el guard del efecto de datos, no consultar sin mes cuando la BD podría tener datos — mantener `prioridades === null` (spinner) hasta que `/api/periodos` responda, y reintentar catálogos desde el botón.

## Info

### IN-01: Import de `HTTPException` dentro del handler del catch-all

**File:** `backend/app/main.py:73`
**Issue:** `from fastapi import HTTPException` se ejecuta dentro de `spa()` en cada ruta no emparejada (cada 404 del SPA). El módulo ya importa de `fastapi` en la cabecera; el import local es innecesario y confunde la lectura del guard de seguridad.
**Fix:** Subir `HTTPException` al import del módulo (`from fastapi import FastAPI, HTTPException`) y eliminar la línea 73.

### IN-02: Regla de prioridad duplicada entre el CASE SQL y el flag del DTO

**File:** `backend/app/services/priorizacion.py:196,415`
**Issue:** La regla "¿es actor prioritario?" existe en dos lugares del mismo archivo: el `case(...)` del ORDER BY (línea 196) y la comparación Python `evento.actor_principal_id == id_prioritario` de `_dto` (línea 415). Si alguien cambia una y no la otra, el `rank`/orden y la bandera `es_actor_prioritario` expuesta al tablero discreparían — exactamente el tipo de divergencia que la auditoría de la cascada debe impedir.
**Fix:** Dejar la invariante explícita en un comentario cruzado en ambas líneas ("mantener sincrónico con `_dto`" / "debe replicar el CASE del ORDER BY"), o derivar la bandera del DTO de la misma expresión CASE proyectándola como columna (`es_prioritario.label("es_prioritario")`) y leyéndola de la fila.

### IN-03: Literal "Cargando eventos…" duplicado en dos componentes

**File:** `frontend/src/pages/Tablero.tsx:305` y `frontend/src/components/IndicadoresMes.tsx:43`
**Issue:** El mismo literal de usuario vive en dos componentes; la convención del proyecto es literales centralizados (patrón de `AVISO_FUENTE_LIMITACIONES` como constante de módulo en 02-04). Una futura edición de copy en un solo lugar divergiría la UI.
**Fix:** Exportar una constante compartida (p. ej. `TEXTO_CARGANDO = "Cargando eventos…"` desde `utils/formato.ts` o un módulo de literales) y usarla en ambos spinners.

---

_Revisado: 2026-11-20T18:00:00Z_
_Revisor: the agent (gsd-code-reviewer)_
_Profundidad: standard_
