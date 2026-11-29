---
phase: quick-261126-h12
verified: 2026-11-26T20:53:22Z
status: passed
score: 7/7 must-haves verified
covered_files:
  - ".planning/quick/261126-h12-ajuste-1-agregar-peat-n-a-los-datos-simulados-y-activar-prio/261126-h12-PLAN.md"
  - ".planning/quick/261126-h12-ajuste-1-agregar-peat-n-a-los-datos-simulados-y-activar-prio/261126-h12-SUMMARY.md"
  - "backend/app/providers/simulado_cgm.py"
  - "backend/app/services/generador.py"
  - "backend/app/services/priorizacion.py"
  - "backend/tests/test_api.py"
  - "backend/tests/test_calibracion.py"
  - "backend/tests/test_ejecucion.py"
  - "backend/tests/test_priorizacion.py"
  - "backend/tests/test_recomendaciones.py"
  - "backend/tests/test_tracer.py"
  - "frontend/src/App.test.tsx"
  - "frontend/src/components/IndicadoresMes.tsx"
  - "frontend/src/components/TablaPrioridades.tsx"
  - "frontend/src/pages/Evento.test.tsx"
  - "frontend/src/pages/RegistroEjecucion.test.tsx"
  - "frontend/src/pages/Tablero.test.tsx"
covered_digest: "v4:sha256:e88217b04770f05c84c7c78e3a11d452434cc2a6b2ea60c73646721485786e70"
behavior_unverified: 0
overrides_applied: 0
---

# Quick 261126-h12: Ajuste 1 — agregar Peatón a los datos simulados y activar priorización peatón primero — Verification Report

**Item Goal:** Agregar "Peatón" a los datos simulados (PET 0,59 s Calle 25 - Av. 2N, 0,90 s resto, volumen ≈ 8 %, peso 0,8) y activar priorización peatón primero (ACTOR_PRIORITARIO, criterios derivados del actor, tarjeta "Eventos con actor prioritario", causa "Prioridad de vía" para peatón; actualizar tests).
**Verified:** 2026-11-26T20:53:22Z
**Status:** passed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
| --- | ------- | ---------- | -------------- |
| 1 | Proveedor simulado entrega "Peatón" como séptimo actor (peso 0,8) y una fila sintética por intersección×periodo (PET 0,59 s Calle 25 - Avenida 2N, 0,90 s resto, volumen ≈ 8 % del vehicular), sin editar el JSON original y conservando la marca de simulado | ✓ VERIFIED | `backend/app/providers/simulado_cgm.py:38-47` constantes `ACTOR_PEATON="Peatón"`, `PESO_PEATON=0.8`, `INTERSECCION_EVIDENCIA_PEATON="Calle 25 - Avenida 2N"`, `PET_PEATON_EVIDENCIA=0.59`, `PET_PEATON_RESTO=0.90`, `FRACCION_VOLUMEN_PEATON=0.08`; `cargar_actores()` agrega el séptimo actor (línea 109); `cargar_agregados()` agrega una fila por celda con `volumen=max(1, round(0.08×vehicular))`, ttc condicional por intersección, `velocidad_kmh=None` (líneas 145-171); JSON original sin modificación (`git status --porcelain` no lo lista); marca `es_simulado` a nivel evento intacta (test_tracer: `all(e.es_simulado)`). Tests: `test_tracer.py::test_proveedor_produce_5_intersecciones_y_7_actores`, `test_proveedor_carga_agregados_incluido_promedio` (105 celdas), `test_proveedor_agrega_fila_sintetica_de_peaton_por_celda`, `test_calibracion.py::test_fila_sintetica_de_peaton_por_celda_con_supuestos_documentados` |
| 2 | La cascada prioriza primero los eventos con Peatón como actor principal (ACTOR_PRIORITARIO = "Peatón"); cascada y chip intactos | ✓ VERIFIED | `backend/app/services/priorizacion.py:62` `ACTOR_PRIORITARIO = "Peatón"` con comentario citando el memo del 2026-11-26; `_actor_prioritario() -> tuple[int, str]` (línea 189) resuelve id+nombre por nombre exacto con fallo ruidoso `ActorPrioritarioAusente`; la cascada (prioritario → PET asc → recurrencia → id) no cambió — `test_priorizacion.py::test_la_decision_no_reordena_la_cascada` usa `ids_catalogo["Peatón"]` y pasa |
| 3 | El criterio se deriva del actor real: "Prioritario: peatón · PET …" en tablero y detalle, sin actores escritos a mano | ✓ VERIFIED | `_dto()` (priorizacion.py:547-568): `actor_texto = (nombre_prioritario or ACTOR_PRIORITARIO).lower()` → `criterio = f"Prioritario: {actor_texto} · PET {pet_con_coma(...)} s"`; `detalle_evento()` (líneas 732-737): usa `actor_principal.nombre.lower()` del JOIN; `prioridades()` obtiene `(id, nombre)` una vez (línea 251) y pasa `nombre_prioritario` a `_dto` (línea 357). Test exacto: `test_priorizacion.py:303` `assert fila["criterio"] == "Prioritario: peatón · PET 0,74 s"` |
| 4 | Peatón como actor principal genera causa "Prioridad de vía" en el generador | ✓ VERIFIED | `backend/app/services/generador.py:117-140`: `_ACTOR_PEATON = "Peatón"`; `causa_para()` devuelve `CAUSE_PRIORIDAD` para actor principal en `(_ACTOR_MOTOCICLETTE, _ACTOR_PEATON)` — exactamente `assert causa_para("Peatón", 13) == CAUSE_PRIORIDAD` en `test_recomendaciones.py:194` (hora 13 aísla la regla del actor de la de iluminación); `CAUSE_PRIORIDAD` proviene de seed_catalogos (fuente única) |
| 5 | La tarjeta dice "Eventos con actor prioritario" y el tooltip del rank describe la regla con el actor prioritario genérico | ✓ VERIFIED | `frontend/src/components/IndicadoresMes.tsx:15` `motociclistas: "Eventos con actor prioritario"` (campo de API `eventos_con_motociclista` sin renombrar — `backend/app/schemas/api.py:104` intacto, contrato de API preservado); `frontend/src/components/TablaPrioridades.tsx:19` tooltip `"Posición según la regla de priorización: actor prioritario primero, luego PET de menor a mayor."` — ya no nombra al actor del piloto anterior |
| 6 | Suite backend verde y specs frontend afectados verdes (los 2 rojos preexistentes de Fase 5 sin tocar) | ✓ VERIFIED | Ejecutado por el verificador: `uv run pytest tests -q` → **144 passed** (277 s; incluye los 139 del resumen + tests de ítems h13/h14/h15 posteriores del lote); `npx vitest run src/pages/{Tablero,Evento,RegistroEjecucion}.test.tsx` → **56 passed**; `npx vitest run src/App.test.tsx -t "renderiza el tablero"` → **1 passed, 2 skipped** (smoke /admin rojo preexistente sin tocar); `npm run build` → TypeScript compila sin errores |
| 7 | Ningún cambio se registra en git: todo permanece en el working tree | ✓ VERIFIED | `git rev-parse HEAD` → `165f141` (sin commits nuevos); `git diff --cached --name-only` → **0 archivos** (índice vacío, sin staging); 38 archivos en working tree sin staging |

**Score:** 7/7 truths verified (0 present, behavior-unverified)

### Required Artifacts

| Artifact | Expected | Status | Details |
| -------- | -------- | ------ | ------- |
| `backend/app/providers/simulado_cgm.py` | Peatón sintético con constantes con nombre | ✓ VERIFIED | Sustantivo (constant + lógica en cargar_actores/cargar_agregados) y conectado (get_proveedor → ingesta → generador) |
| `backend/app/services/generador.py` | Regla de causas ampliada a Peatón | ✓ VERIFIED | `_ACTOR_PEATON` en la partición de `causa_para`; usado por `_generar_eventos_actor` (línea 380) |
| `backend/app/services/priorizacion.py` | ACTOR_PRIORITARIO="Peatón", criterio derivado | ✓ VERIFIED | Constante + `_actor_prioritario()` + `_dto`/`detalle_evento` derivando el texto del catálogo |
| `backend/tests/test_tracer.py` | 7 actores, 105 celdas, aserciones Peatón | ✓ VERIFIED | Líneas 38-78: conteo 7/105, fila por celda, ttc 0,59/0,90, peso 0,8, volumen ≈ 8 % ± 1 |
| `backend/tests/test_api.py` | Catálogo API con 7 actores y peso 0,8 | ✓ VERIFIED | Líneas 54-58: `len(cuerpo_act) == 7`, `por_nombre["Peatón"] == 0.8` |
| `backend/tests/test_calibracion.py` | Prueba determinista de la fila de Peatón | ✓ VERIFIED | `test_fila_sintetica_de_peaton_por_celda_con_supuestos_documentados` (líneas 317-355) |
| `backend/tests/test_recomendaciones.py` | causa_para("Peatón") == CAUSE_PRIORIDAD | ✓ VERIFIED | Líneas 186-194: ciclo de 7 actores + aserto exacto |
| `backend/tests/test_priorizacion.py` | Escenarios con Peatón como prioritario | ✓ VERIFIED | Cascada, orden total, rank/paginación, actor ausente, criterio exacto, filtros e indicadores con `ids_catalogo["Peatón"]` |
| `backend/tests/test_ejecucion.py` | (auto-fix) catálogo artesanal trae Peatón | ✓ VERIFIED | Líneas 82-84: helper garantiza "Peatón" peso 0,8 en el catálogo de prueba |
| `frontend/src/components/IndicadoresMes.tsx` | Tarjeta "Eventos con actor prioritario" | ✓ VERIFIED | TITULOS.motociclistas actualizado; campo API sin renombrar |
| `frontend/src/components/TablaPrioridades.tsx` | Tooltip genérico | ✓ VERIFIED | Tooltip con "actor prioritario primero" |
| `frontend/src/App.test.tsx` | Mocks/aserciones con "Prioritario: peatón" | ✓ VERIFIED | Líneas 44, 154 |
| `frontend/src/pages/Tablero.test.tsx` | Criterios peatón + aserción tarjeta | ✓ VERIFIED | Líneas 24, 135, 190, 468 |
| `frontend/src/pages/Evento.test.tsx` | Criterio peatón en mock y aserción | ✓ VERIFIED | Líneas 29, 329 |
| `frontend/src/pages/RegistroEjecucion.test.tsx` | Criterio peatón | ✓ VERIFIED | Línea 30: "Prioritario: peatón · PET 1,20 s" |

### Key Link Verification

| From | To | Via | Status | Details |
| ---- | --- | --- | ------ | ------- |
| `simulado_cgm.py` (fila sintética de Peatón) | `generador.py` | Reparto proporcional por volumen, elegibles = ttc > 0 | ✓ WIRED | La fila entra a `cargar_agregados()` → `generar()` sin cambio de algoritmo; eventos de Peatón nacen alrededor de 0,59/0,90 s |
| `priorizacion.ACTOR_PRIORITARIO = "Peatón"` | `_dto` y `detalle_evento` | `_actor_prioritario() -> (id, nombre)` | ✓ WIRED | Nombre resuelto del catálogo en una consulta; interpolado en minúsculas en ambos criterios |
| `generador.causa_para("Peatón")` | `CAUSE_PRIORIDAD` de seed_catalogos | Import de fuente única | ✓ WIRED | `generador.py:42` importa `CAUSE_PRIORIDAD` del seed; `assert causa_para("Peatón", 13) == CAUSE_PRIORIDAD` pasa |
| `IndicadoresMes.tsx` (etiqueta) | Backend `eventos_con_motociclista` | Campo de API sin renombrar, solo rótulo | ✓ WIRED | `backend/app/schemas/api.py:104` conserva el campo; el rótulo visible cambia en el frontend |

### Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
| -------- | ------------- | ------ | ------------------ | ------ |
| `simulado_cgm.py` | fila de Peatón | Constantes de módulo sobre el JSON jun-ago (fuente simulada marcada) | Sí (datos simulados por diseño, marcados es_simulado=true) | ✓ FLOWING |
| `priorizacion.py` | criterio | Nombre real del ActorVial resuelto por JOIN/consulta | Sí | ✓ FLOWING |
| `IndicadoresMes.tsx` | tarjeta | `indicadores.eventos_con_motociclista` del backend | Sí | ✓ FLOWING |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
| -------- | ------- | ------ | ------ |
| Suite backend completa | `uv run pytest tests -q` | 144 passed, 1 warning (277 s) | ✓ PASS |
| Specs frontend de páginas | `npx vitest run src/pages/Tablero.test.tsx src/pages/Evento.test.tsx src/pages/RegistroEjecucion.test.tsx` | 3 files, 56 passed | ✓ PASS |
| Test de tablero de App.test (esquivando smoke /admin preexistente) | `npx vitest run src/App.test.tsx -t "renderiza el tablero"` | 1 passed, 2 skipped | ✓ PASS |
| Build TypeScript | `npm run build` | ✓ built in 1.34 s, sin errores | ✓ PASS |
| Sin staging/commit | `git diff --cached --name-only` + `git rev-parse HEAD` | 0 staged; HEAD 165f141 sin commits nuevos | ✓ PASS |

### Requirements Coverage

No requirement IDs declared in the plan (`requirements: []`) — quick-batch item; goal verified goal-backward above.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
| ---- | ---- | ------- | -------- | ------ |
| (ninguno) | — | — | — | Sin TBD/FIXME/XXX/HACK/PLACEHOLDER en los archivos modificados del ítem; sin stubs ni retornos vacíos nuevos |

### Human Verification Required

Ninguno. Los datos de Peatón son simulados y están marcados como tales (`es_simulado=true`, fuente con marca "(simulada)") — verificado en código y por `test_tracer.py`. La experiencia visual de la tarjeta y el tooltip está cubierta por los specs frontend ejecutados (Tablero.test aserta la tarjeta y el criterio en el DOM renderizado).

### Gaps Summary

Sin brechas. El objetivo del ítem se logra en el código: (1) el proveedor simulado entrega 7 actores y 105 celdas con la fila sintética de Peatón con los supuestos documentados como constantes con nombre, sin editar el JSON original; (2) la cascada prioriza Peatón primero con fallo ruidoso si el catálogo no lo trae; (3) los criterios de tablero y detalle se derivan del nombre real del catálogo; (4) Peatón como actor principal produce causa "Prioridad de vía"; (5) la tarjeta y el tooltip quedaron coherentes sin romper el contrato de API; (6) backend 144/144, frontend 57/57 afectados, build TS limpio; (7) todo en el working tree — HEAD intacto en 165f141 e índice vacío.

Nota de contexto: los ítems h13/h14/h15 del lote se ejecutaron después sobre el mismo árbol; sus cambios (indicadores/recurrencia, efecto de intervención, seeding iniesta.py) coexisten con este ajuste y no se atribuyen a h12 — la suite de 144 tests refleja el árbol compartido y está verde.

---

_Verified: 2026-11-26T20:53:22Z_
_Verifier: the agent (gsd-verifier)_
