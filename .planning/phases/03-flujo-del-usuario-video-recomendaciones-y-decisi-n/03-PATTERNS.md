# Phase 3: Flujo del usuario: video, recomendaciones y decisión - Pattern Map

**Mapped:** 2026-11-22
**Files analyzed:** 27 (10 nuevos backend, 8 nuevos/modificados backend, 9 front nuevos/modificados)
**Analogs found:** 27 / 27 (17 exactos, 10 role-match parciales)

> **Fuente de verdad visual:** `.github/skills/sketch-findings-movial/SKILL.md` + `references/004-detalle-decision.md`, `005-chip-decision-tablero.md`, `006-selector-causa.md` — OBLIGATORIO para todo el front de esta fase (los CSS de los sketches están en esos archivos; copiar clases `cp-*` a `frontend/src/index.css`).

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `backend/app/models/decision.py` | model | CRUD (append-only) | `backend/app/models/evento.py` | exact |
| `backend/app/models/recomendacion.py` | model | CRUD | `backend/app/models/actor_vial.py` | exact |
| `backend/app/models/persona.py` | model | CRUD | `backend/app/models/interseccion.py` | exact |
| `backend/app/routers/decisiones.py` | router | request-response (escritura) | `backend/app/routers/admin_ingesta.py` | exact |
| `backend/app/routers/detalle_evento.py` | router | request-response (lectura) | `backend/app/routers/eventos.py` | exact |
| `backend/app/schemas/decisiones.py` | schema (DTO) | transform | `backend/app/schemas/api.py` | exact |
| `backend/app/services/decisiones.py` | service | CRUD (escritura) | `backend/app/services/priorizacion.py` | role-match |
| `backend/app/services/seed_catalogos.py` | service | batch (seed) | `backend/app/services/ingesta.py` (`_persistir_fuente`) | role-match |
| `backend/app/models/evento.py` (mod: `causa_probable_id`) | model | CRUD | (mismo archivo) | exact |
| `backend/app/models/__init__.py` (mod: exportar nuevos) | config | — | (mismo archivo) | exact |
| `backend/app/services/priorizacion.py` (mod: chip embebido) | service | request-response | (mismo archivo, `_recurrencia_critica`) | exact |
| `backend/app/schemas/api.py` (mod: `PrioridadDTO` + decisión) | schema | transform | (mismo archivo) | exact |
| `backend/app/main.py` (mod: lifespan seed + routers) | config | — | (mismo archivo, `lifespan`) | exact |
| `backend/app/services/ingesta.py` (mod: guardia 409 purga) | service | CRUD | (mismo archivo, `FuenteYaCargada`) | exact |
| `backend/app/providers/simulado_cgm.py` (mod: sembrar causa) | provider | transform | (mismo archivo + `services/generador.py`) | exact |
| `backend/tests/test_decisiones.py` | test | request-response | `backend/tests/test_api.py` | exact |
| `backend/tests/test_recomendaciones.py` | test | request-response | `backend/tests/test_api.py` | exact |
| `backend/tests/test_ingesta.py` (mod: purga segura) | test | request-response | (mismo archivo) | exact |
| `frontend/src/pages/Evento.tsx` | page | request-response | `frontend/src/pages/Tablero.tsx` | exact |
| `frontend/src/pages/Decisiones.tsx` | page | request-response | `frontend/src/pages/Tablero.tsx` | exact |
| `frontend/src/components/ReproductorEvidencia.tsx` | component | streaming (video) | `frontend/src/components/PanelExplicacion.tsx` | role-match |
| `frontend/src/components/SelectorCausa.tsx` | component | event-driven | `frontend/src/components/FiltrosTablero.tsx` | role-match |
| `frontend/src/components/TarjetaRecomendacion.tsx` | component | presentational | `frontend/src/components/IndicadoresMes.tsx` | role-match |
| `frontend/src/components/FormularioDecision.tsx` | component | request-response (POST) | `frontend/src/pages/Admin.tsx` | role-match |
| `frontend/src/components/ChipDecision.tsx` | component | presentational | `frontend/src/utils/formato.ts` (`claseBanda`) | role-match |
| `frontend/src/api/cliente.ts` (mod: tipos + endpoints) | api client | request-response | (mismo archivo) | exact |
| `frontend/src/App.tsx` / `Layout.tsx` / `PanelExplicacion.tsx` / `TablaPrioridades.tsx` / `FiltrosTablero.tsx` / `index.css` / `test/setup.ts` (mods) | varios | — | (mismos archivos) | exact |

**Tests front nuevos** (`Evento.test.tsx`, `Decisiones.test.tsx`, extender `Tablero.test.tsx`): analog exacto `frontend/src/pages/Tablero.test.tsx` (patrón `simularApi` + `MemoryRouter` + `prioridadBase`).

## Pattern Assignments

### `backend/app/models/decision.py` (model, CRUD append-only)

**Analog:** `backend/app/models/evento.py` (líneas 1-47) — estilo SQLAlchemy 2.0 tipado, `__table_args__` con `Index` justificados por decisión D-xx, docstring de módulo citando decisiones.

**Estilo de modelo** (`models/evento.py:15-47`):
```python
class EventoNearness(Base):
    __tablename__ = "evento_nearness"
    __table_args__ = (
        Index("ix_evento_actor_principal_pet", "actor_principal_id", "pet_segundos"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    interseccion_id: Mapped[int] = mapped_column(ForeignKey("interseccion.id"), index=True)
    # Hora local de Colombia, naive (sin DST — Supuesto A8).
    fecha_hora: Mapped[datetime] = mapped_column(DateTime, index=True)
```

**Adaptación para D-07 (RESEARCH Pattern 1):** `Decision` append-only con `UniqueConstraint("evento_id", "version")` + `Index("ix_decision_estado", "estado")`. NUNCA `version_id_col` (concurrencia optimista, destruye el historial). Vigente = `max(version)` por evento. Campos D-06: `evento_id`, `version`, `estado` (Literal D-08), `recomendacion_id` (FK nullable), `texto_final` (texto libre), `responsable_id` (FK), `registrado_por_id` (FK), `apoyo_externo` (String con longitud máxima), `fecha_objetivo` (Date), `fecha_registro` (DateTime, `default=datetime.now` — naive, Supuesto A8).

**Exportar en `models/__init__.py`** (`models/__init__.py:1-13`): todo modelo nuevo se importa y agrega a `__all__` — `create_all` del lifespan solo ve modelos importados aquí.

---

### `backend/app/models/recomendacion.py` + `persona.py` (models, CRUD)

**Analog:** `backend/app/models/actor_vial.py:1-11` — catálogo simple con nombre único:
```python
class ActorVial(Base):
    __tablename__ = "actor_vial"
    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(80), unique=True)
    peso_relativo: Mapped[float] = mapped_column(Float)
```

**Adaptación:** `CausaProbable(nombre unique)`, `RecomendacionCatalogo` con los 6 campos de REC-02 + `causa_probable_id` FK (D-14), `Persona(nombre, rol)` con `rol: Mapped[str]` — valores `"decision" | "ejecucion"` validados por Literal en el schema, no en la BD (patrón D-08: el backend es la fuente de verdad del enum). `String` con longitud explícita en todo campo de texto (convención de los 5 modelos existentes).

---

### `backend/app/schemas/decisiones.py` (schema, transform)

**Analog:** `backend/app/schemas/api.py:31-58` — DTO de frontera con Pydantic v2 y `from_attributes`:
```python
class PrioridadDTO(BaseModel):
    banda: str  # "critico" | "alto" | "moderado" — calculada en backend (D-05/D-06)
    ...
    # IN-03: estilo Pydantic v2 (class Config es deprecado desde la 2.0).
    model_config = ConfigDict(from_attributes=True)
```

**Adaptación (ASVS V5):** DTOs `DecisionNuevaDTO` (entrada POST con `Literal[ESTADOS_DECISION]` para estado, validación XOR suave: `recomendacion_id` o `texto_final` no vacío), `DecisionDTO` (salida con etiqueta es-CO del estado servida por el backend), `RecomendacionDTO`, `CausaDTO`, `PersonaDTO`, `DetalleEventoDTO` (agrega evento + causa sugerida + recomendaciones). Longitud máxima en textos libres (`apoyo_externo`, `texto_final`). El front NUNCA deriva etiquetas de estado: llegan servidas (patrón `RANGOS_FRANJA` de `services/priorizacion.py:120-127`).

---

### `backend/app/routers/decisiones.py` (router, request-response escritura)

**Analog:** `backend/app/routers/admin_ingesta.py:1-48` — router delgado que delega en servicio y traduce excepciones de negocio a HTTPException con `detail` en español:

```python
@router.post("", status_code=201, response_model=EstadoIngestaDTO)
def cargar_datos(session: Session = Depends(get_session)) -> EstadoIngestaDTO:
    """Carga los datos de la fuente configurada (D-14). 409 si ya están cargados."""
    servicio = _servicio(session)
    try:
        servicio.cargar()
    except FuenteYaCargada as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return EstadoIngestaDTO(**servicio.estado())
```

**Adaptación:** `POST /api/eventos/{evento_id}/decisiones` → 201 con `DecisionDTO` (traduce `EventoNoEncontrado` → 404, validación de persona → 422, todas con `detail` en español operable). `GET /api/decisiones` con filtros `responsable_id`, `estado` (Literal), `interseccion_id` + paginación offset/limit — patrón de query params validados de `routers/eventos.py:43-46` (`offset: int = Query(0, ge=0)`). **Nunca exponer PUT/DELETE de decisiones** (historial inmutable, RESEARCH Security). También aquí (o en `detalle_evento.py`) el endpoint `GET /api/eventos/{id}` → 404 con `detail` "Evento no encontrado" si no existe.

---

### `backend/app/routers/detalle_evento.py` (router, request-response lectura)

**Analog:** `backend/app/routers/eventos.py:22-40` — DTO inline con `from_attributes` + consulta `select` con filtros condicionales:

```python
class EventoAPIDTO(BaseModel):
    ...
    model_config = ConfigDict(from_attributes=True)

@router.get("/eventos", response_model=PaginaEventosDTO)
def listar_eventos(..., session: Session = Depends(get_session)) -> PaginaEventosDTO:
    consulta = select(EventoNearness)
    if interseccion_id is not None:
        consulta = consulta.where(EventoNearness.interseccion_id == interseccion_id)
```

**Adaptación:** `GET /api/eventos/{evento_id}` (ruta nueva — NO tocar el contrato cronológico de `/api/eventos`, guardia de contrato en `test_api.py`) devuelve `DetalleEventoDTO`: evento, causa sugerida, recomendaciones de ESA causa (RESEARCH Pattern 3). El filtrado por causa vive en el backend (decisión de stack: nunca lógica de negocio en el navegador).

---

### `backend/app/services/decisiones.py` (service, CRUD escritura)

**Analog:** `backend/app/services/priorizacion.py:161-231` — servicio con `Session` inyectada por constructor, subconsultas correlacionadas y errores de integridad ruidosos:

```python
class ServicioPriorizacion:
    def __init__(self, session: Session) -> None:
        self.session = session

    def _recurrencia_critica(self, evento_ext, ...) -> ScalarSelect:
        return (
            select(func.count(EventoNearness.id))
            .where(*condiciones)
            .correlate(evento_ext)
            .scalar_subquery()
        )
```

**Adaptación (RESEARCH Code Example):** `registrar_decision(session, datos)`: `select(func.max(Decision.version)).where(Decision.evento_id == ...)` → `version = (max or 0) + 1` → `session.add(decision)` → `commit`. Clase de error `EventoNoEncontrado(ValueError)` con el patrón de `ActorPrioritarioAusente` (`priorizacion.py:136-146`): el router la captura y traduce a 404. Función `decision_vigente(evento_id)` = fila con `max(version)`. Anular (D-08/A3): nueva versión con `estado="anulada"` — jamás DELETE ni UPDATE (D-07).

**Guardia de purga (Pitfall 2):** en `services/ingesta.py::purgar/recargar`, verificar si hay decisiones que referencien eventos simulados → clase `DecisionesBloqueanPurga(ValueError)` → el router `admin_ingesta.py` responde 409 con mensaje operable en español. Patrón idéntico a `FuenteYaCargada` (`ingesta.py:30-33` + traducción en `admin_ingesta.py:31-34`).

---

### `backend/app/services/seed_catalogos.py` (service, batch seed)

**Analog:** `backend/app/services/ingesta.py:83-104` — get-or-create idempotente por nombre:

```python
existente = self.session.scalar(
    select(Interseccion).where(Interseccion.nombre == dto.nombre)
)
if existente is None:
    existente = Interseccion(nombre=dto.nombre)
    self.session.add(existente)
    self.session.flush()
```

**Adaptación (RESEARCH Pattern 5):** módulo PROPIO `seed_catalogos.py` con función `sembrar_catalogos(session)` — invocada en el `lifespan` de `main.py` DESPUÉS de `create_all` (`main.py:23-27`). **Fuera del ciclo purgar/recargar**: la purga borra por `es_simulado`/`fuente == "simulado"` (`ingesta.py:158-185`) y NO debe tocar catálogos de referencia (Pitfall 7). Contenido D-12: 6–8 causas × 2–3 recomendaciones, definido como constantes en el módulo — **checkpoint: validar contenido con Melissa antes de congelar** (A4). Idempotente entre reinicios (get-or-create).

**`providers/simulado_cgm.py` (mod):** sembrar `causa_probable_id` en los eventos generados (regla demostrativa actor/franja → causa, A1/A2). La columna nueva viaja en el dict de `filas` de `_persistir_fuente` (`ingesta.py:119-133`, inserción masiva Core) — requiere que `EventoDTO` de `schemas/proveedor.py` gane el campo opcional y que `services/generador.py` lo produzca.

---

### `backend/app/services/priorizacion.py` (mod: chip embebido) + `schemas/api.py` (mod)

**Analog:** el propio `priorizacion.py:196-206` — subconsulta correlacionada ya usada para la recurrencia; el chip de decisión (RESEARCH Pattern 4) usa el mismo mecanismo:

```python
def _recurrencia_critica(self, evento_ext, inicio, fin) -> ScalarSelect:
    ...
    return (
        select(func.count(EventoNearness.id))
        .where(*condiciones)
        .correlate(evento_ext)
        .scalar_subquery()
    )
```

**Adaptación:** subconsulta de decisión vigente (`max(version)` por evento, `LEFT JOIN`) → `PrioridadDTO` gana `estado_decision: str | None`, `decision_version: int | None`, `decision_resumen: str | None` (`schemas/api.py:31-58`). Una sola consulta, sin N+1 (Pitfall 4). El DTO ya carga campos de presentación servidos por el backend (`banda`, `criterio`, `periodo`) — el chip sigue exactamente esa regla.

---

### `backend/app/main.py` (mod: lifespan seed + routers nuevos)

**Analog:** `main.py:22-27` y `main.py:46-50` — lifespan con `create_all` y registro de routers con prefijo `/api`:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    asegurar_directorios_runtime()
    Base.metadata.create_all(db_module.engine)
    yield
...
app.include_router(admin_ingesta.router, prefix="/api")
app.include_router(catalogos.router, prefix="/api")
```

**Adaptación:** en `lifespan`, tras `create_all`, llamar `sembrar_catalogos(db_module.SessionLocal())` (con su propio commit). Registrar `decisiones.router` y `detalle_evento.router` (o un solo router) con `prefix="/api"` — NUNCA `@app.on_event` (deprecado). El catch-all del SPA (`main.py:96-112`) ya sirve `index.html` para `/evento/:id` — no requiere cambios.

---

### `backend/tests/test_decisiones.py` + `test_recomendaciones.py` (tests, request-response)

**Analog:** `backend/tests/test_api.py:11-23` — fixtures sobre `conftest.py` + aserciones de contrato:

```python
@pytest.fixture
def cliente_con_datos(cliente: TestClient) -> TestClient:
    """Cliente con la fuente simulada ya cargada."""
    respuesta = cliente.post("/api/admin/ingesta")
    assert respuesta.status_code == 201
    return cliente
```

**Adaptación:** mismos fixtures (`cliente`, `sesion_prueba` de `tests/conftest.py:43-58` — reemplazo de `db_module.engine`/`SessionLocal` ANTES del TestClient). Casos clave (RESEARCH Test Map): POST crea v1 → segundo POST crea v2 (historial, Pitfall 1); persiste tras reabrir la BD; anular crea versión anulada (Pitfall 8); 404 evento inexistente; filtros de `/api/decisiones`; seed idempotente (reiniciar lifespan → catálogo duplicado = 0); purga con decisiones → 409 y catálogo sobrevive a recargar (extender `test_ingesta.py`). Nombres de test descriptivos en español como los existentes (`test_eventos_filtro_por_interseccion_devuelve_solo_lo_pedido`).

---

### `frontend/src/pages/Evento.tsx` (page, request-response)

**Analog:** `frontend/src/pages/Tablero.tsx:1-27` — carga de catálogos + datos al montar con `Promise.all`, manejo de `ErrorApi` y estado de carga:

```tsx
const [error, setError] = useState<string | null>(null);
...
useEffect(() => {
  async function cargarCatalogos() {
    try {
      const [interseccionesCargadas, actoresCargados, periodosCargados] = await Promise.all([
        obtenerIntersecciones(),
        obtenerActores(),
        obtenerPeriodos(),
      ...
```

**Adaptación (D-02/D-04):** página completa con scroll en ruta `/evento/:id`. Migas `← Tablero de prioridades` (Link a `/`, clase `cp-crumb` del sketch 004). `useParams` con validación (Pitfall 6): `if (!id || !/^\d+$/.test(id))` → pantalla "Evento no encontrado" con enlace al tablero (patrón `NoEncontrado` de `App.tsx:8-24`). Secciones: encabezado (PET titular + banda + pill DATOS SIMULADOS), `ReproductorEvidencia`, explicación completa repetida (mismos `dt/dd` de `PanelExplicacion.tsx:93-114`), `SelectorCausa` + `TarjetaRecomendacion` + `FormularioDecision`. Tras POST 201: alerta "Decisión registrada ✓" y `navigate("/")` (D-05) — el tablero re-consulta al montar y el chip aparece solo.

---

### `frontend/src/pages/Decisiones.tsx` (page, request-response con filtros)

**Analog:** `frontend/src/pages/Tablero.tsx:36-62` — filtros como estado tipado + reset de offset al filtrar + paginación:

```tsx
const [filtros, setFiltros] = useState<Filtros>(FILTROS_INICIALES);
...
const solicitudVigente = useRef(0);
```

**Adaptación (D-15):** lista de decisiones con filtros responsable/estado/intersección (Form.Select como `FiltrosTablero.tsx:41-66`), tabla Bootstrap (`cp-tabla`), paginación offset/limit (patrón `rangoPaginas` de `Tablero.tsx:51-65`). Opcional: persistir filtros con `utils/preferencias.ts` (mismo patrón localStorage con degradación silenciosa). Opcional: reutilizar `ChipDecision` para la columna estado.

---

### `frontend/src/components/ReproductorEvidencia.tsx` (component, streaming) — PARCIAL

**Analog:** `frontend/src/components/PanelExplicacion.tsx:60-79` — el bloque de video con marca demo y aviso sin clip YA EXISTE:

```tsx
<div className="cp-video-marco" data-testid="video-demostracion">
  <video src={prioridad.video_url} controls preload="metadata" />
  <span className="cp-video-marca">CLIP DE DEMOSTRACIÓN</span>
</div>
...
<div className="cp-video-ausente" data-testid="video-ausente">
  Video no disponible para este evento
</div>
```

**Lo nuevo (D-03, sin análogo directo):** botones de velocidad sobre el video nativo. RESEARCH Code Example:

```tsx
const VELOCIDADES = [1, 0.5, 0.25] as const;
const videoRef = useRef<HTMLVideoElement>(null);

function fijarVelocidad(v: number) {
  if (videoRef.current) videoRef.current.playbackRate = v; // no play() programático
}
// Etiquetas con coma decimal (regla es-CO): "1×", "0,5×", "0,25×"
```

**Reglas:** NUNCA llamar `video.play()` programático (Pitfall 3, ruido de jsdom); mantener `cp-video-marco`/`cp-video-marca`/`cp-video-ausente` y los `data-testid` existentes; rótulo completo "CLIP DE DEMOSTRACIÓN — no corresponde al evento real" en la pantalla dedicada.

---

### `frontend/src/components/SelectorCausa.tsx` (component, event-driven) — PARCIAL

**Analog:** `frontend/src/components/FiltrosTablero.tsx:36-72` — control controlado con callback `onX` y opción nula:

```tsx
<Form.Select
  id="filtro-interseccion"
  value={interseccionId ?? ""}
  onChange={(e) => onInterseccion(e.target.value === "" ? null : Number(e.target.value))}
>
```

**Lo nuevo (sketch 006, sin análogo de chips):** botones-chip `cp-cchip` con estado `on` (teal relleno) y rótulo "Sugerida" (`cp-tag-sug`) SOLO sobre el chip resaltado — un solo elemento marcado a la vez. Nota de referencia bajo los chips (`cp-nota-sug`). Accesibilidad: `role="group"` con `aria-pressed` por chip (patrón `aria-pressed` de la estrella en `TablaPrioridades.tsx:124-135`). Al cambiar la causa, las tarjetas se reemplazan solas (D-11) — el estado de causa vive en `Evento.tsx`, el selector es controlado.

---

### `frontend/src/components/TarjetaRecomendacion.tsx` (component, presentational)

**Analog:** `frontend/src/components/IndicadoresMes.tsx` (tarjetas Bootstrap con `data-testid`) + `ConfirmacionAccion.tsx:1-20` (props tipadas con callback `enX`).

**Estructura (sketch 006, REC-02/D-14):** título + etiqueta de tipo de intervención, descripción, responsable típico, plazo típico, prerrequisitos, marca de apoyo externo y botón "Elegir esta recomendación" — TODO como referencia informativa, NUNCA prellena el formulario (D-10). Clases `cp-sugcard` (+ `sel` al estar elegida). Botón notifica vía callback `enElegir(recomendacion)`; el formulario sigue vacío.

---

### `frontend/src/components/FormularioDecision.tsx` (component, POST) — PARCIAL

**Analog:** `frontend/src/pages/Admin.tsx:29-60` — máquina de estados de envío con deshabilitado de botones y mensajes:

```tsx
async function ejecutar(accion: () => Promise<EstadoIngesta>, exito: string): Promise<void> {
  setCarga("cargando");
  setMensajeError(null);
  ...
  } catch (error) {
    setMensajeError((error as Error).message);
```

**Adaptación (D-10, Pitfall 5):** primer formulario grande del proyecto — react-bootstrap `Form` con `Form.Label` + `htmlFor` en cada campo (patrón de `FiltrosTablero.tsx:42-44`), `<input type="date">` para fecha objetivo, selects de responsables desde `GET /api/...` (catálogos Persona), textarea para apoyo externo y texto final. Botón "Registrar decisión" deshabilitado mientras `cargando` (evita doble versión). Errores del backend vía `ErrorApi.message` (ya en español). Foco visible cubierto por el CSS global (`index.css:39-52`).

---

### `frontend/src/components/ChipDecision.tsx` (component, presentational)

**Analog:** `frontend/src/utils/formato.ts:34-60` — mapeo backend→CSS que SOLO mapea, nunca deriva:

```tsx
export function claseBanda(banda: Banda): string {
  switch (banda) {
    case "critico":
      return "cp-pill cp-pill-critico";
    ...
```

**Adaptación (D-16, sketch 005):** `ChipDecision({ estado })` con `estado: string | null` servido por el backend (Literal) → `cp-chip dec` (✓ Decidida, teal) / `cp-chip anu` (✕ Anulada, gris) / `cp-chip sin` (○ Sin decisión, punteado). Colocación: DENTRO de la celda Intersección de `TablaPrioridades.tsx:105-113`, antes del nombre, con sub-línea `{p.decision_resumen} · v{p.decision_version}` — sin columnas nuevas. Leyenda al pie de la tabla (sketch 005). El filtro "solo sin decisión" (D-17) entra en `FiltrosTablero.tsx` como control adicional (checkbox o chip funcional) que el tablero traduce a filtro de la consulta.

---

### `frontend/src/api/cliente.ts` (mod: tipos + endpoints nuevos)

**Analog:** `cliente.ts:60-99` — contrato espejo de los DTOs, `procesar`/`pedir` con `ErrorApi`:

```ts
async function procesar<T>(respuesta: Response): Promise<T> {
  if (!respuesta.ok) {
    let detalle = `Error ${respuesta.status}`;
    ...
    throw new ErrorApi(detalle, respuesta.status);
  }
  return (await respuesta.json()) as T;
}
```

**Adaptación:** interfaces `Decision`, `Recomendacion`, `CausaProbable`, `Persona`, `DetalleEvento` espejando `schemas/decisiones.py`; `Prioridad` gana `estado_decision/decision_version/decision_resumen` (espejo del DTO ampliado); funciones `registrarDecision`, `listarDecisiones(filtros)`, `obtenerDetalleEvento(id)` siguiendo el patrón `obtenerEstadoIngesta` (GET) y el de POST en `cargarDatosDemostracion`. Literales en español; tipos `Literal` del backend → union types en la frontera (patrón `FRANJAS` de `cliente.ts:22-26`).

---

### Mods de enchufe (exactos, archivos existentes)

- **`App.tsx:28-40`:** rutas nuevas `/evento/:id` → `Evento`, `/decisiones` → `Decisiones` (patrón `<Route path="/" element={<Tablero />} />`).
- **`Layout.tsx:29-35`:** `Nav.Link as={NavLink} to="/decisiones"` — "Decisiones" visible desde Fase 3 (el control por roles llega en Fase 5, D-15).
- **`PanelExplicacion.tsx`:** al pie del `Modal.Body`, botón "Decidir este caso" (`cp-btn-decidir`, teal, D-01) → `useNavigate()` a `/evento/${prioridad.id}`. ÚNICO punto de entrada (sketch 004).
- **`TablaPrioridades.tsx:105-113`:** `ChipDecision` en la celda Intersección + leyenda al pie (sketch 005).
- **`FiltrosTablero.tsx`:** control "Solo sin decisión" (D-17).
- **`index.css`:** añadir tokens/clases de los sketches — `cp-chip` (005), `cp-cchip` + `cp-tag-sug` + `cp-nota-sug` + `cp-sugcard` (006), `cp-btn-decidir` + `cp-crumb` (004) — con los tokens `--cp-*` existentes (teal `#146356`, radios 6/10/14, foco `#1A73E8`).
- **`test/setup.ts:1`:** stub opcional `window.HTMLMediaElement.prototype.play = vi.fn(() => Promise.resolve())` (Pitfall 3).
- **`Tablero.test.tsx`:** extender `prioridadBase` con los 3 campos de decisión nuevos + casos chip/filtro (patrón `simularApi` existente).

## Shared Patterns

### Frontera Pydantic v2 (OBLIGATORIO — ASVS V5)
**Source:** `backend/app/schemas/api.py:56-58` · **Apply to:** todo DTO nuevo
```python
model_config = ConfigDict(from_attributes=True)  # class Config es deprecado
```

### SQLAlchemy parametrizado (OBLIGATORIO — T-1-05)
**Source:** `backend/app/routers/eventos.py:56-70` · **Apply to:** toda consulta nueva
```python
consulta = consulta.where(EventoNearness.interseccion_id == interseccion_id)
# NUNCA f-strings SQL (inyección)
```

### Errores: servicio lanza → router traduce a 4xx con `detail` es-CO
**Source:** `backend/app/routers/admin_ingesta.py:31-34` + `services/priorizacion.py:136-146` · **Apply to:** decisiones, detalle, guardia de purga
```python
raise HTTPException(status_code=409, detail=str(error)) from error
```

### Literales es-CO centralizados; el backend sirve etiquetas, el front pinta
**Source:** `backend/app/services/priorizacion.py:120-127` (`RANGOS_FRANJA`) · `frontend/src/utils/formato.ts` · **Apply to:** estados del caso (D-08), etiquetas del chip, notas del selector de causa.

### Fechas naive es-CO / coma decimal
**Source:** `models/evento.py:26-27` (Supuesto A8) · `utils/formato.ts:3-16` (Intl es-CO) · **Apply to:** `fecha_objetivo`, etiquetas de velocidad "0,5×".

### Devolución de foco en modales / aria-label español
**Source:** `PanelExplicacion.tsx:28-39` (`filaQueAbrío`), `ConfirmacionAccion.tsx:31-41` · `CloseButton aria-label="Cerrar"` · **Apply to:** cualquier modal nuevo; migas del evento devuelven foco al volver (RESEARCH Pattern 6).

### Design system sketch-findings (OBLIGATORIO en el front)
**Source:** `.github/skills/sketch-findings-movial/references/004/005/006` · `frontend/src/index.css` · **Apply to:** chips de causa (un solo marcado), chip icono+palabra, botón teal de acción, crumb, pill DATOS SIMULADOS. Prohibido: columna "Estado" nueva, dos elementos marcados, conteos en chips, prellenar formulario.

## No Analog Found

Ningún archivo queda sin análogo. Piezas genuinamente nuevas (parciales, con análogo de rol):

| File | Role | Data Flow | Reason |
|------|------|-----------|--------|
| `frontend/src/components/ReproductorEvidencia.tsx` | component | streaming | Primer uso de `playbackRate`; el bloque video+marca ya existe en `PanelExplicacion.tsx` |
| `frontend/src/components/SelectorCausa.tsx` | component | event-driven | Primer componente de chips; control controlado análogo en `FiltrosTablero.tsx` |
| `frontend/src/components/FormularioDecision.tsx` | component | request-response | Primer form con submit POST; máquina de estados análoga en `Admin.tsx` |
| `backend/app/services/decisiones.py` | service | CRUD escritura | Primera lógica de ESCRITURA del backend (fases previas son de lectura); reglas versionado en RESEARCH Pattern 1 |
| `backend/app/services/seed_catalogos.py` | service | batch | Get-or-create existe en `ingesta.py`, pero seed fuera del ciclo de ingesta es nueva |

## Metadata

**Analog search scope:** `backend/app/{models,routers,schemas,services,providers}`, `backend/tests`, `frontend/src/{pages,components,api,utils,test}`, `.github/skills/sketch-findings-movial/references/`
**Files scanned:** 24 (12 backend, 10 frontend, 2 referencias de skill)
**Tracked-source gate:** verificado con `git status --porcelain` — ningún análogo es espejo gitignored; los archivos de Fase 2 aparecen como modificados o sin commit (`??`/`M`), son fuente legítima del workspace.
**Pattern extraction date:** 2026-11-22
