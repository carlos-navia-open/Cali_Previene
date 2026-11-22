# Phase 3: Flujo del usuario: video, recomendaciones y decisión - Research

**Researched:** 2026-11-22
**Domain:** Full-stack sobre base existente — FastAPI + SQLAlchemy 2.0 + SQLite (backend) y React 19 + Bootstrap 5 + react-router-dom 7 (frontend): pantalla dedicada del evento con video, catálogo de recomendaciones por causa probable, y registro persistente de decisiones con historial de versiones.
**Confidence:** HIGH

## Summary

La Fase 3 construye las pantallas 2–5 del flujo sobre los patrones ya validados de las Fases 1–2. No se necesita **ninguna dependencia nueva**: el reproductor es el `<video>` nativo con `playbackRate` (D-03), el enrutado ya vive en `react-router-dom` 7.18.5 (dependencia instalada), el historial de decisiones (D-07) se resuelve con filas append-only en SQLAlchemy — sin librerías de auditoría — y el catálogo semilla se siembra con el patrón get-or-create existente en `services/ingesta.py`. El riesgo técnico principal es de **modelo de datos**, no de stack: el historial inmutable (D-07), el enum de estados nacido completo para Fase 4 (D-08) y la relación purga↔decisiones.

Hallazgos verificados esta sesión: (1) el `version_id_col` de SQLAlchemy **no sirve** para el historial de D-07 — es control de concurrencia optimista que actualiza la misma fila y destruiría el historial; el patrón correcto es INSERT de fila nueva con `version = max(version)+1` por evento y `UniqueConstraint(evento_id, version)` [VERIFIED: docs.sqlalchemy.org/en/20/orm/versioning.html]. (2) En jsdom 31 (el del workspace) `play()`/`pause()` emiten ruido "Not implemented" al virtual console pero **no lanzan excepción ni devuelven promesa**, mientras que `playbackRate` funciona nativamente — las pruebas del reproductor pueden asertar velocidad sin stubs si no se llama `play()` programáticamente [VERIFIED: corrida empírica en el workspace]. (3) `playbackRate` es baseline widely available y asignable por ref de React [VERIFIED: developer.mozilla.org HTMLMediaElement/playbackRate].

Dos fricciones de producto detectadas y resueltas en el research: **REC-03 fue enmendada por D-10** (el formulario NO llega prellenado; el catálogo muestra responsable/plazo típicos solo como referencia — decisión de la usuaria del 2026-11-21, posterior al REQUIREMENTS.md), y la **purga de datos simulados puede dejar decisiones huérfanas** porque SQLite no impone claves foráneas sin `PRAGMA foreign_keys=ON` (ausente en `db.py`) — se recomienda guardia a nivel servicio (409) y se documenta como pregunta abierta.

**Primary recommendation:** Modelo de decisión append-only (una tabla, versiones por evento), catálogo sembrado como tablas propias fuera del alcance de la purga, causa probable sugerida como columna nueva del evento, y en el front una sola ruta nueva `/evento/:id` + pantalla "Decisiones" con el chip de estado embebido en la respuesta de prioridades (evitar N+1).

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

**Recorrido al detalle y pantalla del evento (validado con sketches):**
- **D-01:** El panel de explicación de la Fase 2 queda intacto como vista previa rápida y gana un único elemento nuevo: el botón "Decidir este caso" al pie (color de acción teal). Es el único punto de entrada al flujo de decisión.
- **D-02:** Al pulsar el botón se abre una pantalla dedicada `/evento/:id` (página completa, con scroll): encabezado del evento (PET titular + banda + pill DATOS SIMULADOS), video grande, explicación completa, recomendaciones y registro de decisión. — **Reversibility: costly.**
- **D-03:** Reproductor con controles de velocidad 1× / 0,5× / 0,25× sobre el `<video>` nativo (playbackRate). Sin cuadro a cuadro. Rótulo "CLIP DE DEMOSTRACIÓN — no corresponde al evento real" (D-10 de Fase 1) y nota de los ~10 s previos (D-08 de Fase 1). Sin clip → aviso "Video no disponible para este evento" (D-07 de Fase 2).
- **D-04:** La pantalla dedicada repite la explicación completa (fuente, periodo, criterio, recurrencia, limitación, pill DATOS SIMULADOS) en tamaño completo.
- **D-05:** Tras registrar la decisión: confirmación breve "Decisión registrada ✓" y regreso automático al tablero, donde la fila queda marcada como decidida (chip — D-16).

**Modelo de decisión (REC-04):**
- **D-06:** La decisión es una entidad persistente propia (tabla nueva en SQLite vía SQLAlchemy). Cada registro lleva: evento, recomendación elegida (ítem del catálogo y/o texto final), responsable de ejecución, quién registró la decisión, fecha de registro, fecha objetivo y estado.
- **D-07:** Historial de decisiones por evento: cambiar la decisión NO reemplaza el registro — crea una versión nueva (v1, v2, v3…); la vigente es la última. — **Reversibility: costly.**
- **D-08:** Estados del caso: el enum se diseña completo desde Fase 3 (decidida / en curso / seguimiento / cerrado / anulada) pero en Fase 3 solo se usan "Decidida" y "Anulada" (anular = revertir registro erróneo). En Fase 4 se mueven los demás estados y "vencido" (fecha objetivo pasada). En Fase 3 la UI muestra la pill "● Decidida — pendiente de ejecución".
- **D-09:** Responsables desde listas existentes, no texto suelto: personas con rol de decisión (quienes registran) y lista de posibles ejecutores. Formulario incluye campo de "apoyo externo" (nombre/cargo/institución). Sin login en Fase 3 (ADR-0002): las listas son catálogos simples.
- **D-10:** El formulario NO llega prellenado: el usuario llena responsable, fecha objetivo y texto cada vez. El catálogo muestra responsable típico y plazo típico como referencia informativa. **REC-03 se cumple con la referencia a la vista + edición libre** (enmienda posterior al REQUIREMENTS.md).

**Catálogo de recomendaciones (REC-01..02):**
- **D-11:** Organización por CAUSA PROBABLE: el ítem del catálogo declara su causa probable (semáforo, señalización, separador vial, velocidad, prioridad de vía, estado de la vía, iluminación…) y el sistema filtra las sugerencias por la causa marcada en el evento. Los datos automáticos (actor principal, franja) complementan pero no bastan solos.
- **D-12:** Contenido semilla: el agente propone el catálogo y la usuaria lo valida antes de que quede en el código. Alcance: 6–8 causas probables con 2–3 ítems cada una.
- **D-13:** Administración del catálogo = Fase 5 con rol de administración. En Fase 3 el catálogo es seed de solo lectura; sin CRUD en la UI.
- **D-14:** Cada ítem del catálogo lleva los campos de REC-02 (tipo de intervención, patrón/riesgo que ataca, descripción clara, responsable típico, plazo típico, prerrequisitos) + la causa probable como clave de organización.

**Visibilidad de la decisión (tablero y memoria):**
- **D-15:** Pantalla nueva "Decisiones" en la navegación (memoria de decisión, REC-04): lista de decisiones con filtros por responsable, estado e intersección.
- **D-16:** El tablero marca el estado con un chip en la fila (sin añadir columnas): ✓ decidida, ✕ anulada, ○ sin decisión — con leyenda al pie. Resuelto en sketch 005: chip "icono + palabra" pegado al nombre de la intersección.
- **D-17:** El tablero lleva filtro rápido "solo sin decisión".

**Sketches ya resueltos (S-06/S-07/S-08 cerrados en `sketch-findings-movial`):** chip icono+palabra (005), chips de causa con "Sugerida" resaltada — un solo elemento marcado a la vez (006), pantalla dedicada y botón de entrada (004).

### the agent's Discretion
- Modelo de datos exacto (tablas Decisión / versión / catálogo / personas-ejecutores), nombres de endpoints y DTOs — patrones de Fase 1–2.
- Mecánica del historial de versiones (misma tabla con versión vs. tabla de auditoría) — técnica.
- Comportamiento del reproductor con navegación/teclado y el detalle del aviso sin clip.
- Orden interno de las sugerencias dentro de una causa (severidad del evento, orden del catálogo).
- Estructura interna de la pantalla "Decisiones" (columnas exactas, paginación) siguiendo los patrones de la tabla del tablero.

### Deferred Ideas (OUT OF SCOPE)
- **Vistas por estado y "vencidos" con alertas:** Fase 4 (EXEC-02/03). El enum y la fecha objetivo de Fase 3 ya lo dejan listo.
- **Notificaciones a responsables:** fuera de v1 (V2-03).
- **Gestión de personas/usuarios reales:** Fase 5 (ROLE-01..02); en Fase 3 las listas de decisores/ejecutores son catálogos simples sin login.
- **CRUD del catálogo en la UI:** Fase 5 (D-13).
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| VIDEO-01 | Video del evento en reproductor embebido | `<video>` nativo con `controls` en `/evento/:id`; patrón ya probado en `PanelExplicacion.tsx`; `video_url` por referencia `/media/clips/…` ya servida por FastAPI y proxied por Vite |
| VIDEO-02 | Clips demo claramente marcados | Rótulo "CLIP DE DEMOSTRACIÓN" persistente (patrón `cp-video-marca` existente); D-03 |
| VIDEO-03 | Cambiar fuente sin rehacer interfaz | `video_url` ya es columna por referencia (D-23); el front solo consume la URL — cero acople |
| REC-01 | Sugerencias del catálogo según patrón, nunca automáticas | Causa probable sugerida por el backend (columna nueva del evento); el usuario puede cambiar la causa y las sugerencias cambian (D-11, sketch 006) |
| REC-02 | Campos del ítem del catálogo | Tabla `RecomendacionCatalogo` con los 6 campos + causa probable (D-14); tarjeta según sketch 006 |
| REC-03 | Ajustar o escribir recomendación libre — **enmendado por D-10** | Formulario sin prellenado; responsable/plazo típicos como referencia informativa en la tarjeta; campo de texto final libre |
| REC-04 | Decisión persistente consultable (memoria de decisión) | Tabla `Decision` append-only con versiones (D-07), enum de estados completo (D-08), pantallas "Decisiones" (D-15) y chip en tablero (D-16) |
</phase_requirements>

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Sugerencia de causa probable | API / Backend | Database | Regla auditable y ajustable sin tocar UI (decisión de stack fijada: NUNCA lógica de negocio en el navegador) |
| Filtrado de recomendaciones por causa | API / Backend | Frontend (solo presentación) | El backend filtra por `causa_id`; el front solo muestra chips y tarjetas |
| Historial de versiones de decisión | Database / Storage | API / Backend | Append-only en SQLite; la vigente es `max(version)` — integridad garantizada por constraint |
| Enum de estados del caso | Backend (fuente de verdad) | Frontend (pills) | El front NO deriva estados: el backend sirve el valor del enum y su etiqueta es-CO |
| Reproducción de video y velocidades | Browser / Client | — | `<video>` nativo + `playbackRate` — cero lógica de servidor |
| Chip de estado en tablero | Frontend | API (dato embebido en respuesta) | El backend adjunta `estado_decision` a cada prioridad para evitar N+1 |
| Marca "CLIP DE DEMOSTRACIÓN" y pill simulados | Frontend | Backend (`es_simulado`) | El backend sirve la marca de verdad; la UI la pinta siempre que exista |
| Confirmación "Decisión registrada ✓" y regreso | Frontend | — | `navigate("/")` tras POST exitoso (D-05) |
| Seed del catálogo de recomendaciones y personas | Backend (lifespan/módulo seed) | Database | Get-or-create idempotente, FUERA del ciclo purgar/recargar de la ingesta |

## Standard Stack

**Ninguna dependencia nueva.** Todo el stack ya está instalado y probado en Fases 1–2.

### Core (ya instalado — sin `npm install` ni `uv add`)
| Library | Versión en workspace | Purpose | Why Standard |
|---------|----------------------|---------|--------------|
| FastAPI | >=0.163.1 (`pyproject.toml`) | Routers nuevos de decisiones/catálogo | Patrón de routers/DTOs ya establecido |
| SQLAlchemy | >=2.1.8 | Tablas Decision/Catálogo/Persona, filas append-only | Estilo 2.0 tipado (`Mapped`/`mapped_column`) ya en uso |
| Pydantic | >=2.14.3 | DTOs de frontera (V5) | Validación obligatoria en toda la frontera |
| react-router-dom | 7.18.5 | Ruta `/evento/:id`, pantalla Decisiones, `useParams`/`useNavigate` | Ya en `package.json` y en uso (`App.tsx`) |
| react-bootstrap | ^2.10.10 | Form, Table, Modal, Badge del formulario y pantallas | Ya en uso |
| HTML5 `<video>` | Nativo | Reproductor con `playbackRate` | Baseline; cero librerías de video |

### Supporting (ya instalado)
| Library | Purpose | When to Use |
|---------|---------|-------------|
| vitest + @testing-library/react + user-event | Pruebas de las 3 pantallas nuevas | Wave 0 + por tarea |
| pytest + httpx (TestClient) | Pruebas de API de decisiones/catálogo | Wave 0 + por tarea |
| Bootstrap 5.3.9 + `index.css` del design system | Chips de causa, pill de estados, tarjetas | Según `sketch-findings-movial` (OBLIGATORIO) |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Filas append-only propias | `sqlalchemy-history` / `versioned` | Dependencia nueva para algo que son ~2 columnas + 1 constraint; el patrón manual es 15 líneas y cero superficie de riesgo de supply chain |
| `<video>` nativo | react-player / video.js | Peso y dependencia para reproducir 3 botones de velocidad que el API nativo da gratis (D-03) |
| Chip embebido en `PrioridadDTO` | Endpoint separado de estados por evento | Un round-trip extra y N+1 en el front; embebido es una consulta `LEFT JOIN` en el servicio existente |
| Tabla `CausaProbable` sembrada | Literal de Python en el backend | La tabla permite FK íntegra y futuro CRUD de Fase 5 sin migración; el Literal obligaría a validar strings en cada frontera |

## Package Legitimacy Audit

> Protocolo ejecutado (seam `package-legitimacy check`, 2026-11-22). **Fase 3 no instala paquetes nuevos** — usa solo dependencias ya fijadas en Fases 1–2. Los veredictos `SUS` del seam son mecánicos ("too-new" = release reciente del paquete; "unknown-downloads" = el seam no obtiene estadísticas de PyPI), no señales de riesgo: son los paquetes más establecidos de sus ecosistemas y ya están en producción interna del piloto desde las Fases 1–2.

| Package | Registry | Age | Downloads | Source Repo | Verdict | Disposition |
|---------|----------|-----|-----------|-------------|---------|-------------|
| sqlalchemy | PyPI | 15+ yrs (release 2026-11-16) | n/d (PyPI no expone) | github.com/sqlalchemy/sqlalchemy | [SUS: too-new] | En uso desde Fase 1 — sin cambio |
| fastapi | PyPI | 7+ yrs (release 2026-11-18) | n/d | github.com/fastapi/fastapi | [SUS: too-new] | En uso desde Fase 1 — sin cambio |
| pydantic / pydantic-settings | PyPI | 8+ yrs | n/d | github.com/pydantic/pydantic | [SUS: too-new] | En uso desde Fase 1 — sin cambio |
| uvicorn | PyPI | 10+ yrs | n/d | github.com/kludex/uvicorn | [SUS: unknown-downloads] | En uso desde Fase 1 — sin cambio |
| react / react-dom | npm | 12+ yrs | ~276M/semana | github.com/facebook/react | [OK] | En uso — sin cambio |
| react-router-dom | npm | 11+ yrs | ~59M/semana | github.com/remix-run/react-router | [SUS: too-new] | En uso desde Fase 2 — sin cambio |
| react-bootstrap / bootstrap | npm | 11+ / 14+ yrs | ~1.7M / ~8.2M por semana | github.com/react-bootstrap, github.com/twbs/bootstrap | [OK] / [SUS: too-new] | En uso — sin cambio |

**Packages removed due to [SLOP] verdict:** ninguno.
**Packages flagged as suspicious [SUS]:** ninguno requiere `checkpoint:human-verify` — no hay instalaciones nuevas en esta fase; todos los paquetes ya están fijados y en ejecución desde fases anteriores.

## Architecture Patterns

### System Architecture Diagram

```mermaid
flowchart TD
    subgraph Tablero["Tablero (Fase 2, /)"]
        A[Tabla priorizada] -->|clic fila| B[PanelExplicacion<br/>vista rápida + botón<br/>Decidir este caso]
    end

    B -->|D-01: único punto de entrada| C["Pantalla dedicada /evento/:id<br/>(D-02)"]

    subgraph EventoPage["Pantalla del evento"]
        C --> D[Encabezado: PET titular + banda + pill simulados]
        C --> E["Reproductor <video><br/>1× / 0,5× / 0,25× + rótulo demo"]
        C --> F[Explicación completa repetida D-04]
        C --> G["Selector de causa (chips)<br/>sugerida resaltada + 'Sugerida'"]
        G --> H[Tarjetas de recomendación<br/>según causa seleccionada]
        H --> I["Formulario decisión:<br/>recomendación + responsable +<br/>fecha objetivo + apoyo externo"]
    end

    I -->|POST /api/eventos/:id/decisiones| K[(SQLite:<br/>Decision v1, v2…<br/>+ catálogos)]
    K -->|respuesta 201| L["Confirmación 'Decisión registrada ✓'<br/>→ navigate('/') (D-05)"]
    L --> Tablero

    G -.->|GET /api/eventos/:id<br/>incluye causa sugerida + recomendaciones| K
    A -.->|PrioridadDTO lleva estado_decision embebido| K

    subgraph Decisiones["Pantalla Decisiones (/decisiones)"]
        M[Filtros: responsable, estado, intersección] --> N[Lista de decisiones]
    end
    N -.->|GET /api/decisiones| K
```

### Recommended Project Structure

```
backend/app/
├── models/
│   ├── decision.py          # Decision (append-only, versiones por evento)
│   ├── recomendacion.py     # RecomendacionCatalogo (+ CausaProbable)
│   └── persona.py           # Persona (rol: decision | ejecucion)
├── routers/
│   ├── decisiones.py        # POST /eventos/{id}/decisiones, GET /decisiones
│   └── detalle_evento.py    # GET /eventos/{id} (detalle completo de la pantalla)
├── schemas/
│   └── decisiones.py        # DTOs de decisión/catálogo/persona
├── services/
│   ├── decisiones.py        # Reglas: nueva versión, anular, vigente = max(version)
│   └── seed_catalogos.py    # Seed idempotente de causas/recomendaciones/personas
frontend/src/
├── pages/
│   ├── Evento.tsx           # /evento/:id (D-02: video + explicación + recomendación + registro)
│   └── Decisiones.tsx       # /decisiones (D-15: memoria con filtros)
├── components/
│   ├── ReproductorEvidencia.tsx  # <video> + velocidades + rótulo demo (D-03)
│   ├── SelectorCausa.tsx         # chips con "Sugerida" (sketch 006)
│   ├── TarjetaRecomendacion.tsx  # tarjeta REC-02 + "Elegir esta recomendación"
│   ├── FormularioDecision.tsx    # sin prellenado (D-10)
│   └── ChipDecision.tsx          # ✓ Decidida / ✕ Anulada / ○ Sin decisión (sketch 005)
```

### Pattern 1: Historial de decisiones como filas append-only (D-07)
**What:** Cada cambio de decisión INSERTa una fila nueva con `version = max(version) + 1` del evento; la vigente es la de mayor versión. `UniqueConstraint(evento_id, version)` garantiza integridad.
**When to use:** Siempre para D-07. **NUNCA usar `version_id_col` de SQLAlchemy** — es concurrencia optimista (UPDATE sobre la misma fila), destruye el historial [VERIFIED: docs.sqlalchemy.org/en/20/orm/versioning.html — "The purpose of this feature is to detect when two concurrent transactions are modifying the same row"].
**Example:**
```python
class Decision(Base):
    __tablename__ = "decision"
    __table_args__ = (
        UniqueConstraint("evento_id", "version", name="uq_decision_evento_version"),
        Index("ix_decision_evento_version", "evento_id", "version"),
        Index("ix_decision_estado", "estado"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    evento_id: Mapped[int] = mapped_column(ForeignKey("evento_nearness.id"), index=True)
    version: Mapped[int] = mapped_column(Integer)  # v1, v2, … — vigente = max
    estado: Mapped[str] = mapped_column(String(20))  # enum D-08, ver Pattern 2
    # … resto de campos de D-06
```

### Pattern 2: Enum de estados como Literal + etiquetas es-CO servidas por el backend
**What:** `ESTADOS_DECISION = ("decidida", "en_curso", "seguimiento", "cerrada", "anulada")` como Literal de Python; el backend valida y sirve `{valor, etiqueta}`; el front solo pinta. En Fase 3 solo se crean filas con `decidida`/`anulada`; las demás quedan para Fase 4 (D-08).
**When to use:** Toda frontera que toque `estado`. Patrón idéntico a `FRANJAS`/`RANGOS_FRANJA` de `services/priorizacion.py` (backend sirve etiqueta, front no arma formato libre).
**Nota:** "Vencida" NO se almacena — se deriva en Fase 4 comparando `fecha_objetivo` con la fecha actual (evita jobs de actualización).

### Pattern 3: Sugerencia de causa probable como columna del evento + filtro en el backend
**What:** `EventoNearness.causa_probable_id: Mapped[int | None]` (FK nullable a `CausaProbable`). El proveedor simulado siembra la causa junto con el evento (regla simple por actor/franja en `simulado_cgm.py` o en el generador); `GET /api/eventos/{id}` devuelve la causa sugerida y las recomendaciones de ESA causa. El usuario puede cambiar la causa en los chips — el front re-filtra con las recomendaciones que ya trajo (o re-consulta `?causa_id=`).
**When to use:** D-11 ("el sistema filtra las sugerencias por la causa marcada en el evento") exige que la causa exista como dato del evento, no como cálculo del navegador.
**Nota:** La regla de sugerencia para datos reales se calibrará con la plataforma CGM (fuente intercambiable, DATA-03); en simulado es una regla demostrativa documentada.

### Pattern 4: Chip de decisión embebido en la respuesta de prioridades
**What:** El servicio de priorización hace `LEFT JOIN` con la decisión vigente y `PrioridadDTO` gana `estado_decision: str | None`, `decision_version: int | None` y `decision_resumen: str | None` (título corto de la recomendación vigente, para la sub-línea del chip — sketch 005). Una sola consulta evita N+1 y el tablero repinta al re-consultar tras `navigate("/")` (D-05).
**When to use:** Siempre que el tablero necesite estado de decisión. La pantalla Decisiones usa su propio endpoint con filtros (D-15).

### Pattern 5: Seed de catálogos fuera del ciclo de ingesta
**What:** Módulo `services/seed_catalogos.py` con get-or-create idempotente (mismo patrón que `_persistir_fuente`), invocado en el `lifespan` después de `create_all`. El catálogo de recomendaciones, causas y personas son **datos de referencia del producto**, no de la fuente: la purga de `services/ingesta.py` (que borra por `es_simulado`/`fuente == "simulado"`) NO debe tocarlos.
**When to use:** Fase 3 siembra; Fase 5 reemplazará por CRUD con rol admin (D-13) — la tabla ya nace lista.
**Contenido semilla (D-12):** 6–8 causas con 2–3 ítems cada una, propuesto por el agente y **validado por la usuaria antes de quedar en el código** — el plan debe incluir checkpoint de validación del contenido con Melissa antes de congelar el seed.

### Pattern 6: Navegación y retorno con foco gestionado
**What:** El botón "Decidir este caso" (único punto de entrada, D-01) usa `navigate(`/evento/${id}`)`. La pantalla dedicada lleva migas "← Tablero de prioridades" (Link a `/`). Tras registrar: alerta breve "Decisión registrada ✓" y `navigate("/")` (D-05) — el tablero ya re-consulta al montar, así que el chip aparece sin trabajo extra. El patrón de devolución de foco de `PanelExplicacion.tsx` (`filaQueAbrio`) se reutiliza para el retorno desde la pantalla del evento.
**When to use:** D-01/D-02/D-05. La ruta `/evento/:id` funciona por deep-link/refresh porque el catch-all del SPA de `main.py` ya sirve `index.html` para rutas que no son `api/`/`media/` [VERIFIED: backend/app/main.py:96-112].

### Anti-Patterns to Avoid
- **Usar `version_id_col` de SQLAlchemy como "historial":** actualiza la misma fila (concurrencia optimista) — el historial de D-07 se pierde. Filas append-only.
- **Prellenar el formulario con responsable/plazo típicos:** D-10 lo prohíbe explícitamente (enmienda a REC-03); el catálogo solo referencia.
- **Dos elementos marcados en el selector de causa:** la palabra "Sugerida" SOLO va sobre el chip resaltado; al elegir otra causa, el resaltado y la palabra se mueven juntos (sketch 006, "un solo elemento marcado a la vez").
- **Calcular/derivar estados o bandas en el navegador:** el enum y sus etiquetas viven en el backend (misma regla que `banda` en Fase 2, IN-04).
- **Borrar o actualizar decisiones:** anular crea una versión nueva con `estado="anulada"`; jamás `DELETE` (D-07: "la decisión queda como historial").
- **Añadir una columna "Estado" a la tabla del tablero:** el chip va dentro de la celda Intersección (D-16, sketch 005).
- **Llamar `video.play()` programáticamente en el front:** innecesario (controles nativos) y rompe el ruido de jsdom en pruebas (ver Pitfalls).

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Reproductor de video con velocidades | Reproductor custom con botones de seek propios | `<video controls>` + `videoRef.current.playbackRate` | El API nativo da play/pausa/seek/duración; solo se añaden 3 botones de velocidad (D-03) |
| Historial de versiones | Framework de auditoría / triggers / tabla espejo | Filas append-only + `max(version)` + UniqueConstraint | ~15 líneas de SQLAlchemy; cero dependencias; consultable con SELECT directo |
| Validación de DTOs | Validación manual de payloads | Pydantic v2 (`model_config = ConfigDict(from_attributes=True)`) | Patrón establecido; V5 de ASVS |
| Rutas y navegación | Estado global propio de "pantalla actual" | react-router-dom 7 (`Route`, `useParams`, `useNavigate`, `Link`) | Ya instalado y en uso; deep-link/refresh ya resuelto por el catch-all del SPA |
| Formularios y accesibilidad | Inputs a mano con clases propias | react-bootstrap (Form, Form.Label, Form.Select, required) | Foco visible y semántica ya cubiertos por Bootstrap + design system |
| Fechas objetivo | Parser de fechas propio | `<input type="date">` + `datetime.date` de Pydantic | El navegador valida y muestra en es-CO del sistema |
| Seed idempotente | Script ad-hoc con `INSERT OR IGNORE` suelto | Get-or-create por nombre (patrón de `services/ingesta.py`) | Reutiliza el patrón probado y es idempotente entre reinicios |

**Key insight:** La Fase 3 es el primer feature "de negocio" del producto y TODO su mecanismo nuevo (historial, catálogo, causas) cabe en los patrones SQLAlchemy/FastAPI ya probados. Las únicas piezas genuinamente nuevas del navegador (`playbackRate`, `useParams`) son APIs de plataforma con soporte baseline — ninguna justifica dependencias.

## Common Pitfalls

### Pitfall 1: Usar `version_id_col` de SQLAlchemy para el historial (D-07)
**What goes wrong:** Se activa `__mapper_args__ = {"version_id_col": ...}` creyendo que versiona el historial; en realidad cada UPDATE sobrescribe la MISMA fila (es concurrencia optimista: `UPDATE … WHERE id=? AND version=?`).
**Why it happens:** El nombre "versioning" de la página de docs de SQLAlchemy invita a la confusión.
**How to avoid:** Historial = filas append-only: nueva fila por cambio, `version = max(version)+1` por evento, `UniqueConstraint(evento_id, version)`, vigente = mayor versión [VERIFIED: docs.sqlalchemy.org/en/20/orm/versioning.html].
**Warning signs:** Solo existe 1 fila por evento después de "cambiar la decisión"; los tests de historial (v1 → v2) fallan.

### Pitfall 2: La purga de datos simulados deja decisiones huérfanas
**What goes wrong:** `_purgar_sin_commit()` borra `EventoNearness` con `es_simulado=TRUE` (services/ingesta.py:158-166). Una decisión registrada sobre un evento simulado queda huérfana, porque **SQLite no impone claves foráneas sin `PRAGMA foreign_keys=ON`** — y `db.py` no instala ese pragma (verificado: no hay listener de eventos de conexión).
**Why it happens:** La purga se diseñó en Fase 1, antes de que existieran entidades que referencien eventos.
**How to avoid:** Guardia a nivel servicio: `purgar()`/`recargar()` verifican si hay decisiones que referencien eventos simulados y responden 409 con mensaje operable en español ("Hay decisiones registradas sobre eventos de demostración…"). Opcional-complementario: instalar `PRAGMA foreign_keys=ON` por conexión vía `event.listens_for(Engine, "connect")` — pero la guardia funciona sin migración. La decisión de producto (¿se pueden purgar eventos con decisión? ¿se conserva la decisión?) es del planner/usuario — ver Open Questions.
**Warning signs:** Tras "Recargar" en /admin, la pantalla Decisiones muestra filas con evento imposible; `LEFT JOIN` devuelve NULL.

### Pitfall 3: Ruido de jsdom con `play()`/`pause()` en las pruebas del reproductor
**What goes wrong:** jsdom no implementa `HTMLMediaElement.play()`/`pause()`: emite "Not implemented: HTMLMediaElement's play() method" al virtual console. No lanza excepción ni devuelve promesa (retorna `undefined`) — un `await video.play()` o `video.play().catch(...)` sí rompería.
**Why it happens:** jsdom implementa el DOM pero no el pipeline de medios.
**How to avoid:** No llamar `play()` programáticamente (los controles nativos bastan — D-03). Las pruebas asertan `playbackRate` vía ref, que **funciona nativamente en jsdom 31** (verificado empíricamente en este workspace: default `1`, asignación `0.5` persiste). Stub defensivo opcional en `frontend/src/test/setup.ts`: `window.HTMLMediaElement.prototype.play = vi.fn(() => Promise.resolve())` [VERIFIED: corrida empírica jsdom 31, 2026-11-22].
**Warning signs:** Consola de vitest llena de "Not implemented"; un test que "pasa" pero con salida sucia.

### Pitfall 4: N+1 al pintar el chip de decisión en el tablero
**What goes wrong:** Consultar la decisión vigente por cada fila del tablero (una petición o query por evento).
**Why it happens:** El chip (D-16) es un dato de otra tabla que llega "de repente" al front.
**How to avoid:** Embeber `estado_decision`/`decision_version`/`decision_resumen` en `PrioridadDTO` con un `LEFT JOIN` a la decisión vigente en `services/priorizacion.py` (Pattern 4). La sub-consulta de vigente por evento es `max(version)` agrupado.
**Warning signs:** El tablero tarda más tras la Fase 3; el panel de red muestra decenas de peticiones de decisión.

### Pitfall 5: Doble envío del formulario crea dos versiones
**What goes wrong:** Doble clic en "Registrar decisión" → dos INSERT → v1 y v2 idénticas; el historial queda contaminado.
**Why it happens:** El POST crea versión nueva SIEMPRE (regla de D-07) — no hay deduplicación posible por diseño.
**How to avoid:** Deshabilitar el botón mientras dura el envío (`cargando` state) + regreso automático al tablero tras 201 (D-05), que saca al usuario del formulario.
**Warning signs:** Versiones consecutivas con timestamps casi idénticos en pruebas de user-event.

### Pitfall 6: Parámetro de ruta como string
**What goes wrong:** `useParams()` devuelve `string | undefined` — `fetch(`/api/eventos/${id}`)` con `id` sin validar produce `/api/eventos/undefined`.
**How to avoid:** Validar al entrar: `const { id } = useParams(); if (!id || !/^\d+$/.test(id)) → pantalla "Evento no encontrado"` con enlace al tablero (patrón `NoEncontrado` de `App.tsx`). El backend responde 404 con `detail` en español (patrón `procesar()` de `cliente.ts` ya lo muestra).
**Warning signs:** Peticiones a `/api/eventos/undefined`; 404 genérico sin mensaje claro.

### Pitfall 7: El seed del catálogo queda dentro del ciclo purgar/recargar
**What goes wrong:** Si el catálogo de recomendaciones se siembra dentro de `_persistir_fuente`, la purga lo borra (borra por fuente/`es_simulado`) y las pantallas quedan vacías tras "Recargar".
**Why it happens:** Copiar el patrón de catálogos de la ingesta sin distinguir datos-de-fuente vs. datos-de-referencia.
**How to avoid:** Seed en módulo propio invocado en `lifespan` (Pattern 5); la purga no lo toca. Test explícito: purgar → el catálogo sigue íntegro.
**Warning signs:** Tras recargar datos en /admin, la pantalla del evento no muestra recomendaciones.

### Pitfall 8: Anular mal implementado (borrar o "reemplazar")
**What goes wrong:** "Anular" implementado como DELETE de la decisión o como UPDATE del estado de la fila vigente — rompe D-07.
**How to avoid:** Anular = nueva versión con `estado="anulada"` (con el resto de campos de la vigente o vacíos según modelo elegido). El chip del tablero muestra ✕ Anulada porque la VIGENTE es la anulada.
**Warning signs:** El historial pierde versiones al anular.

## Code Examples

### POST de decisión con versión auto-incremental (backend)
```python
# Patrón: services/decisiones.py — nueva versión SIEMPRE (D-07)
from sqlalchemy import func, select

def registrar_decision(session: Session, datos: DecisionNuevaDTO) -> Decision:
    vigente = session.scalar(
        select(func.max(Decision.version)).where(Decision.evento_id == datos.evento_id)
    )
    decision = Decision(
        evento_id=datos.evento_id,
        version=(vigente or 0) + 1,
        estado=datos.estado,           # Literal validado por Pydantic
        recomendacion_id=datos.recomendacion_id,
        texto_final=datos.texto_final,
        responsable_id=datos.responsable_id,
        registrado_por_id=datos.registrado_por_id,
        apoyo_externo=datos.apoyo_externo,
        fecha_objetivo=datos.fecha_objetivo,
        fecha_registro=datetime.now(),  # naive, Supuesto A8
    )
    session.add(decision)
    session.commit()
    return decision
```

### Velocidades del reproductor (frontend, D-03)
```tsx
// Source: MDN HTMLMediaElement.playbackRate (baseline widely available)
const VELOCIDADES = [1, 0.5, 0.25] as const;
const videoRef = useRef<HTMLVideoElement>(null);

function fijarVelocidad(v: number) {
  if (videoRef.current) videoRef.current.playbackRate = v; // no play() programático
}
// Etiquetas con coma decimal (regla es-CO del proyecto): "1×", "0,5×", "0,25×"
```

### Ruta con parámetro y validación (frontend, D-02)
```tsx
// Source: api.reactrouter.com/v7/functions/react-router.useParams
import { Link, useParams } from "react-router-dom";

export default function Evento() {
  const { id } = useParams<{ id: string }>();
  if (!id || !/^\d+$/.test(id)) return <EventoNoEncontrado />;
  // … carga con el patrón de cliente.ts (procesar/pedir)
  return <Link to="/" className="crumb">← Tablero de prioridades</Link>;
}
```

### Chip de decisión en la celda Intersección (sketch 005, D-16)
```tsx
function ChipDecision({ estado }: { estado: EstadoDecision | null }) {
  if (estado === null) return <span className="cp-chip sin">○ Sin decisión</span>;
  if (estado === "decidida") return <span className="cp-chip dec">✓ Decidida</span>;
  return <span className="cp-chip anu">✕ Anulada</span>; // "anulada"
}
// Celda: <td className="inter"><ChipDecision estado={p.estado_decision} />
//        {nombreInterseccion}
//        {p.decision_resumen && <span className="sub">{p.decision_resumen} · v{p.decision_version}</span>}</td>
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Tabla de auditoría espejo + triggers | Filas append-only con columna `version` | Práctica consolidada (event sourcing ligero) | Consultable con SELECT simple; sin triggers implícitos |
| `class Config` de Pydantic | `model_config = ConfigDict(from_attributes=True)` | Pydantic 2.0 (2023) | Ya aplicado en el repo (IN-03) |
| Imports de `react-router-dom` v5/v6 | v7 re-exporta `react-router`; `react-router-dom` sigue funcionando como façade | v7 (2024) | Los imports existentes del repo (`react-router-dom`) siguen válidos |
| Reproductores JS (video.js) para todo | `<video>` nativo + `playbackRate` para controles básicos | Baseline API estable | Menos peso, menos superficie de mantenimiento |

**Deprecated/outdated:**
- `@app.on_event` de FastAPI: usar `lifespan` — ya aplicado en `main.py` (Pitfall 2 de Fase 1).
- `Query.update()`/`Query.delete()` con `version_id_col`: no incrementan el contador — irrelevante aquí porque no usaremos `version_id_col`.

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | La causa probable del evento se siembra como columna `causa_probable_id` del evento (regla demostrativa del proveedor simulado), no como cálculo en caliente | Pattern 3 | La sugerencia no sería reproducible/auditable; habría que derivarla por regla en cada GET — rework del modelo |
| A2 | La regla de sugerencia de causa para el proveedor simulado (actor/franja → causa) es una heurística demostrativa documentada, no un algoritmo validado | Pattern 3, Open Questions | Bajo: es marca simulada; la calibración real llega con la plataforma CGM |
| A3 | "Anular" crea una versión nueva con estado `anulada` (no borra ni muta) | Pitfall 8 | Si la usuaria esperaba borrado, cambiaría la semántica del chip — confirmar en UAT |
| A4 | El contenido semilla del catálogo (6–8 causas × 2–3 ítems) se propone en el plan y se valida con Melissa ANTES de congelarse en código | Pattern 5, D-12 | Rework del seed si Melissa pide cambios; bajo costo (solo datos) |
| A5 | La purga con decisiones existentes debe responder 409 (guardia de servicio) y preservar la memoria de decisión | Pitfall 2, Open Questions | Si el producto prefiere "purgar todo", la guardia sobra — decisión de producto pendiente |
| A6 | `decision_resumen` (sub-línea del chip) usa el título de la recomendación del catálogo o el primer corte del texto libre | Pattern 4 | Cosmético; ajustable en UI sin tocar modelo |
| A7 | SQLite sigue siendo el motor del piloto (ADR 0001) y no se necesita Alembic aún (patrón create_all de Fase 1) | Todo | Si ENRUTA impone PostgreSQL, cambian los tipos pero no el modelo — absorbible |

## Open Questions

1. **¿Qué pasa con las decisiones cuando se purgan los eventos simulados?**
   - What we know: la purga borra eventos `es_simulado=TRUE`; las decisiones referencian eventos; SQLite no impone FK sin pragma.
   - What's unclear: ¿la memoria de decisión sobrevive a la purga (guardia 409) o se purga junto con los eventos?
   - Recommendation: guardia 409 con mensaje operable (conserva trabajo del usuario, es reversible a futuro); confirmarlo con la usuaria en el plan o UAT.

2. **¿La causa sugerida se calcula en el backend por regla o se almacena en el evento?**
   - What we know: D-11 dice "la causa marcada en el evento" — implica almacenada; el proveedor simulado puede sembrarla.
   - What's unclear: si la usuaria quiere ver/re-marcar la causa sugerida para eventos futuros reales (depende de qué entregue la plataforma CGM).
   - Recommendation: columna almacenada + sembrada por el proveedor (Pattern 3); el cálculo por regla queda como detalle interno del proveedor, intercambiable (DATA-03).

3. **¿Una sola tabla `Persona` con rol, o dos catálogos (decisores / ejecutores)?**
   - What we know: D-09 define dos listas con roles distintos; Fase 5 traerá usuarios reales.
   - What's unclear: si una persona puede ser a la vez decisor y ejecutor.
   - Recommendation: una tabla `Persona` con columna `rol` (`decision` | `ejecucion`) — si una persona puede tener ambos roles, dos filas (simple, sin tabla puente para el piloto).

4. **¿El campo `texto_final` de la decisión es obligatorio?**
   - What we know: D-06 admite "ítem del catálogo y/o texto final"; REC-03 permite recomendación libre.
   - What's unclear: ¿se puede registrar decisión sin elegir ítem del catálogo (solo texto libre)? ¿Y viceversa (solo ítem, sin ajustar texto)?
   - Recommendation: XOR suave — al menos una de las dos fuentes debe existir (validación de Pydantic: `recomendacion_id` o `texto_final` no vacío).

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | Backend | ✓ | 3.11.9 | — |
| Node.js | Frontend/tests | ✓ | 22.15.0 | — |
| npm | Frontend | ✓ | 10.9.2 | — |
| uv | Backend (scripts) | ✓ | 0.13.8 | — |
| Clips demo (.ogv) | VIDEO-01/02 | ✓ | `backend/static/clips/` (2 archivos) | Aviso "Video no disponible" (D-07) |
| SQLite | Persistencia | ✓ | (módulo stdlib) | — |

**Missing dependencies with no fallback:** ninguna.
**Missing dependencies with fallback:** ninguna. (Fase 3: cero instalaciones nuevas.)

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest >=9.2.0 (backend) · vitest 5.1.0 + Testing Library 16.3.3 (frontend) |
| Config file | `backend/pyproject.toml` (`[tool.pytest.ini_options]`) · `frontend/vitest.config.ts` |
| Quick run command | `uv run pytest backend/tests/test_decisiones.py -x` · `cd frontend && npx vitest run src/pages/Evento.test.tsx` |
| Full suite command | `uv run pytest backend/tests -ra` · `cd frontend && npx vitest run` |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| VIDEO-01/02 | Reproductor embebido con rótulo demo y aviso sin clip | component (vitest) | `cd frontend && npx vitest run src/pages/Evento.test.tsx -t video` | ❌ Wave 0 |
| VIDEO-03 | Velocidades 1×/0,5×/0,25× asertando `playbackRate` vía ref | component | `… Evento.test.tsx -t velocidad` | ❌ Wave 0 |
| REC-01 | Sugerencias filtradas por causa; cambiar causa cambia tarjetas | component + API | `… Evento.test.tsx -t causa` · `uv run pytest backend/tests/test_recomendaciones.py -x` | ❌ Wave 0 |
| REC-02 | Ítem del catálogo expone los 6 campos + causa | API (pytest) | `uv run pytest backend/tests/test_recomendaciones.py -x` | ❌ Wave 0 |
| REC-03 | Formulario sin prellenado; texto libre aceptado; referencia visible | component | `… FormularioDecision.test.tsx` | ❌ Wave 0 |
| REC-04 | POST crea v1; segundo POST crea v2 (historial); persiste tras "reinicio" (re-abrir sesión/BD); anular crea versión anulada; pantalla Decisiones filtra por responsable/estado/intersección | API + component | `uv run pytest backend/tests/test_decisiones.py -x` · `… Decisiones.test.tsx` | ❌ Wave 0 |
| D-16/D-17 | Chip en celda intersección; filtro "solo sin decisión" | component | `… Tablero.test.tsx -t chip` | ✅ (extender `Tablero.test.tsx`) |
| Purga segura | Purga con decisiones → 409; catálogo sobrevive a recargar | API | `uv run pytest backend/tests/test_ingesta.py -x -t purga` | ✅ (extender `test_ingesta.py`) |

### Sampling Rate
- **Per task commit:** quick run de los archivos tocados (pytest del módulo + vitest del componente).
- **Per wave merge:** suite completa backend + frontend.
- **Phase gate:** suites verdes + UAT del recorrido completo de 5 pasos (sketch 004) antes de `/gsd-verify-work`.

### Wave 0 Gaps
- [ ] `backend/tests/test_decisiones.py` — cubre REC-04, historial, anulación, 404s
- [ ] `backend/tests/test_recomendaciones.py` — cubre REC-01/02, seed de catálogo
- [ ] `frontend/src/pages/Evento.test.tsx` — cubre VIDEO-01..03, REC-01/03 (MemoryRouter + mock de `cliente.ts`)
- [ ] `frontend/src/pages/Decisiones.test.tsx` — cubre D-15
- [ ] Stub opcional de `HTMLMediaElement.prototype.play` en `frontend/src/test/setup.ts` (Pitfall 3)

## Security Domain

### Applicable ASVS Categories (nivel 1 exigido por config)

| ASVS Category | Applies | Standard Control |
|---------------|---------|------------------|
| V2 Authentication | no (Fase 3) | ADR-0002: sin login — brecha transitoria aceptada y documentada; identidad real en Fase 5 |
| V3 Session Management | no (Fase 3) | Sin sesiones; mismo alcance de ADR-0002 |
| V4 Access Control | parcial | Sin roles aún (Fase 5); los endpoints de decisión quedan tan abiertos como /admin — documentar en ADR-0002, no ampliar superficie (nada se expone más allá de la red local del piloto) |
| V5 Input Validation | **yes** | Pydantic v2 en TODA la frontera (DTOs de decisión/catálogo/persona); `Literal` para estado y rol; longitud máxima en campos de texto libre (`apoyo_externo`, `texto_final`) |
| V6 Cryptography | no | Sin secretos nuevos; SQLite local |
| V7 Error handling | **yes** | 404 con `detail` en español; 409 para conflictos (purga/decisión); sin tracebacks crudos al cliente |

### Known Threat Patterns for this stack

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Inyección SQL en filtros de Decisiones | Tampering | SQLAlchemy parametrizado (patrón existente, T-1-05) — nunca f-strings |
| XSS vía `apoyo_externo`/`texto_final` (texto libre renderizado) | Tampering | React escapa por defecto — PROHIBIDO `dangerouslySetInnerHTML`; el texto es un text node |
| Sobrescritura de historial (PUT/DELETE de decisiones) | Repudiation | No exponer PUT/DELETE: solo POST de versión nueva y GET — el historial es inmutable por API |
| Path traversal al servir clips | Information Disclosure | Ya mitigado en `main.py` (CR-01: `is_relative_to(_DIST)`); `/media` montado con `StaticFiles` |
| Datos personales (Ley 1581 de 2012) | Compliance | `apoyo_externo` guarda nombre/cargo/institución de función pública (ejecutores del piloto); mínimo dato necesario, sin datos sensibles; los clips demo están marcados y no corresponden a personas reales del evento |

## Sources

### Primary (HIGH confidence)
- [VERIFIED: docs.sqlalchemy.org/en/20/orm/versioning.html] — `version_id_col` = concurrencia optimista, no historial (fetched 2026-11-22)
- [VERIFIED: developer.mozilla.org/en-US/docs/Web/API/HTMLMediaElement/playbackRate] — semántica de velocidades, baseline, rango útil 0.25–4.0 (fetched 2026-11-22)
- [VERIFIED: api.reactrouter.com/v7/functions/react-router.useParams] — useParams v7, params string, herencia de rutas (fetched 2026-11-22)
- [VERIFIED: corrida empírica jsdom 31 en el workspace, 2026-11-22] — `play()`/`pause()` = ruido "Not implemented" sin excepción ni promesa; `playbackRate` operativo
- [VERIFIED: código del workspace] — `backend/app/services/ingesta.py` (purga, get-or-create), `backend/app/db.py` (sin pragma FK), `backend/app/main.py` (catch-all SPA, montaje /media), `backend/app/models/evento.py` (`video_url`, `es_simulado`), `frontend/src/components/PanelExplicacion.tsx` (patrón video + foco), `frontend/src/App.tsx` (rutas), `frontend/package.json` (dependencias), `backend/pyproject.toml`

### Secondary (MEDIUM confidence)
- `.github/skills/sketch-findings-movial/SKILL.md` + references 004/005/006 — design system validado por la usuaria (obligatorio para el front)
- `.planning/phases/03-…/03-CONTEXT.md` — decisiones D-01..D-17 (fuente de verdad del producto)
- `docs/adr/0002-admin-sin-autenticacion-brecha-transitoria.md` — alcance de la brecha sin login

### Tertiary (LOW confidence)
- (ninguna — no se usaron fuentes web no oficiales)

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — cero dependencias nuevas; todo el stack ya probado en Fases 1–2 del propio repo
- Architecture: HIGH — patrones extraídos del código existente y docs oficiales; decisiones de modelo marcadas como discreción del planner
- Pitfalls: HIGH — Pitfalls 1–3 verificados con fuente oficial o corrida empírica; 4–8 derivados del código real del repo

**Research date:** 2026-11-22
**Valid until:** 2026-12-22 (30 días — stack estable, sin releases que afecten)
