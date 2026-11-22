# Phase 2: Motor de priorización y tablero - Research

**Researched:** 2026-11-18
**Domain:** Motor de priorización en backend (FastAPI + SQLAlchemy 2.0 + SQLite) y tablero de prioridades en frontend (React 19 + react-bootstrap 2.10)
**Confidence:** HIGH (todo el dominio es código propio verificado; sin dependencias externas nuevas)

## Summary

La Fase 2 convierte el placeholder `Inicio.tsx` en el tablero (pantalla 1) y añade el motor de priorización al backend. **No se instala ningún paquete nuevo**: el backend ya tiene FastAPI/SQLAlchemy/Pydantic v2 y el frontend ya tiene react-bootstrap 2.10.10, react-router-dom 7 y vitest (instalados en Fase 1). El trabajo es (1) un servicio + endpoint backend que ordena por la cascada PRIOR-01 y agrega los indicadores del mes, y (2) la pantalla del tablero según el contrato visual ya aprobado en `02-UI-SPEC.md` y el skill `sketch-findings-movial`.

Los cimientos ya existen y están verificados en el código: el índice `ix_evento_actor_principal_pet` fue creado "exactamente para esta fase" (D-17 de Fase 1), `/api/eventos` ya pagina con offset/limit y filtra por intersección/actor/fechas con el manejo inclusivo de medianoche (IN-08), y `es_simulado` por evento alimenta el mensaje "DATOS SIMULADOS" (D-12). La cascada se implementa como `ORDER BY` en SQL: bandera de actor prioritario (motociclista) desc, PET asc, y recurrencia (conteo de eventos críticos PET < 1 s de la intersección en el periodo) como desempate/subconsulta correlacionada — decisión que el contexto deja a discreción del agente porque los PET con decimales casi nunca empatan.

Los riesgos mayores son de detalle, no de arquitectura: el filtro de franja horaria cruza medianoche (noche = 18–6 h), el filtro por hora debe usar `func.extract("hour", …)` (portable SQLite→PostgreSQL, ADR 0001), los clips descargados son `.ogv` (Theora) que Safari no reproduce, y hay DOS estados vacíos distintos (BD sin eventos vs. filtros sin resultados) con copy bloqueado. El test smoke `App.test.tsx` afirma "Bienvenido a Cali Previene" y debe actualizarse al reemplazar `Inicio.tsx`.

**Primary recommendation:** Crear `services/priorizacion.py` + `routers/prioridades.py` con `GET /api/prioridades` (lista cascada paginada, enriquecida con banda y recurrencia calculadas en backend), `GET /api/indicadores` (los 4 indicadores + franja crítica, recalculados por mes y filtros) y `GET /api/periodos` (meses con datos); en frontend reemplazar `Inicio.tsx` por `Tablero.tsx` con componentes propios, extender `api/cliente.ts` y aplicar los tokens del tema del skill a `index.css` + fuentes Google en `index.html`.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

- **D-01:** Una prioridad = **un evento nearness concreto**. NO tarjetas por intersección como el PMV.
- **D-02:** El tablero es **una sola lista** ordenada por la regla cascada y paginada. No hay sección "Top 10" separada ni pestañas. Los filtros re-filtran esa lista manteniendo el orden cascada dentro del resultado filtrado.
- **D-03:** La ruta `/` (Inicio) **se convierte en el tablero**, con un encabezado breve de bienvenida/marca arriba. El texto de bienvenida actual de `Inicio.tsx` desaparece o se reduce.
- **D-04:** Al hacer clic en una tarjeta se abre un **panel de detalle en la misma página** (explicación completa + vista previa del video). La pantalla de decisión completa llega en Fase 3.
- **D-05:** La tarjeta muestra el **PET como cifra titular grande con color por bandas**: Crítico < 1 s (rojo), Alto 1–3 s (naranja), Moderado 3–5 s (amarillo).
- **D-06:** Las bandas 1/3/5 s se usan **desde Fase 2**; los umbrales configurables (COMP-03) se construyen en Fase 4. El umbral 1 s es el propio de la plataforma CGM; 3/5 s siguen [POR VALIDAR] con Observatorio/ENRUTA.
- **D-07:** Evento **sin video**: aviso "Video no disponible para este evento" en el lugar del video.
- **D-08:** Si la BD no tiene eventos: mensaje "No se han presentado eventos en las intersecciones. Verifique que la base de datos esté correctamente enlazada y cargada." + botón de acceso a `/admin`.
- **D-09:** El ranking y la recurrencia consideran un **periodo seleccionable por mes**. Al entrar se muestra el **mes más reciente con datos**, con el selector de mes **siempre visible y destacado**.
- **D-10:** La **franja horaria (mañana/tarde/noche) es filtro del tablero** en Fase 2.
- **D-11:** **Mini-resumen de horas críticas**: texto destacado con la franja más crítica del periodo/filtro actual. Un dato, sin gráficas.
- **D-12:** **NO hay nivel de confianza calculado ni insignia Alto/Medio/Bajo.** La honestidad es un mensaje **"Datos simulados"** que lee `es_simulado` por evento.
- **D-13:** PRIOR-02 se cumple con: **fuente + periodo (mes) + criterio aplicado + mensaje "Datos simulados"** (+ limitaciones si aplica).
- **D-14:** Lenguaje **no técnico**: "casi-accidente" (no "near-miss"), PET en segundos con decimales con coma (0,74 s), bandas "crítico/alto/moderado". NUNCA el término "KPI" (bloqueado por la usuaria en sketches).
- **D-15:** Ubicación de la explicación completa → **RESUELTO por sketch** (panel centrado sobre máscara, ver 02-UI-SPEC.md).
- **D-16:** KPIs → **RESUELTO por sketch**: 4 indicadores del mes (eventos críticos PET < 1 s, PET mínimo, intersección más crítica, eventos con motociclista).
- **D-17:** **Fijar = filtrar**: fijar una intersección hace que el tablero muestre solo esa intersección.
- **D-18:** La fijación persiste **en el navegador (localStorage)** — cada funcionario tiene sus intersecciones fijadas; sin login en Fase 2.

### the agent's Discretion

- Diseño del endpoint del motor (ej: `/api/prioridades` vs extender `/api/eventos` con orden por prioridad) y dónde vive la lógica de la cascada (servicio backend, sin lógica de priorización en el navegador — decisión de stack ya fijada).
- Interpretación práctica del desempate por recurrencia a nivel SQL/ORM (los PET con decimales casi nunca empatan exactamente; la recurrencia puede mostrarse como dato de la explicación).
- Mecánica de paginación (offset/limit ya existe en `/api/eventos`) y caching si se necesita.
- Cálculo del "mes más reciente con datos" (query vs. metadatos de ingesta).

### Deferred Ideas (OUT OF SCOPE)

- Sketches HTML del tablero (S-01..S-05) — **ya resueltos**: consolidados en `02-UI-SPEC.md` y el skill `sketch-findings-movial`.
- Cómo opera exactamente la recurrencia en el orden (empates de PET casi imposibles con decimales) — a discreción del agente; la recurrencia queda como dato explicativo del top.
- Mini-gráficas / análisis visual de franjas horarias — fuera de esta fase.
- Reportes de "horas más críticas" como entregable propio.
- Configurabilidad de umbrales de bandas (COMP-03) — Fase 4.
- Pantalla de decisión completa desde el panel de detalle — Fase 3.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| PRIOR-01 | Orden en cascada: motociclista primero, luego PET ascendente, desempate por recurrencia (eventos críticos PET < 1 s de la intersección en el periodo) | Patrón SQL de cascada (CASE + ORDER BY + subconsulta correlacionada) en "Architecture Patterns"; índice `ix_evento_actor_principal_pet` ya existe [VERIFIED: backend/app/models/evento.py:16-18] |
| PRIOR-02 | Cada prioridad explica su criterio: fuente, periodo, criterio, nivel de confianza y limitaciones | D-12/D-13 lo materializan: "DATOS SIMULADOS" (lee `es_simulado`) + fuente + periodo + criterio + recurrencia; el endpoint devuelve los campos; el copy exacto está bloqueado en 02-UI-SPEC.md |
| PRIOR-03 | Vista completa priorizada con filtros grandes y simples (intersección, actor vial, periodo) y opción de "fijar" | Filtros reutilizan el patrón de `routers/eventos.py` + filtro de franja con `func.extract`; fijar = filtro persistente en localStorage (D-17/D-18) |
| PRIOR-04 | El usuario identifica la prioridad principal sin ayuda y explica por qué | Cascada visible en el orden (mini-frase de criterio siempre visible), tooltips educativos bloqueados, coach-mark de primera visita — todo en 02-UI-SPEC.md |
</phase_requirements>

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Regla de cascada (motociclista → PET → recurrencia) | API / Backend (servicio) | — | Decisión de stack fijada: "Motor de priorización en el backend, no en el navegador — las reglas deben ser auditables y ajustables sin tocar UI" [VERIFIED: copilot-instructions.md, sección Stack] |
| Bandas de severidad (crítico/alto/moderado) | API / Backend (servicio) | Frontend (solo pinta la banda recibida) | COMP-03 hará los umbrales configurables en Fase 4 — si el backend calcula la banda, esa fase no toca UI (D-06) |
| Recurrencia (críticos por intersección en el periodo) | API / Backend (subconsulta SQL) | Frontend (solo la muestra en la explicación) | Es parte de la regla PRIOR-01 y de la explicación PRIOR-02 — dato, no decoración |
| Indicadores del mes (4) + franja crítica | API / Backend (agregación SQL) | Frontend (tarjetas del sketch 003) | "Los 4 se recalculan al cambiar mes o filtros — nunca cifras globales" [VERIFIED: 02-UI-SPEC.md]; agregación de datos pertenece al backend |
| Meses con datos / mes más reciente | API / Backend (query) | Frontend (selector y estado inicial) | Fuente de verdad = eventos en BD; el frontend solo elige el primero |
| Filtros (intersección, actor, franja, mes) | API / Backend (WHERE) | Frontend (controles y estado) | Pydantic valida la frontera; SQLAlchemy parametriza (T-1-05) |
| Fijar intersecciones (D-17/D-18) | Browser / Client (localStorage) | Backend (recibe el filtro resultante) | "La fijación en localStorage es frontend puro — no toca backend (D-18)" [VERIFIED: 02-CONTEXT.md, Integration Points] |
| Coach-mark de primera visita | Browser / Client (localStorage) | — | Bandera de "ya visto", una sola vez [VERIFIED: 02-UI-SPEC.md, Screen & Interaction Contract] |
| Vista previa de video en el panel | Browser / Client (`<video>`) | Backend (sirve /media/clips, ya montado) | "video por referencia (D-23)": el backend ya sirve `/media` [VERIFIED: backend/app/main.py:56-62] |
| Formato de cifras es-CO (0,74 s · fechas) | Frontend | — | Presentación; `Intl.NumberFormat` y fechas con literales centralizados en español |
| Orden de página, panel modal, tooltips, paginación | Frontend (react-bootstrap) | — | Contrato visual de 02-UI-SPEC.md |

## Standard Stack

### Core (todo YA instalado en Fase 1 — no hay paquetes nuevos)

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| FastAPI | >=0.163.1 [VERIFIED: backend/pyproject.toml:6] | Nuevo router `/api/prioridades`, `/api/indicadores`, `/api/periodos` | Patrón de routers existente (Depends(get_session), response_model) |
| SQLAlchemy 2.0 | >=2.1.8 [VERIFIED: backend/pyproject.toml:8] | Cascada en `order_by`, `func.extract` para franja, subconsulta de recurrencia, agregaciones de indicadores | Estilo tipado `Mapped`/`select()` ya establecido |
| Pydantic v2 | >=2.14.3 [VERIFIED: backend/pyproject.toml:9] | DTOs de respuesta (`model_config = ConfigDict(from_attributes=True)`) | "Pydantic v2 valida toda la frontera — ASVS V5" [VERIFIED: backend/app/schemas/api.py:1] |
| react-bootstrap | 2.10.10 [VERIFIED: frontend/package.json:9] | `Table`, `Card`, `Modal`, `Form.Select`, `Pagination`, `OverlayTrigger`+`Tooltip`, `Spinner`, `Alert`, `CloseButton` | Decisión D-19 de Fase 1 bloqueada por la usuaria; 146 componentes disponibles [VERIFIED: 02-UI-SPEC.md, Component Inventory] |
| react-router-dom | 7.18.5 [VERIFIED: frontend/package.json:11] | La ruta `/` apunta al nuevo `Tablero` | IN-05: navegación por el cliente |
| vitest + Testing Library | vitest 5.1.0, @testing-library/react 16.3.3 [VERIFIED: frontend/package.json:19,21] | Pruebas del tablero (jsdom + setup existente) | Infraestructura de `App.test.tsx`/`Layout.test.tsx` reutilizable |

### Supporting (config, sin instalar nada)

| Library | Purpose | When to Use |
|---------|---------|-------------|
| Google Fonts (Inter, Space Grotesk, IBM Plex Mono) | Tipografía del contrato visual | `<link>` en `frontend/index.html` — "pendiente desde Fase 1: hoy no hay `<link>` de fuentes" [VERIFIED: 02-UI-SPEC.md, Design System] |
| Tokens del tema `sketch-findings-movial/sources/themes/default.css` | Variables CSS del tablero | Extender `frontend/src/index.css` (hoy solo paleta mínima de Fase 1) [VERIFIED: frontend/src/index.css] |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Nuevo endpoint `/api/prioridades` | Extender `/api/eventos` con `orden=prioridad` | El endpoint existente tiene contrato y tests fijados (orden por fecha); mezclar dos órdenes y campos enriquecidos (banda, recurrencia) complica el DTO. Recomendado: endpoint nuevo que REUTILIZA los filtros; `/api/eventos` queda intacto |
| Endpoint único que devuelve lista + indicadores | Dos endpoints (`/api/prioridades`, `/api/indicadores`) | Formas de datos distintas (lista paginada vs. 4 agregados + franja); dos llamadas paralelas desde el frontend son más simples y cacheables |
| Subconsulta correlacionada de recurrencia | Columna precalculada en BD | Los agregados de `models/agregados.py` son por intersección×periodo×actor (no por mes calendario del selector); la subconsulta es exacta para cualquier filtro y la BD es pequeña (miles de filas) |

**Installation:** No aplica — `npm install` y `uv sync` no requieren nada nuevo en esta fase.

## Package Legitimacy Audit

No se instalan paquetes externos nuevos en esta fase: el backend usa las dependencias declaradas en `backend/pyproject.toml` y el frontend las de `frontend/package.json`, todas instaladas y verificadas en Fase 1. No corre el gate de legitimidad porque no hay nada que instalar.

| Package | Registry | Age | Downloads | Source Repo | Verdict | Disposition |
|---------|----------|-----|-----------|-------------|---------|-------------|
| (ninguno nuevo) | — | — | — | — | — | No aplica |

**Packages removed due to [SLOP] verdict:** none
**Packages flagged as suspicious [SUS]:** none

## Architecture Patterns

### System Architecture Diagram

```mermaid
flowchart TD
    subgraph Navegador
        A[Funcionario entra a /] --> B[Tablero.tsx]
        B --> C[Selector de mes<br/>+ filtros]
        B --> D[Tabla densa priorizada<br/>+ paginación]
        B --> E[Panel de explicación<br/>Modal centrado]
        B --> F[(localStorage<br/>cp:intersecciones-fijadas<br/>cp:coach-visto)]
    end

    C -->|GET /api/periodos| G
    C -->|GET /api/prioridades<br/>mes + filtros + offset/limit| G
    C -->|GET /api/indicadores<br/>mes + filtros| G
    G[Router prioridades.py] --> H[Servicio priorizacion.py<br/>cascada + banda + recurrencia]
    H --> I[(SQLite<br/>evento_nearness<br/>ix_evento_actor_principal_pet)]
    C -->|GET /api/intersecciones<br/>GET /api/actores| J[Router catalogos.py<br/>ya existe]
    E -->|video_url /media/clips/…| K[Montaje /media<br/>main.py — ya existe]
```

Flujo primario: el funcionario entra a `/` → el frontend carga periodos, catálogos, prioridades e indicadores en paralelo → la tabla muestra la cascada (motociclista primero, PET asc) → clic en fila → modal con explicación (fuente, periodo, criterio, recurrencia, "DATOS SIMULADOS") + vista previa de video → cierre triple (Esc / ✕ / clic en la capa).

### Recommended Project Structure

```
backend/app/
├── services/
│   └── priorizacion.py        # NUEVO: ServicioPriorizacion — cascada, banda, recurrencia, indicadores
├── routers/
│   └── prioridades.py         # NUEVO: GET /api/prioridades · /api/indicadores · /api/periodos
└── schemas/
    └── api.py                 # EXTENDER: DTOs PrioridadDTO, PaginaPrioridadesDTO, IndicadoresDTO, PeriodoDTO
backend/tests/
└── test_priorizacion.py       # NUEVO: cascada, filtros, indicadores, estados vacíos
frontend/src/
├── pages/
│   ├── Tablero.tsx            # NUEVO: página del tablero (ruta /)
│   └── Inicio.tsx             # ELIMINAR (D-03: su contenido desaparece)
├── components/
│   ├── TablaPrioridades.tsx   # NUEVO: tabla densa + mini-frase + estrella Fijar
│   ├── PanelExplicacion.tsx   # NUEVO: Modal centrado con video + explicación
│   ├── IndicadoresMes.tsx     # NUEVO: fila de 4 tarjetas + chip de franja crítica
│   ├── FiltrosTablero.tsx     # NUEVO: selector de mes + intersección + actor + franja
│   └── CoachMark.tsx          # NUEVO: aviso de primera visita (localStorage)
├── api/
│   └── cliente.ts             # EXTENDER: obtenerPrioridades, obtenerIndicadores, obtenerPeriodos + tipos
├── utils/
│   └── formato.ts             # NUEVO: PET "0,74 s", fecha "12 oct 2026 · 17:42", bandas → clases CSS
└── index.css                  # EXTENDER: tokens del tema del skill (fuentes, radios, sombras, pills)
```

### Pattern 1: Cascada PRIOR-01 en SQL (ORDER BY compuesto)

**What:** El orden del tablero es una expresión SQL, no lógica de JS: bandera "es actor prioritario" (CASE), PET ascendente, recurrencia descendente como desempate.
**When to use:** En `ServicioPriorizacion` para `/api/prioridades`.
**Example:**

```python
# Patrón SQLAlchemy 2.0 sobre EventoNearness (modelos verificados en
# backend/app/models/evento.py). ACTOR_PRIORITARIO = "Motociclista" (D-01 del
# piloto): el id se resuelve por nombre del catálogo, no hardcodeado.
from sqlalchemy import case, func, select

def _orden_cascada(id_motociclista: int | None):
    es_prioritario = (
        case((EventoNearness.actor_principal_id == id_motociclista, 0), else_=1)
        if id_motociclista is not None
        else literal(0)  # sin motociclista en el catálogo: la cascada degrada a PET
    )
    return (
        es_prioritario.asc(),                    # 1) motociclista primero
        EventoNearness.pet_segundos.asc(),       # 2) PET ascendente
        _recurrencia(periodo).desc(),            # 3) desempate: más críticos primero
        EventoNearness.id.asc(),                 # 4) orden total estable para paginar
    )

def _recurrencia(rango_mes) -> ScalarSelect:
    # PRIOR-01: "recurrencia (intersección que acumula más eventos críticos
    # PET < 1 s en el periodo)" — conteo POR INTERSECCIÓN del evento.
    critico = EventoNearness.pet_segundos < 1.0
    return (
        select(func.count(EventoNearness.id))
        .where(
            EventoNearness.interseccion_id == EventoNearness.interseccion_id,  # correlación (ver nota)
            critico,
            EventoNearness.fecha_hora >= rango_mes.inicio,
            EventoNearness.fecha_hora < rango_mes.fin_exclusivo,
        )
        .scalar_subquery()
    )
```

> **Nota de correlación:** en la implementación real la subconsulta se correlaciona con el alias exterior (p. ej. `evento_ext = aliased(EventoNearness)` o comparando contra la columna de la fila exterior). El patrón exacto se fija en el PLAN; el punto de research es: recurrencia = `COUNT(*)` de eventos con `pet_segundos < 1.0` de la MISMA intersección dentro del mes seleccionado, calculada en SQL — nunca en el navegador.

**El orden debe ser TOTAL y ESTABLE** para que la paginación offset/limit no repita ni salte filas entre páginas: añadir `EventoNearness.id.asc()` como última clave (el test de paginación estable de `test_api.py` ya valida ese contrato para `/api/eventos`).

### Pattern 2: Filtro de franja horaria con `func.extract` (medianoche incluida)

**What:** Franjas definidas por el contrato visual [VERIFIED: 02-UI-SPEC.md, tooltip Franja]: "mañana 6–12 h, tarde 12–18 h, noche 18–6 h".
**When to use:** Filtro `franja` de `/api/prioridades` y `/api/indicadores`.
**Example:**

```python
from sqlalchemy import func

FRANJAS = {
    "manana": lambda h: (h >= 6) & (h < 12),
    "tarde":  lambda h: (h >= 12) & (h < 18),
    "noche":  lambda h: (h >= 18) | (h < 6),   # cruza medianoche
}

def _filtro_franja(consulta, franja: str):
    hora = func.extract("hour", EventoNearness.fecha_hora)
    return consulta.where(FRANJAS[franja](hora))
```

- `func.extract("hour", …)` funciona en SQLite Y PostgreSQL → no bloquea la migración futura (ADR 0001). Evitar `func.strftime` (solo SQLite).
- "Noche" es la única franja con OR — olvidar el `(h < 6)` deja la madrugada fuera del filtro y del conteo de franja crítica.

### Pattern 3: Rango de mes para el selector (D-09)

**What:** El selector envía `anio` + `mes`; el backend los convierte en `[primer_dia, primer_dia_siguiente)` — semiestricto, sin depender del truco de medianoche de IN-08 (ese patrón queda para `fecha_hasta` suelto).
**Example:**

```python
from datetime import date, timedelta

def rango_mes(anio: int, mes: int) -> tuple[datetime, datetime]:
    inicio = datetime(anio, mes, 1)
    if mes == 12:
        siguiente = datetime(anio + 1, 1, 1)
    else:
        siguiente = datetime(anio, mes + 1, 1)
    return inicio, siguiente
    # WHERE fecha_hora >= inicio AND fecha_hora < siguiente
```

### Pattern 4: Indicadores del mes (los 4 de D-16 + franja crítica)

**What:** Una consulta de agregación por indicador, TODAS acotadas al mes y a los filtros activos [VERIFIED: 02-UI-SPEC.md — "Los 4 se recalculan al cambiar mes o filtros — nunca cifras globales"].

| Indicador | Cálculo backend |
|-----------|-----------------|
| Eventos críticos del mes (PET < 1 s) | `COUNT(*) WHERE pet < 1.0` (+ mes + filtros) |
| PET mínimo del mes | `MIN(pet_segundos)` (+ mes + filtros) |
| Intersección más crítica | `GROUP BY interseccion_id` de críticos, `ORDER BY count DESC, nombre ASC LIMIT 1` → nombre vía join `Interseccion` |
| Eventos con motociclista | `COUNT(*)` donde `actor_principal_id == id_moto OR actor_secundario_id == id_moto` ("donde participó un motociclista" — tooltip bloqueado) |
| Franja más crítica (D-11) | `GROUP BY` franja (extract hour → mañana/tarde/noche) contando CRÍTICOS; desempate: más eventos totales; último desempate: orden fijo mañana→tarde→noche. Respuesta: código de franja + rango de horas para armar "Franja más crítica: tarde (12–18 h)" |

El endpoint devuelve `null` (no 0) cuando no hay datos del mes/filtro: el frontend distingue "0 críticos" de "sin datos" y el indicador "intersección más crítica" no tiene valor con 0 críticos.

### Pattern 5: Fijar intersecciones y coach-mark en localStorage (D-17/D-18)

**What:** Dos banderas de navegador, sin backend. Claves propuestas por el contrato visual [VERIFIED: 02-UI-SPEC.md]: `cp:intersecciones-fijadas` y (propuesta) `cp:coach-visto`.
**Example:**

```typescript
// Fijadas: array de ids de intersección. Fijar = filtrar (D-17): el tablero
// muestra solo esas intersecciones (filtro IN del backend).
const CLAVE_FIJADAS = "cp:intersecciones-fijadas";
const CLAVE_COACH = "cp:coach-visto";

export function leerFijadas(): number[] {
  try {
        const crudo = localStorage.getItem(CLAVE_FIJADAS);
        const valor = crudo ? (JSON.parse(crudo) as unknown) : [];
        return Array.isArray(valor) ? valor.filter((v): v is number => typeof v === "number") : [];
  } catch {
        return [];  // localStorage puede fallar (modo privado) — degradar sin romper
  }
}
```

- jsdom (vitest) soporta localStorage — los tests pueden afirmar la persistencia.
- `aria-label` del botón estrella: "Fijar intersección {nombre}" / "Quitar fijación de {nombre}" [VERIFIED: 02-UI-SPEC.md].

### Pattern 6: Panel de explicación con `Modal` de react-bootstrap (cierre triple)

**What:** El modal centrado del sketch 002. react-bootstrap `Modal` resuelve NATIVAMENTE los tres requisitos duros del contrato: cierre con Esc (`keyboard` default true), clic en la capa (`backdrop` default true) y foco atrapado/devuelto. La máscara `rgba(15,35,64,.5)` + blur 2 px se logra con `backdropClassName` + CSS.
**Example:**

```tsx
<Modal
  show={abierto}
  onHide={cerrar}                     // Esc + clic en capa llegan aquí
  centered
  backdropClassName="cp-mascara"      /* fondo rgba(15,35,64,.5) + backdrop-filter: blur(2px) */
  dialogClassName="cp-panel"          /* width: min(680px, 94vw); radius 14px */
  contentClassName="cp-panel-cuerpo"
  aria-labelledby="panel-titulo"
>
  <Modal.Body>
    <CloseButton aria-label="Cerrar" onClick={cerrar} /> {/* default "Close" en inglés — SIEMPRE sobreescribir */}
    {/* grid 210px + 1fr: video | explicación */}
  </Modal.Body>
</Modal>
```

### Anti-Patterns to Avoid

- **Priorizar en el navegador:** ordenar/filtrar el array en JS con la cascada — prohibido por la decisión de stack ("Motor de priorización en el backend, no en el navegador"). El frontend solo muestra el orden que llega.
- **Agrupar por intersección:** el PMV agrupaba; D-01 lo prohíbe — cada fila es un evento.
- **Calcular banda/recurrencia en el frontend:** movería reglas (COMP-03 configurable en Fase 4) a la UI.
- **`strftime('%H', …)` para la franja:** específico de SQLite; bloquearía PostgreSQL (ADR 0001). Usar `func.extract`.
- **Columna Fijar en posición intermedia:** la usuaria lo corrigió DOS veces — siempre última [VERIFIED: sketch-findings-movial/references/000-transversales.md].
- **Términos prohibidos en UI:** "near-miss", "KPI", punto decimal en PET, insignias de confianza Alto/Medio/Bajo (D-12/D-14).
- **Un solo estado vacío genérico:** hay DOS con copy bloqueado distinto (BD sin eventos vs. filtros sin resultados).
- **Mutación de `index.css` con valores fuera del tema:** las excepciones de espaciado/tipografía de los sketches están BLOQUEADAS — no "corregirlas" a la escala.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Modal con foco atrapado, Esc y capa de fondo | Manejo manual de `keydown`/foco | `Modal` de react-bootstrap (ya instalado) | Accesibilidad (foco devuelto a la fila de origen) es difícil a mano; el componente ya la resuelve [ASSUMED: comportamiento estándar documentado de react-bootstrap, no verificado esta sesión] |
| Tooltips accesibles por hover Y foco | Tooltip casero con `onMouseEnter` | `OverlayTrigger` + `Tooltip` con `trigger={['hover','focus']}` | El contrato lo exige así [VERIFIED: 02-UI-SPEC.md] |
| Paginación offset/limit con total | Esquema propio de páginas | Patrón existente de `/api/eventos` (`PaginaEventosDTO`: total/offset/limit) | Mismo contrato, tests ya lo validan [VERIFIED: backend/app/routers/eventos.py:44-52] |
| Cifras es-CO ("0,74 s") | `String(pet).replace(".", ",")` ad-hoc | `Intl.NumberFormat("es-CO", {minimumFractionDigits: 2, maximumFractionDigits: 2})` | Locale maneja separadores; centralizado en `utils/formato.ts` |
| Fechas "12 oct 2026 · 17:42" | Parseo manual de mes | `Intl.DateTimeFormat("es-CO", …)` + plantilla | Mismo motivo; literales centralizados |
| Filtros SQL combinables | Strings concatenadas / f-strings | `select().where()` encadenados (patrón de `eventos.py`) | T-1-01: nunca SQL con f-strings [VERIFIED: backend/app/routers/catalogos.py:2-4] |
| Iconos | Instalar react-icons / lucide | Glifos Unicode ya validados: ★ ☆ › ✕ ▶ 🕐 🚨 ⏱️ 📍 🏍️ 📡 | "NO introducir una librería de iconos en esta fase" [VERIFIED: 02-UI-SPEC.md, Design System] |

**Key insight:** el proyecto ya pagó el costo de los primitivos (paginación, catálogos, cliente fetch con errores en español, tema CSS). La Fase 2 es componerlos: la única lógica genuinamente nueva es la cascada y las agregaciones, y ambas viven en UN servicio backend auditable.

## Common Pitfalls

### Pitfall 1: Cascada mal interpretada como "grupos de motociclistas primero, ordenados entre sí"
**What goes wrong:** Ordenar "todos los eventos de motociclista (por PET) y luego todos los demás (por PET)" PARECE la regla, pero si se implementa como dos consultas o con un `ORDER BY` incompleto, la paginación parte los grupos y el rank # del tablero queda incoherente entre páginas.
**Why it happens:** La regla en lenguaje natural ("motociclista primero") se lee como partición y no como clave de orden compuesta.
**How to avoid:** UNA sola consulta con `ORDER BY (es_moto ASC, pet ASC, recurrencia DESC, id ASC)` — el `case(...)` de Pattern 1 sobre la MISMA lista paginada. El test de cascada debe afirmar: un evento de motociclista con PET 3,80 s aparece ANTES que uno de automovilistas con PET 1,40 s [VERIFIED: 02-UI-SPEC.md — "la cascada se nota"].
**Warning signs:** rank # reinicia o se duplica al pasar de página; eventos de moto intercalados con auto en la página 2.

### Pitfall 2: `func.strftime` para la hora — rompe PostgreSQL futuro
**What goes wrong:** `func.strftime('%H', fecha_hora)` funciona en SQLite pero no existe en PostgreSQL; el día que la BD migre (ADR 0001), el filtro de franja y el conteo de franja crítica explotan.
**Why it happens:** Es la forma más obvia en SQLite y los tests locales pasan.
**How to avoid:** `func.extract("hour", EventoNearness.fecha_hora)` — estándar en ambos motores.
**Warning signs:** import de `strftime` en código de servicio; comentarios "solo SQLite".

### Pitfall 3: La franja "noche" cruza la medianoche
**What goes wrong:** Implementar noche como `18 <= h < 24` pierde los eventos de 0–6 h (el generador sí produce eventos a toda hora — el test de calibración usa horas valle 2–5 a.m. [VERIFIED: backend/tests/test_calibracion.py:262-264]).
**Why it happens:** Copiar el patrón de las otras dos franjas (solo `>=` y `<`).
**How to avoid:** `(h >= 18) | (h < 6)` — ver Pattern 2.
**Warning signs:** el conteo nocturno queda sistemáticamente por debajo del de mañana/tarde; franja crítica nunca sale "noche".

### Pitfall 4: Clips `.ogv` (Theora) no reproducen en Safari
**What goes wrong:** Los clips descargados en Fase 1 son `.ogv` — `backend/static/clips/` contiene `calle9-carrera50.ogv` y `carrera56-calle9.ogv` [VERIFIED: listado del workspace; backend/app/services/generador.py:135 `_EXTENSIONES_CLIP = (".ogv", ".webm", ".mp4")`]. Theora no está soportado por el elemento `<video>` en Safari [ASSUMED: soporte de códecs por navegador, no verificado esta sesión].
**Why it happens:** Wikimedia sirve Theora/WebM por defecto (WR-01); el piloto se demuestra en Chrome/Edge/Firefox y nadie prueba Safari.
**How to avoid:** (1) No bloquear la fase: el contrato ya define el aviso "Video no disponible para este evento" (D-07) — escuchar el evento `onError` del `<video>` y mostrarlo. (2) Documentar la limitación; si el piloto exige Safari, usar el "plan B --desde-carpeta" documentado en `generador.py` para cargar clips `.mp4` [VERIFIED: backend/app/services/generador.py:133-135].
**Warning signs:** `video_url` termina en `.ogv` y el demo corre en Safari/iOS.

### Pitfall 5: PET con punto decimal o sin unidad
**What goes wrong:** Mostrar "0.74" o "0,74" sin " s" viola el contrato tipográfico: "Cifras siempre con **coma decimal** y unidad: '0,74 s'" [VERIFIED: 02-UI-SPEC.md, Typography].
**Why it happens:** Renderizar el float de la API directo.
**How to avoid:** Un solo helper `formatoPet(pet: number): string` en `utils/formato.ts` con `Intl.NumberFormat("es-CO", {minimumFractionDigits: 2, maximumFractionDigits: 2})` + " s". Aplica a la cifra titular, la mini-frase y el indicador PET mínimo.
**Warning signs:** "0.74 s" en cualquier captura del tablero.

### Pitfall 6: `CloseButton` de react-bootstrap anuncia "Close" en inglés
**What goes wrong:** El `CloseButton` tiene `aria-label="Close"` por defecto [ASSUMED: comportamiento documentado de react-bootstrap, no verificado esta sesión] — rompe la regla de literales en español y el contrato ("siempre con `aria-label='Cerrar'`" [VERIFIED: 02-UI-SPEC.md, Component Inventory]).
**How to avoid:** `<CloseButton aria-label="Cerrar" …/>` explícito; añadir aserción en el test del panel.
**Warning signs:** test de accesibilidad o revisión manual con lector de pantalla anuncia "Close".

### Pitfall 7: Subconsulta de recurrencia sin correlación correcta o sin mes
**What goes wrong:** (a) La subconsulta cuenta críticos de TODA la BD (sin filtrar por el mes seleccionado) → la recurrencia mostrada no corresponde al periodo del selector. (b) Correlacionar contra la tabla en vez del alias exterior hace un producto cartesiano silencioso.
**Why it happens:** El parámetro del mes vive en el request; es fácil olvidarlo dentro de la subconsulta.
**How to avoid:** La subconsulta recibe SIEMPRE el rango del mes (Pattern 1) y se correlaciona por `interseccion_id` con la fila exterior; el test debe fijar un mes con críticos conocidos y afirmar el conteo exacto.
**Warning signs:** "Recurrencia: 57 evento(s)" para una intersección con 3 críticos ese mes.

### Pitfall 8: Indicadores globales o desacoplados de los filtros
**What goes wrong:** Calcular los 4 indicadores solo por mes (sin aplicar intersección/actor/franja) — el contrato exige que se recalculen "al cambiar mes o filtros" [VERIFIED: 02-UI-SPEC.md, Screen & Interaction Contract punto 3].
**Why it happens:** Reutilizar una consulta "del mes" y olvidar pasar los filtros.
**How to avoid:** El endpoint `/api/indicadores` acepta EXACTAMENTE los mismos parámetros de filtro que `/api/prioridades` (mes + intersección + actor + franja); el frontend los envía en paralelo en cada cambio.
**Warning signs:** al fijar una intersección, "Intersección más crítica" sigue mostrando otra.

### Pitfall 9: Confundir los DOS estados vacíos
**What goes wrong:** Mostrar el estado "BD sin eventos" cuando lo que pasó es que los filtros no devolvieron nada (o viceversa) — los copy están bloqueados y son distintos [VERIFIED: 02-UI-SPEC.md, Copywriting Contract].
**Why it happens:** Un solo flag `vacio` en el componente.
**How to avoid:** Dos condiciones: (1) `total_eventos == 0` global (o `/api/periodos` vacío) → estado D-08 con botón "Ir a administración"; (2) `total == 0` de la consulta filtrada → "Ningún evento coincide con los filtros" + "Limpiar filtros".
**Warning signs:** el botón "Ir a administración" aparece con filtros activos.

### Pitfall 10: El test smoke de `App.test.tsx` afirma el placeholder viejo
**What goes wrong:** `expect(screen.getByText(/Bienvenido a Cali Previene/i))` [VERIFIED: frontend/src/App.test.tsx:31-33] falla al reemplazar `Inicio.tsx` por el tablero (D-03 elimina ese texto).
**Why it happens:** Se olvida actualizar el smoke al cambiar la ruta `/`.
**How to avoid:** Actualizar la aserción al copy nuevo del tablero en la misma tarea que crea `Tablero.tsx`.
**Warning signs:** `npm test` rojo en el primer commit de la fase.

### Pitfall 11: Mes "más reciente con datos" calculado en el frontend
**What goes wrong:** Adivinar el mes actual del reloj del navegador (2026-11 hoy, pero los datos llegan a octubre) → selector vacío o mes sin datos por defecto.
**Why it happens:** Usar `new Date()` en vez de preguntar a la BD.
**How to avoid:** `/api/periodos` devuelve los meses con eventos (DISTINCT año-mes sobre `fecha_hora`) ordenados DESC; el frontend toma el primero [VERIFIED: dataset feb–oct 2026 en backend/tests/test_api.py y MESES_EXPANSION en generador.py:60-67].
**Warning signs:** al entrar, el tablero muestra "Ningún evento coincide con los filtros".

### Pitfall 12: Servir el SPA antes del build rompe los tests (ya resuelto en Fase 1 — no regresarlo)
**What goes wrong:** Tocar `main.py` para registrar el router nuevo y romper el montaje condicional del SPA o el orden de `/media` vs catch-all.
**Why it happens:** Añadir el router después del catch-all.
**How to avoid:** Registrar `prioridades.router` junto a los demás routers, ANTES del montaje `/media` y del catch-all [VERIFIED: backend/app/main.py:46-49 vs 56+].
**Warning signs:** 404 en `/api/prioridades` solo con `frontend/dist` presente.

## Code Examples

### DTOs de respuesta propuestos (Pydantic v2, estilo del proyecto)

```python
# backend/app/schemas/api.py — EXTENDER (no reemplazar lo existente)
from pydantic import BaseModel, ConfigDict

class PrioridadDTO(BaseModel):
    """Una fila del tablero: el evento + los datos que calcula el motor."""
    id: int
    rank: int                      # posición 1-based según la cascada
    pet_segundos: float
    banda: str                     # "critico" | "alto" | "moderado" — calculada en backend
    interseccion_id: int
    actor_principal_id: int
    actor_secundario_id: int | None = None
    es_actor_prioritario: bool     # bandera de la cascada (expone la regla, PRIOR-02)
    recurrencia: int               # críticos de la intersección en el mes (PRIOR-01/02)
    fecha_hora: datetime
    es_simulado: bool              # alimenta "DATOS SIMULADOS" (D-12)
    video_url: str | None = None

    model_config = ConfigDict(from_attributes=True)

class PaginaPrioridadesDTO(BaseModel):
    total: int
    offset: int
    limit: int
    prioridades: list[PrioridadDTO]

class IndicadoresDTO(BaseModel):
    eventos_criticos: int | None
    pet_minimo: float | None
    interseccion_mas_critica: str | None    # nombre resuelto (join)
    eventos_con_motociclista: int | None
    franja_critica: str | None              # "manana" | "tarde" | "noche"
    franja_critica_rango: str | None        # "6–12 h" | "12–18 h" | "18–6 h"

class PeriodoDTO(BaseModel):
    anio: int
    mes: int
    etiqueta: str                  # "octubre 2026" — para el selector (es-CO)
```

> Los nombres de intersección/actores se resuelven en el frontend con `/api/intersecciones` y `/api/actores` (patrón establecido: `/api/eventos` devuelve IDs [VERIFIED: backend/tests/test_api.py:49-52 — "los nombres se resuelven con /api/intersecciones y /api/actores"]). Excepción: `interseccion_mas_critica` del endpoint de indicadores SÍ va resuelta por nombre (es un valor singular, no una lista que el front ya tiene).

### Consulta completa del endpoint `/api/prioridades` (esqueleto)

```python
@router.get("/prioridades", response_model=PaginaPrioridadesDTO)
def listar_prioridades(
    anio: int,
    mes: int,                                   # requeridos: el tablero siempre opera por mes (D-09)
    interseccion_id: int | None = None,         # incluye el efecto de Fijar (D-17)
    actor_id: int | None = None,
    franja: Literal["manana", "tarde", "noche"] | None = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(25, ge=1, le=1000),
    session: Session = Depends(get_session),
) -> PaginaPrioridadesDTO:
    return ServicioPriorizacion(session).prioridades(
        anio=anio, mes=mes, interseccion_id=interseccion_id,
        actor_id=actor_id, franja=franja, offset=offset, limit=limit,
    )
```

### Formateadores es-CO (frontend)

```typescript
// frontend/src/utils/formato.ts
const cifras = new Intl.NumberFormat("es-CO", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export function formatoPet(pet: number): string {
  return `${cifras.format(pet)} s`;            // "0,74 s"
}

export function formatoFechaHora(iso: string): string {
  const d = new Date(iso);
  const fecha = new Intl.DateTimeFormat("es-CO", { day: "numeric", month: "short", year: "numeric" }).format(d);
  const hora = new Intl.DateTimeFormat("es-CO", { hour: "2-digit", minute: "2-digit", hour12: false }).format(d);
  return `${fecha} · ${hora}`;                 // "12 oct 2026 · 17:42"
}

export function bandaDe(pet: number): "critico" | "alto" | "moderado" {
  // SOLO para clases CSS en el frontend; la banda CANÓNICA llega del backend.
  if (pet < 1) return "critico";
  if (pet < 3) return "alto";
  return "moderado";
}
```

### Aplicación del tema (index.css)

Extender `frontend/src/index.css` con las variables de `sketch-findings-movial/sources/themes/default.css` [VERIFIED: archivo leído esta sesión — tokens `--color-bg: #f4f6f9`, `--color-danger: #c7402f`, `--color-warning: #c2571a`, `--color-accent: #9a7b0a`, `--color-pin: #b9791a`, `--font-display: 'Space Grotesk'`, `--radius-lg: 14px`, `--shadow-lg: 0 8px 28px rgba(15, 35, 64, 0.14)`], manteniendo las clases `cp-severidad-*` existentes o migrándolas a los patrones `.banda`/`.pet-num` del skill [VERIFIED: sketch-findings-movial/references/001-lista-y-tarjeta.md — sección CSS Patterns]. Alinear el token existente `--cp-fondo: #f3f6fa` al valor del tema `#F4F6F9` [VERIFIED: 02-UI-SPEC.md, Color].

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| SQLAlchemy 1.x `query()` | SQLAlchemy 2.0 `select()` + `Mapped` tipado | Ya adoptado en Fase 1 [VERIFIED: models/*.py] | La cascada usa el mismo estilo — no introducir `query()` |
| `@app.on_event` de FastAPI | `lifespan` | Ya adoptado [VERIFIED: backend/app/main.py:14-20] | No tocar |
| `class Config` de Pydantic | `model_config = ConfigDict(...)` | Ya adoptado [VERIFIED: routers/eventos.py:31-33] | DTOs nuevos igual |
| React 18 | React 19.3.1 con react-bootstrap 2.10.10 | Fase 1 | Sin cambios para esta fase |

**Deprecated/outdated:** nada relevante que la fase deba remediar — el código de Fase 1 ya usa las formas actuales.

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | `Modal` de react-bootstrap captura foco, cierra con Esc y con clic en la capa por defecto (comportamiento documentado del componente, no re-verificado esta sesión — sin proveedores de documentación disponibles) | Pattern 6 | El cierre triple requeriría manejo manual; riesgo bajo, se detecta en el primer test del panel |
| A2 | `CloseButton` de react-bootstrap trae `aria-label="Close"` en inglés por defecto | Pitfall 6 | Si no, la aserción del test sobra (inofensivo); el `aria-label="Cerrar"` explícito es correcto en cualquier caso |
| A3 | Safari no reproduce Theora `.ogv` en `<video>` | Pitfall 4 | Si Safari lo soportara, la mitigación sobra (inofensivo); el manejo `onError` + D-07 es correcto igualmente |
| A4 | `Intl.NumberFormat("es-CO")` produce coma decimal y `Intl.DateTimeFormat("es-CO", {month:"short"})` produce abreviaturas tipo "oct" | Code Examples | Formato levemente distinto ("0.74" o mes distinto); se corrige en un solo archivo (`formato.ts`) — los tests lo fijan |
| A5 | "Franja más crítica" = franja con MÁS eventos críticos (PET < 1 s) del periodo/filtro; desempates: más eventos totales, luego orden fijo mañana→tarde→noche | Pattern 4 | Si la usuaria lo define por volumen total (no críticos), cambia una cláusula del GROUP BY — decisión marcada para el plan/checkpoint |
| A6 | El chip del sketch "tarde (14–18 h)" es un ejemplo ilustrativo; el rango canónico de tarde es 12–18 h (tooltip bloqueado: "mañana 6–12 h, tarde 12–18 h, noche 18–6 h") | Pattern 2/4 | Menor: copy del chip usaría 12–18 h; coherente con el tooltip |
| A7 | El actor prioritario se resuelve por nombre "Motociclista" del catálogo `ActorVial` (los 6 actores del JSON CGM no incluyen peatón [VERIFIED: backend/tests/test_api.py:31-39 — nombres verbatim: "Camión", "Bicicleta" + 4 más]) | Pattern 1 | Si el nombre difiere en la BD, la cascada degrada a PET-only; test lo debe fijar |
| A8 | La "limitación" del panel es un literal fijo ("cobertura de cámaras limitada al piloto") — no hay campo de limitaciones por evento en el modelo | Pattern/DTOs | Menor: si la usuaria espera limitaciones dinámicas, es texto estático del contrato visual [VERIFIED: sketch 002 lo muestra como texto fijo] |

## Open Questions (RESOLVED — revisión de planes 2026-11-19)

Resueltas y fijadas en los PLAN de la fase (Round 1 de REVIEWS.md + verificación):

1. **Franja crítica:** conteo de críticos con desempate por volumen total y orden mañana/tarde/noche → 02-02 Task 2 (Test 3).
2. **Paginación:** offset/limit sobre el orden total con ID final como clave estable (rank global implícito; tamaño en discreción del agente según CONTEXT.md) → 02-01 Task 1.
3. **Filtro de actor:** principal O secundario para filtrar; la cascada solo mira el principal → 02-02 Task 1.

1. **¿"Franja más crítica" por críticos o por volumen total?**
   - What we know: el chip es "Franja más crítica: tarde (14–18 h)"; el tooltip de la franja habla de operativos; el indicador análogo de intersección SÍ se define "con más eventos críticos" [VERIFIED: 02-UI-SPEC.md].
   - What's unclear: la métrica exacta de "crítica" para la franja.
   - Recommendation: asumir críticos (A5) y confirmarlo en la revisión del plan; es una cláusula aislada del servicio.

2. **¿Cuántas filas por página y comportamiento del rank a través de páginas?**
   - What we know: `/api/eventos` usa offset/limit con le=1000; el sketch muestra rank # 1-based.
   - What's unclear: límite por página del tablero (25/50) y si el rank es global o de página.
   - Recommendation: rank GLOBAL (posición en la cascada completa, coherente con paginación estable + id como última clave); tamaño de página 25 — decisión de plan.

3. **¿El filtro de actor del tablero filtra por principal o participa (principal OR secundario)?**
   - What we know: `/api/eventos` expone ambos modos (`solo_actor_principal`); el indicador "Eventos con motociclista" dice "participó" [VERIFIED: 02-UI-SPEC.md tooltip].
   - What's unclear: la semántica del filtro de actor en el tablero.
   - Recommendation: participar (principal OR secundario) para el FILTRO del tablero — coherente con el indicador; la CASCADA sigue mirando solo el actor principal (D-17 de Fase 1).

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Node.js | Frontend (vite/vitest) | ✓ | 22.15.0 | — |
| npm | Frontend | ✓ | 10.9.2 | — |
| Python | Backend | ✓ | 3.11.9 | — |
| uv | Backend (sync/run) | ✓ | 0.13.8 | — |
| pytest (backend) | Pruebas del motor | ✓ | 28 tests recolectan sin errores | — |
| Clips demo `.ogv` | Vista previa de video | ✓ | 2 archivos en `backend/static/clips/` | Aviso D-07 "Video no disponible" |
| Google Fonts | Tipografía del contrato | ✓ (CDN) | — | Fallback del sistema (`system-ui`) en la pila de fuentes |

**Missing dependencies with no fallback:** ninguno.
**Missing dependencies with fallback:** ninguno.

## Security Domain

### Applicable ASVS Categories (nivel 1 exigido — config `security_asvs_level: 1`)

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no (Fase 5) | Sin login en Fase 2 — brecha transitoria documentada en `docs/adr/0002-admin-sin-autenticacion-brecha-transitoria.md` |
| V3 Session Management | no | Sin sesiones |
| V4 Access Control | parcial | Sin roles aún; los endpoints de lectura no exponen datos personales — solo agregados y eventos de tráfico |
| V5 Input Validation | yes | Pydantic valida TODOS los query params (enums con `Literal`, `Query(ge=…, le=…)`); nunca SQL con f-strings (T-1-01) |
| V6 Cryptography | no | No aplica — sin secretos ni cifrado propio |

### Known Threat Patterns for este stack

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Inyección SQL en filtros | Tampering | SQLAlchemy parametrizado con `where()` — patrón existente [VERIFIED: routers/eventos.py] |
| XSS vía nombres de intersección/actores | Tampering | React escapa por defecto; NO usar `dangerouslySetInnerHTML` al pintar el catálogo |
| Lectura arbitraria de archivos vía `/media` o catch-all SPA | Information Disclosure | Ya mitigado en Fase 1 (`is_relative_to(_DIST)` en `main.py`); no tocar el montaje al registrar el router nuevo |
| Manipulación del estado del navegador (localStorage de fijadas) | Spoofing | Impacto nulo: solo filtra la vista del propio usuario; validar ids contra el catálogo al aplicar el filtro |
| Exposición de datos personales en videos (Ley 1581 de 2012) | Compliance | Los clips demo están marcados "CLIP DE DEMOSTRACIÓN"; sin datos reales de personas en esta fase [VERIFIED: 02-UI-SPEC.md, marca de agua] |

## Sources

### Primary (HIGH confidence — código del repositorio leído esta sesión)
- `backend/app/models/evento.py` — índice `ix_evento_actor_principal_pet`, `es_simulado`, `pet_segundos` > 0
- `backend/app/routers/eventos.py` — patrón de filtros/paginación, manejo IN-08 de medianoche
- `backend/app/routers/catalogos.py`, `backend/app/main.py`, `backend/app/db.py`, `backend/app/config.py`, `backend/app/schemas/api.py`, `backend/app/schemas/proveedor.py`
- `backend/app/services/ingesta.py`, `backend/app/services/generador.py` — calibración (A1), franjas pico, `_EXTENSIONES_CLIP`, `slug_interseccion`
- `backend/tests/conftest.py`, `backend/tests/test_api.py`, `backend/tests/test_calibracion.py` — fixtures y contratos ya probados
- `frontend/src/` — `App.tsx`, `App.test.tsx`, `pages/Inicio.tsx`, `components/Layout.tsx`, `api/cliente.ts`, `index.css`, `index.html`, `package.json`, `vitest.config.ts`
- `.planning/phases/02-motor-de-priorizaci-n-y-tablero/02-CONTEXT.md` y `02-UI-SPEC.md` — decisiones D-01..D-18 y contrato visual bloqueado
- `.github/skills/sketch-findings-movial/` — SKILL.md, references/000..003, `sources/themes/default.css`
- `Idea/Context/como calcular nearmiss.md`, `Idea/Context/ALCANCE_PANEL_DECISION.md` — definición PET y regla de priorización

### Secondary (MEDIUM confidence)
- `.planning/config.json` — `nyquist_validation: false`, `security_enforcement: true` con nivel 1

### Tertiary (LOW confidence)
- Comportamiento de react-bootstrap Modal/CloseButton y soporte de códecs por navegador — marcados [ASSUMED] en el Assumptions Log (sin proveedores de documentación disponibles en esta sesión: todas las banderas de búsqueda de `config.json` están en false y no hay MCP de documentación)

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — todo ya instalado y verificado en el repo; cero paquetes nuevos
- Architecture: HIGH — patrones existentes (routers/servicios/DTOs) verificados en el código; la cascada es SQL estándar
- Pitfalls: HIGH para los de código propio (verificados); MEDIUM los de terceros (marcados [ASSUMED])

**Research date:** 2026-11-18
**Valid until:** 2026-12-18 (30 días — dominio estable, sin dependencias externas que cambien)
