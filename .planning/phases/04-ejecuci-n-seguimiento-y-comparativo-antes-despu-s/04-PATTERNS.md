# Phase 4: Ejecución, seguimiento y comparativo antes/después - Pattern Map

**Mapped:** 2026-11-23
**Files analyzed:** 27 (11 nuevos backend, 7 modificados backend, 5 nuevos frontend, 5 modificados frontend, 6 tests)
**Analogs found:** 27 / 27 — todos los archivos nuevos tienen análogo directo en el código de Fases 1–3
**Tracked-source gate:** verificado con `git ls-files` — las 24 rutas análogas citadas están rastreadas por git (ninguna es espejo gitignored).

## File Classification

### Backend — archivos nuevos

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `backend/app/models/ejecucion.py` | model | CRUD | `backend/app/models/decision.py` | exact |
| `backend/app/models/parametros.py` | model | config/CRUD | `backend/app/models/evento.py` | role-match |
| `backend/app/schemas/ejecucion.py` | schema (DTO) | request-response | `backend/app/schemas/decisiones.py` | exact |
| `backend/app/schemas/parametros.py` | schema (DTO) | request-response | `backend/app/schemas/decisiones.py` | role-match |
| `backend/app/services/ejecucion.py` | service | request-response + file-I/O | `backend/app/services/decisiones.py` | exact |
| `backend/app/services/comparativos.py` | service | batch/transform (agregación) | `backend/app/services/priorizacion.py` | role-match |
| `backend/app/services/parametros.py` | service | CRUD (get-or-create) | `backend/app/services/seed_catalogos.py` | role-match |
| `backend/app/routers/ejecucion.py` | router (multipart) | request-response + file-I/O | `backend/app/routers/decisiones.py` | exact |
| `backend/app/routers/seguimiento.py` | router | CRUD (lista paginada) | `backend/app/routers/decisiones.py` | exact |
| `backend/app/routers/comparativos.py` | router | request-response (lectura) | `backend/app/routers/decisiones.py` | exact |
| `backend/app/routers/parametros.py` | router | CRUD (GET/PUT) | `backend/app/routers/admin_ingesta.py` | role-match |

### Backend — archivos modificados

| File | Role | Change | Analog for the change |
|------|------|--------|----------------------|
| `backend/app/models/evento.py` | model | columna `banda` congelada (D-18) | patrón `es_simulado` del propio archivo |
| `backend/app/models/decision.py` | model | columnas de cierre + docstring de flujo | propio archivo (columnas auditables) |
| `backend/app/services/priorizacion.py` | service | `banda_de` con umbrales inyectables (D-17) | propio archivo (líneas 69-77) |
| `backend/app/services/ingesta.py` | service | escribir `banda` en la inserción + siembra demo | propio archivo (`filas` en `_persistir_fuente`) |
| `backend/app/services/generador.py` | service | escenario demo de ejecuciones (D-19/D-20) | propio archivo (constantes de calibración + `MESES_EXPANSION`) |
| `backend/app/main.py` | config/entrypoint | routers nuevos + seed de parámetros en lifespan | propio archivo (líneas 22-62) |
| `backend/pyproject.toml` | config | añadir `python-multipart` | — (una línea) |

### Frontend — archivos nuevos

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `frontend/src/pages/Seguimiento.tsx` | page component | CRUD (lista + filtros) | `frontend/src/pages/Decisiones.tsx` | exact |
| `frontend/src/pages/RegistroEjecucion.tsx` | page component | request-response (form + multipart) | `frontend/src/pages/Evento.tsx` | exact |
| `frontend/src/pages/Comparativos.tsx` | page component | request-response (lectura) | `frontend/src/pages/Evento.tsx` | role-match |
| `frontend/src/components/DropzoneEvidencia.tsx` | component | file-I/O (cliente) | `frontend/src/components/FormularioDecision.tsx` | role-match |
| `frontend/src/components/Comparativo.tsx` | component (presentacional) | — | `frontend/src/components/TarjetaRecomendacion.tsx` | role-match |

### Frontend — archivos modificados

| File | Role | Change | Analog for the change |
|------|------|--------|----------------------|
| `frontend/src/api/cliente.ts` | api client | multipart + 4 endpoints nuevos | propio archivo (`registrarDecision`, líneas 378-385) |
| `frontend/src/App.tsx` | routing | 3 rutas nuevas | propio archivo (líneas 26-34) |
| `frontend/src/components/Layout.tsx` | layout | entrada de nav nueva | propio archivo (`NavLink` líneas 26-34) |
| `frontend/src/pages/Admin.tsx` | page component | sección de umbrales (D-16) | propio archivo (Card + `ejecutar`, líneas 21-52) |
| `frontend/src/utils/formato.ts` | utility | ya cubre PET/fechas (solo reutilizar) | propio archivo (`formatoPet`) |

### Tests — nuevos (Wave 0)

| New File | Type | Closest Analog | Match Quality |
|----------|------|----------------|---------------|
| `backend/tests/test_ejecucion.py` | integration | `backend/tests/test_decisiones.py` | exact |
| `backend/tests/test_comparativos.py` | unit+integration | `backend/tests/test_decisiones.py` | role-match |
| `backend/tests/test_parametros_bandas.py` | integration | `backend/tests/test_decisiones.py` | role-match |
| `frontend/src/pages/Seguimiento.test.tsx` | component | `frontend/src/pages/Decisiones.test.tsx` | exact |
| `frontend/src/pages/RegistroEjecucion.test.tsx` | component | `frontend/src/pages/Decisiones.test.tsx` | role-match |
| `frontend/src/pages/Comparativos.test.tsx` | component | `frontend/src/pages/Decisiones.test.tsx` | role-match |

---

## Pattern Assignments

### `backend/app/models/ejecucion.py` (model, CRUD)

**Analog:** `backend/app/models/decision.py`

**Imports + enum de dominio + etiquetas servidas** (decision.py, líneas 1-31):
```python
from datetime import date, datetime

from sqlalchemy import (
    Date, DateTime, ForeignKey, Index, Integer, String, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

ESTADOS_DECISION = ("decidida", "en_curso", "seguimiento", "cerrada", "anulada")

# Etiquetas es-CO servidas por el backend — el cliente NUNCA deriva etiquetas.
ETIQUETAS_ESTADO = { "decidida": "Decidida", ... }
```

**Modelo tipado 2.0 con FKs, índices y comentario de semántica** (decision.py, líneas 46-79):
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
    version: Mapped[int] = mapped_column(Integer)
    estado: Mapped[str] = mapped_column(String(20))
    responsable_id: Mapped[int] = mapped_column(ForeignKey("persona.id"))
    fecha_objetivo: Mapped[date | None] = mapped_column(Date, nullable=True)
    fecha_registro: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
```

**Copiar para:** tablas `ejecucion` (FK a `decision.id`, `fecha_real` Date, `proxima_revision` Date, `nota` String, `responsable_id` FK persona, `registrada_por_id` FK persona) y `evidencia` (FK a `ejecucion.id`, `ruta` String(500) relativa bajo `/media/`, `tipo` String(20) foto/documento). Mismo estilo: `Mapped[...]`/`mapped_column`, docstring con decisiones D-xx, índice por FK consultada.

---

### `backend/app/models/parametros.py` (model, config/CRUD)

**Analog:** `backend/app/models/evento.py`

**Columnas escalares con comentario de decisión** (evento.py, líneas 30-54):
```python
class EventoNearness(Base):
    __tablename__ = "evento_nearness"
    __table_args__ = (
        Index("ix_evento_actor_principal_pet", "actor_principal_id", "pet_segundos"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pet_segundos: Mapped[float] = mapped_column(Float, index=True)
    # D-09/D-11: marcación simulado NOT NULL — la purga todo-o-nada solo borra estas filas.
    es_simulado: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    # D-23: video por referencia — ruta relativa bajo /media/, nunca URL arbitraria (T-1-03).
    video_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    fuente: Mapped[str] = mapped_column(String(100))
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
```

**Copiar para:** `ParametrosBandas` de UNA fila (`critico_max: Mapped[float]`, `alto_max: Mapped[float]`, `actualizado_en: Mapped[datetime]` con default). Y la columna nueva en evento.py: `banda: Mapped[str] = mapped_column(String(20))` — misma mecánica que `es_simulado` (NOT NULL con valor calculado en la inserción).

### `backend/app/schemas/ejecucion.py` y `backend/app/schemas/parametros.py` (schemas, request-response)

**Analog:** `backend/app/schemas/decisiones.py`

**Literal + helper de etiqueta con import perezoso** (decisiones.py, líneas 20-30):
```python
EstadoDecision = Literal["decidida", "en_curso", "seguimiento", "cerrada", "anulada"]

def etiqueta_estado(estado: str) -> str:
    """Etiqueta es-CO servida por el backend (fuente única: models.decision)."""
    from app.models.decision import ETIQUETAS_ESTADO  # import perezoso: sin ciclo
    return ETIQUETAS_ESTADO.get(estado, estado)
```

**Validador de campo con model_validator** (decisiones.py, líneas 46-69 — patrón exacto para la regla `0 < critico_max < alto_max`):
```python
class DecisionNuevaDTO(BaseModel):
    texto_final: str | None = Field(default=None, min_length=1, max_length=1000)
    fecha_objetivo: date | None = None

    @model_validator(mode="after")
    def _validar_contenido_segun_estado(self) -> "DecisionNuevaDTO":
        if self.estado == "anulada":
            if self.recomendacion_id is not None or self.texto_final is not None:
                raise ValueError("La anulación no lleva recomendación ni texto: ...")
        return self
```

**DTO de fila con nombres resueltos (C-2) y página paginada** (decisiones.py, líneas 97-131):
```python
class DecisionFilaDTO(BaseModel):
    """Fila de la memoria de decisión — espejo exacto de la interfaz ... (C-2)."""
    id: int
    estado: str
    estado_etiqueta: str
    interseccion_id: int
    interseccion_nombre: str
    evento_fecha_hora: datetime
    fecha_objetivo: date | None = None
    responsable_id: int
    responsable_nombre: str

class DecisionListaDTO(BaseModel):
    total: int
    offset: int
    limit: int
    decisiones: list[DecisionFilaDTO]
```

**Copiar para:** `EjecucionNuevaDTO` (nota min_length, fecha_real obligatoria, proxima_revision opcional con sugerencia +4 semanas del servicio), `SeguimientoFilaDTO` (estado_etiqueta, es_vencida, dias_vencido, proxima_revision — computados server-side), `ComparativoDTO` (ventana_completa: bool, dias_restantes: int | None, conteos por banda, pet_minimo por lado, fechas de ventanas al pie) y `ParametrosBandasDTO` (Field(gt=0) + model_validator del orden). RESEARCH ya esboza `SeguimientoFilaDTO` y `ParametrosBandasDTO` completos.

---

### `backend/app/services/ejecucion.py` (service, request-response + file-I/O)

**Analog:** `backend/app/services/decisiones.py` — es el análogo MÁS importante de la fase.

**Excepciones de dominio → códigos HTTP** (decisiones.py servicio, líneas 20-34):
```python
class EventoNoEncontrado(LookupError):
    """El evento no existe (→ 404)."""

class PersonaNoEncontrada(LookupError):
    """Falta un responsable o no existe en el catálogo de personas (→ 422)."""

class AnulacionInvalida(ValueError):
    """La anulación no tiene una decisión vigente válida que anular (→ 409)."""
```

**Transición bajo cerradura compartida + validaciones previas + commit** (decisiones.py servicio, líneas 90-140 — copiar la estructura `with cerradura_ingesta:` → get → validar estado → validar personas → construir fila → add → commit):
```python
from app.services.ingesta import cerradura_ingesta

class ServicioDecisiones:
    def __init__(self, session: Session) -> None:
        self.session = session

    def registrar_decision(self, evento_id: int, datos: DecisionNuevaDTO) -> Decision:
        with cerradura_ingesta:  # C-3: MISMA cerradura que la ingesta
            evento = self.session.get(EventoNearness, evento_id)
            if evento is None:
                raise EventoNoEncontrado("Evento no encontrado.")
            if vigente.estado != "decidida":
                raise AnulacionInvalida("Solo se puede anular una decisión decidida.")
            responsable_id, registrado_por_id = self._validar_personas(datos)
            decision = Decision(evento_id=evento_id, ...)
            self.session.add(decision)
            self.session.commit()
            return decision
```

**Validación de catálogo con mensajes operables en español** (decisiones.py servicio, líneas 142-168 — patrón para validar responsable editable D-04 y para los mensajes 422 de fotos/nota):
```python
    def _validar_personas(self, datos: DecisionNuevaDTO) -> tuple[int, int]:
        if datos.responsable_id is None or datos.registrado_por_id is None:
            raise PersonaNoEncontrada(
                "Indica quién ejecutará la decisión y quién la registró."
            )
        for persona_id, mensaje in ((datos.responsable_id, "El responsable de ejecución no existe en el catálogo de personas."), ...):
            if self.session.get(Persona, persona_id) is None:
                raise PersonaNoEncontrada(mensaje)
        return datos.responsable_id, datos.registrado_por_id
```

**Guardar en el servicio el `decision_vigente`** (decisiones.py servicio, líneas 56-62) para localizar el caso por evento y para D-07 (nueva intervención crea versión v{n+1}):
```python
    def decision_vigente(self, evento_id: int) -> Decision | None:
        return self.session.scalar(
            select(Decision).where(Decision.evento_id == evento_id)
            .order_by(Decision.version.desc()).limit(1)
        )
```

**Copiar para:** `ServicioEjecucion.registrar_ejecucion(decision_id, datos, fotos, documento)` bajo `cerradura_ingesta` — valida estado origen (`decidida`/`en_curso`), nota + ≥1 foto + fecha_real (D-01/D-02), guarda binarios con nombre UUID, crea `Ejecucion` + `Evidencia` filas, mueve `decision.estado = "seguimiento"` (D-05, in-place: Pitfall 2 del RESEARCH), sugiere `proxima_revision = fecha_real + 28 días` (D-11). Y `cerrar(decision_id, ...)` con dos ramas D-07/D-08: cerrar (estado `cerrada`, columnas de auditoría) o nueva intervención (versión v{n+1} heredando contenido, estado `en_curso`).

**Validación de archivos (magic bytes + límites)** — esbozo completo ya en RESEARCH Pattern 2 (`guardar_evidencia`): 10 MB por archivo, máx. 10 archivos, whitelist JPEG/PNG/WebP/PDF por magic bytes, nombre `uuid4().hex + extensión` (NUNCA `archivo.filename` en la ruta — path traversal), destino `BACKEND_ROOT / "static" / "evidencias"`, la BD guarda `evidencias/{nombre}`.

---

### `backend/app/services/comparativos.py` (service, batch/transform)

**Analog:** `backend/app/services/priorizacion.py`

**Ventanas semiabiertas `[inicio, fin)`** (priorizacion.py, líneas 151-160 — el comparativo usa la MISMA convención para las ventanas 4+4 semanas):
```python
def rango_mes(anio: int, mes: int) -> tuple[datetime, datetime]:
    """Rango semiestricto del mes: [primer día, primer día siguiente)."""
    inicio = datetime(anio, mes, 1)
    ...
    return inicio, fin
```

**`banda_de` actual — punto de refactor (D-17)** (priorizacion.py, líneas 69-77):
```python
def banda_de(pet_segundos: float) -> str:
    """Banda de severidad server-side (D-05/D-06): crítico < 1 s, alto
    >= 1 y < 3 s, moderado >= 3 s con límite superior ABIERTO ..."""
    if pet_segundos < 1.0:
        return "critico"
    if pet_segundos < 3.0:
        return "alto"
    return "moderado"
```
Refactor pedido: firma `banda_de(pet_segundos, critico_max=1.0, alto_max=3.0)` con defaults compatibles (los tests de Fase 2 siguen verdes) + un lector único de `ParametrosBandas` con sesión. La constante `PET_CRITICO_SEGUNDOS = 1.0` (línea 52) queda sujeta a la decisión del Open Question 2 del RESEARCH.

**Agregación de filas por clasificación server-side** (priorizacion.py, cascada con `case`/`func` en el resto del archivo): el comparativo NO necesita SQL de agregación compleja — RESEARCH Pattern 4 muestra el bucle Python con `Counter` y `func.min` opcional; la convención del repo es Python puro sobre filas seleccionadas cuando el volumen lo permite.

**Copiar para:** `ServicioComparativos.comparativo(session, interseccion_id)` — ancla = última `fecha_real` de ejecución de la intersección (Supuesto A3), ventanas `[fecha_real − 28 d, fecha_real)` / `[fecha_real, fecha_real + 28 d)` semiabiertas, recálculo de bandas con umbrales vigentes (D-18: IGNORA la columna congelada), `pet_minimo` por lado, `ventana_completa`/`dias_restantes` (D-13). Normalizar `date`→`datetime` (Pitfall 7: `datetime(fecha_real)` 00:00).

### `backend/app/services/parametros.py` (service, get-or-create)

**Analog:** `backend/app/services/seed_catalogos.py`

**Seed idempotente get-or-create llamado desde el lifespan** (seed_catalogos.py, líneas 1-14 + patrón get-or-create de `ingesta.py` líneas 116-125):
```python
"""Seed idempotente de catálogos ... se siembra en el lifespan y NUNCA se toca
en el ciclo de purga/recarga de la ingesta ..."""
from sqlalchemy import select
from sqlalchemy.orm import Session

# Patrón get-or-create (ingesta.py, _persistir_fuente):
existente = self.session.scalar(select(Interseccion).where(Interseccion.nombre == dto.nombre))
if existente is None:
    existente = Interseccion(nombre=dto.nombre)
    self.session.add(existente)
    self.session.flush()
```

**Copiar para:** `sembrar_parametros(session)` (get-or-create de la única fila con 1.0/3.0) invocada en el lifespan de `main.py` junto a `sembrar_catalogos`; `leer_parametros(session)` y `guardar_parametros(session, dto)` para el router.

---

### `backend/app/routers/ejecucion.py`, `seguimiento.py`, `comparativos.py` (routers)

**Analog:** `backend/app/routers/decisiones.py`

**Router por dominio + traducción de excepciones a HTTP** (decisiones.py router, líneas 21-74):
```python
router = APIRouter(tags=["decisiones"])

@router.post("/eventos/{evento_id}/decisiones", status_code=201, response_model=DecisionDTO)
def registrar_decision(evento_id: int, cuerpo: DecisionNuevaDTO,
                       session: Session = Depends(get_session)) -> DecisionDTO:
    servicio = ServicioDecisiones(session)
    try:
        decision = servicio.registrar_decision(evento_id, cuerpo)
    except EventoNoEncontrado as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except (AnulacionInvalida, DecisionDuplicada) as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except (PersonaNoEncontrada, RecomendacionNoEncontrada) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
```

**Lista paginada con JOINs, filtros, count sobre subquery y orden estable** (decisiones.py router, líneas 77-129 — copiar CASI textual para `GET /api/seguimiento`):
```python
@router.get("/decisiones", response_model=DecisionListaDTO)
def listar_decisiones(responsable_id: int | None = None, estado: EstadoDecision | None = None,
                      interseccion_id: int | None = None,
                      offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=1000),
                      session: Session = Depends(get_session)) -> DecisionListaDTO:
    responsable = aliased(Persona)
    registrador = aliased(Persona)
    consulta = (
        select(Decision, EventoNearness, Interseccion, ...)
        .join(EventoNearness, Decision.evento_id == EventoNearness.id)
        .join(Interseccion, EventoNearness.interseccion_id == Interseccion.id)
        .join(responsable, Decision.responsable_id == responsable.id)
    )
    if estado is not None:
        consulta = consulta.where(Decision.estado == estado)
    total = int(session.scalar(select(func.count()).select_from(consulta.subquery())) or 0)
    filas = session.execute(
        consulta.order_by(Decision.fecha_registro.desc(), Decision.id.desc())
        .offset(offset).limit(limit)
    ).all()
```

**Copiar para:** los 4 routers nuevos. `POST /api/decisiones/{id}/ejecucion` acepta `fotos: list[UploadFile] = File(...)`, `documento: UploadFile | None = File(None)` y campos `Form(...)` — REQUISITO: `python-multipart` (RESEARCH, única dependencia nueva; insertar checkpoint:human-verify antes de `uv add --project backend python-multipart`). El endpoint multipart NO puede mezclar JSON body (CITED: fastapi.tiangolo.com/tutorial/request-forms/).

### `backend/app/routers/parametros.py` (router, CRUD GET/PUT)

**Analog:** `backend/app/routers/admin_ingesta.py`

**Router admin con prefijo propio y errores de dominio → HTTP** (admin_ingesta.py, líneas 9-38):
```python
router = APIRouter(prefix="/admin/ingesta", tags=["administración"])

def _servicio(session: Session) -> ServicioIngesta:
    try:
        return ServicioIngesta(session)
    except FuenteNoDisponible as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

@router.post("", status_code=201, response_model=EstadoIngestaDTO)
def cargar_datos(session: Session = Depends(get_session)) -> EstadoIngestaDTO:
    servicio = _servicio(session)
    try:
        servicio.cargar()
    except FuenteYaCargada as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return EstadoIngestaDTO(**servicio.estado())
```

**Copiar para:** `GET/PUT /api/parametros/bandas` (tag "administración", `PUT` con `ParametrosBandasDTO` — la validación 0<X<Y vive en Pydantic → 422 automático; `GET` devuelve la fila vigente). Montar en `main.py` con `app.include_router(parametros.router, prefix="/api")`.

### `backend/app/main.py` (modificado — registro de routers + seed)

**Analog:** el propio archivo (líneas 22-62).

**Lifespan con create_all + seed idempotente con sesión propia:**
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    asegurar_directorios_runtime()
    Base.metadata.create_all(db_module.engine)
    with db_module.SessionLocal() as sesion:
        sembrar_catalogos(sesion)   # ← añadir al lado: sembrar_parametros(sesion)
    yield
```
Y el bloque de include_routers (líneas 47-54) + el `mkdir` de carpetas estáticas (líneas 72-73: `(raiz_static / "clips").mkdir(parents=True, exist_ok=True)` → añadir `evidencias` con la misma línea). Añadir `evidencias` también a `asegurar_directorios_runtime` si esa función las lista.

---

### `frontend/src/pages/Seguimiento.tsx` (page component, CRUD lista)

**Analog:** `frontend/src/pages/Decisiones.tsx` — copiar estructura completa.

**Estado de filtros + solicitud vigente + carga con catálogos** (Decisiones.tsx, líneas 62-120):
```tsx
export default function Decisiones() {
  const [filtros, setFiltros] = useState<Filtros>(FILTROS_INICIALES);
  const [pagina, setPagina] = useState<DecisionLista | null>(null);
  const [error, setError] = useState<string | null>(null);
  const solicitudVigente = useRef(0);   // WR-02: descarta respuestas obsoletas
  const navigate = useNavigate();

  const cargar = useCallback(async () => {
    const idSolicitud = ++solicitudVigente.current;
    setError(null);
    setPagina(null);
    ...
    try {
      const respuesta = await listarDecisiones(parametros);
      if (idSolicitud !== solicitudVigente.current) return;
      setPagina(respuesta);
    } catch {
      if (idSolicitud !== solicitudVigente.current) return;
      setError("No se pudo cargar las decisiones. Compruebe su conexión e inténtelo de nuevo.");
    }
  }, [filtros]);
```

**Paginación con `rangoPaginas` y Table responsive** (Decisiones.tsx, líneas 11-28 y 122+): contenedor desplazable horizontal en móvil — nunca tarjetas; `DECISIONES_POR_PAGINA = 25`.

**Copiar para:** `/seguimiento` (sketch 007): pestañas con contadores (en curso / seguimiento / cerradas), KPIs, tabla densa con `estado_etiqueta` servida, columna `proxima_revision`, fila vencida resaltada con `es_vencida`/`dias_vencido` (D-09 — computados por el backend), filtro rápido "Solo vencidos" persistido en localStorage (patrón `preferencias.ts`, D-10) y aplicado como parámetro de query del backend (como `solo_sin_decision`).

### `frontend/src/pages/RegistroEjecucion.tsx` (page component, form + multipart)

**Analog:** `frontend/src/pages/Evento.tsx`

**Estados de error separados: carga vs. registro (WR-03)** (Evento.tsx, líneas 41-51 y 148-178 — patrón CRÍTICO para el formulario de ejecución en campo, Pitfall 8):
```tsx
const [error, setError] = useState<string | null>(null);
// WR-03: el fallo del POST de decisión NO es un fallo de carga — se muestra
// dentro del paso 3 y el formulario permanece montado (sin perder datos).
const [errorRegistro, setErrorRegistro] = useState<string | null>(null);

async function registrar(datos: ...) {
  setEnviando(true);
  try {
    await registrarDecision(detalle.id, {...});
    // D-05: confirmación visible DE INMEDIATO; navigate tras temporizador.
    setExito(true);
    temporizadorNavegacion.current = setTimeout(() => navigate("/"), 1500);
  } catch {
    setErrorRegistro("No se pudo registrar la decisión. Compruebe su conexión e inténtelo de nuevo.");
  } finally {
    setEnviando(false);
  }
}
```

**Limpieza del temporizador al desmontar + foco solo en primer montaje** (Evento.tsx, líneas 63-90):
```tsx
useEffect(() => {
  void cargar();
  return () => {
    if (temporizadorNavegacion.current !== null) {
      clearTimeout(temporizadorNavegacion.current);
    }
  };
}, [cargar]);
```

**Copiar para:** `/ejecucion/:decisionId` (sketch 008): tarjeta enfocada, dropzone (componente nuevo), nota obligatoria, fecha real (`<input type="date">`), próxima revisión sugerida +4 semanas editable (D-11), responsable sugerido de la decisión y editable (D-04), error del POST DENTRO de la tarjeta sin desmontar el formulario, éxito con confirmación + temporizador antes de navegar.

### `frontend/src/pages/Comparativos.tsx` (page component, lectura)

**Analog:** `frontend/src/pages/Evento.tsx` (carga + estados) y `frontend/src/pages/Decisiones.tsx` (lista de casos). El bloque del duelo vive en el componente `Comparativo.tsx` — la página solo carga y compone. La ubicación (S-09) queda pendiente de confirmación de la usuaria; la página y el componente son reutilizables en cualquiera de las dos ubicaciones.

---

### `frontend/src/components/DropzoneEvidencia.tsx` (component, file-I/O cliente)

**Analog:** `frontend/src/components/FormularioDecision.tsx` (validación de campo con mensajes bajo el control) + `frontend/src/components/TarjetaRecomendacion.tsx` (componente props-only con clase condicional).

**Componente props-only con clase condicional y aria** (TarjetaRecomendacion.tsx, líneas 21-60):
```tsx
interface TarjetaRecomendacionProps {
  recomendacion: Recomendacion;
  elegida: boolean;
  enElegir: (recomendacion: Recomendacion) => void;
}

export default function TarjetaRecomendacion({...}: TarjetaRecomendacionProps) {
  return (
    <article className={`cp-sugcard${elegida ? " sel" : ""}`}>
      ...
      <button type="button" className="cp-btn-elegir" aria-pressed={elegida}
              onClick={() => enElegir(recomendacion)}>...</button>
```

**Validación con errores visibles bajo el campo** (FormularioDecision.tsx, líneas 40-58):
```tsx
function registrar() {
  const nuevosErrores: typeof errores = {};
  if (!idResponsable) nuevosErrores.responsable = "Indique quién ejecutará la decisión.";
  setErrores(nuevosErrores);
  if (Object.keys(nuevosErrores).length > 0 || !idResponsable) return;
  enRegistrar({...});
}
```

**Copiar para:** dropzone propia (sketch 008 BLOQUEADO — sin librería): `<button>` + eventos nativos `onDragOver/onDragLeave/onDrop` + `<input type="file" multiple accept="image/*,.pdf" hidden>`; chips de archivos elegidos en estado del componente (los File objects viven en el padre — Pitfall 8); mensajes de rechazo con el copy del UI-SPEC ("Ese archivo no es una foto válida…"); validación cliente de tamaño/tipo es solo UX — la real es server-side.

### `frontend/src/components/Comparativo.tsx` (component, presentacional)

**Analog:** `frontend/src/components/TarjetaRecomendacion.tsx` (props-only) + clases del design system de `.github/skills/sketch-findings-movial/` (OBLIGATORIO). Cifras con `formatoPet` (formato.ts, líneas 12-14) — coma decimal; bandas solo mapeadas con `claseBanda`/`textoBanda` (formato.ts, líneas 25-50 — "SOLO mapea — NUNCA deriva una banda desde el PET en el navegador"). Aviso D-13: bloque amarillo si `ventana_completa === false`; fechas de las ventanas SIEMPRE al pie (sketch 009).

### `frontend/src/api/cliente.ts` (modificado — 4 endpoints + FormData)

**Analog:** el propio archivo.

**POST JSON existente** (cliente.ts, líneas 378-385):
```typescript
export async function registrarDecision(eventoId: number, datos: DatosDecision): Promise<Decision> {
  const respuesta = await pedir(`/api/eventos/${eventoId}/decisiones`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(datos),
  });
  return procesar<Decision>(respuesta);
}
```

**Para el multipart (RESEARCH Pattern 2):** mismo molde PERO sin header Content-Type — el navegador fija el boundary:
```typescript
export async function registrarEjecucion(decisionId: number, cuerpo: FormData): Promise<Decision> {
  const respuesta = await pedir(`/api/decisiones/${decisionId}/ejecucion`, {
    method: "POST",
    body: cuerpo, // NUNCA fijar Content-Type: el boundary lo pone el navegador
  });
  return procesar<Decision>(respuesta);
}
```
Interfaces espejo de los DTOs nuevos (`SeguimientoFila`, `Comparativo`, `ParametrosBandas`) con el patrón de comentarios "espejo de XDTO" (cliente.ts, líneas 258-296). Constante espejo `ESTADOS_DECISION_FILTRO` (líneas 298-305) se amplía con los estados activados por Fase 4.

### `frontend/src/App.tsx`, `Layout.tsx`, `Admin.tsx` (modificados)

**Analog:** los propios archivos.

**Rutas** (App.tsx, líneas 26-34): añadir `/seguimiento`, `/ejecucion/:decisionId` y la ruta del comparativo (según S-09) al `Routes` existente.
**Nav** (Layout.tsx, líneas 26-34): `<Nav.Link as={NavLink} to="/seguimiento">` junto a Decisiones.
**Sección de umbrales en Admin** (Admin.tsx, líneas 21-52): patrón `ejecutar(accion, exito)` con `EstadoCarga` y `Card` — una Card nueva "Bandas de severidad" con Form.Input numéricos + botón Guardar (PUT) reutilizando `ejecutar`.

---

## Tests — patrones de las pruebas nuevas

### `backend/tests/test_ejecucion.py`, `test_comparativos.py`, `test_parametros_bandas.py`

**Analog:** `backend/tests/test_decisiones.py` + `backend/tests/conftest.py`

**Fixtures del conftest** (conftest.py, líneas 15-66 — usar SIN cambios): `engine_prueba` (SQLite en tmp_path), `sesion_factory`, `cliente` (TestClient con `Base.metadata.create_all` explícito y override de `get_session`), `sesion_prueba`.

**Eventos/catálogos artesanales por sesión, get-or-create** (test_decisiones.py, líneas 23-73):
```python
@pytest.fixture
def catalogo(sesion_prueba: Session) -> dict:
    causa = sesion_prueba.query(CausaProbable).filter(CausaProbable.nombre == "Semáforo").first()
    if causa is None:
        causa = CausaProbable(nombre="Semáforo")
        sesion_prueba.add(causa)
        sesion_prueba.flush()
    responsable = Persona(nombre="Agente de tránsito Uno", rol="ejecucion")
    ...
    return {"causa_id": causa.id, "responsable_id": responsable.id, ...}

@pytest.fixture
def evento(sesion_prueba: Session) -> int:
    ev = EventoNearness(interseccion_id=inter.id, fecha_hora=datetime(2026, 10, 15, 8, 30),
                        pet_segundos=0.8, actor_principal_id=actor.id, fuente="simulado")
```

**Cuerpo por defecto mutable** (test_decisiones.py, líneas 75-87) — para el multipart usar `files=`/`data=` de httpx (RESEARCH Wave 0):
```python
def _cuerpo_decision(catalogo: dict, **cambios) -> dict:
    cuerpo = { "estado": "decidida", "recomendacion_id": ..., "fecha_objetivo": "2026-11-30" }
    cuerpo.update(cambios)
    return cuerpo

def test_post_crea_decision_v1_con_etiqueta_es_co(cliente, evento, catalogo) -> None:
    respuesta = cliente.post(f"/api/eventos/{evento}/decisiones", json=_cuerpo_decision(catalogo))
    assert respuesta.status_code == 201, respuesta.text
    assert cuerpo["estado_etiqueta"] == "Decidida"  # etiqueta servida por el backend
```

**Fixture de archivos de prueba:** bytes mínimos inline (`b"\xff\xd8\xff..."` para JPEG, `b"\x89PNG..."` para PNG, `b"%PDF-1.4\n"`) — sin binarios en el repo (RESEARCH Wave 0). Para el comparativo: eventos artesanales alrededor de una fecha real (antes/dentro/después de ventanas) + cambio de `ParametrosBandas` para probar el recálculo D-18.

### `frontend/src/pages/Seguimiento.test.tsx`, `RegistroEjecucion.test.tsx`, `Comparativos.test.tsx`

**Analog:** `frontend/src/pages/Decisiones.test.tsx`

**Stub de fetch global por URL + MemoryRouter + App completa** (Decisiones.test.tsx, líneas 8-88):
```tsx
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import App from "../App";

function simularApi(opciones?) {
  const urls: string[] = [];
  vi.stubGlobal("fetch", vi.fn(async (url: string) => {
    urls.push(url);
    if (url.startsWith("/api/decisiones")) {
      return { ok: true, status: 200, json: async () => cuerpo, url };
    }
    return { ok: true, status: 200, json: async () => [], url };
  }));
  return { urls };
}

function montar(ruta = "/decisiones") {
  return render(<MemoryRouter initialEntries={[ruta]}><App /></MemoryRouter>);
}
```
Fábrica de filas `function fila(sobre: Partial<...>)` con spread (líneas 15-45). Para el multipart en `RegistroEjecucion.test.tsx`: el stub de fetch inspecciona `url.startsWith("/api/decisiones/") && url.endsWith("/ejecucion")`; los File de prueba se crean con `new File([bytes], "foto.png", { type: "image/png" })`.

---

## Shared Patterns

### 1. Cerradura de proceso compartida (C-3)
**Source:** `backend/app/services/ingesta.py` líneas 34-42 (`cerradura_ingesta = _cerradura_ingesta`), consumida por `services/decisiones.py` línea 93.
**Apply to:** `ServicioEjecucion` y `ServicioParametros` (escrituras) — TODO cambio de estado o de parámetros bajo `with cerradura_ingesta:`.
```python
from app.services.ingesta import cerradura_ingesta
...
with cerradura_ingesta:
    ...validar + escribir + commit...
```

### 2. Excepciones de dominio → HTTP (404/409/422)
**Source:** `backend/app/services/decisiones.py` líneas 20-34 + `backend/app/routers/decisiones.py` líneas 55-65.
**Apply to:** todos los routers nuevos — el router traduce, el servicio lanza con mensajes en español operables.

### 3. El cliente NUNCA deriva (C-2 + regla de stack)
**Source:** `backend/app/schemas/decisiones.py` (`estado_etiqueta`), `backend/app/models/decision.py` (`ETIQUETAS_ESTADO`), `frontend/src/utils/formato.ts` (`claseBanda` — "SOLO mapea").
**Apply to:** seguimiento (`es_vencida`/`dias_vencido`/`estado_etiqueta` servidos), comparativo (bandas recalculadas server-side), admin (validación 0<X<Y en Pydantic).

### 4. Archivos por referencia en estáticos (D-23)
**Source:** `backend/app/main.py` líneas 68-76 (mount `/media` sobre `BACKEND_ROOT/"static"`), `backend/app/models/evento.py` (`video_url` String(500) relativa), `backend/app/config.py` (`clips_dir`).
**Apply to:** evidencias — binarios en `backend/static/evidencias/` (mkdir en lifespan), BD guarda `evidencias/{uuid}.{ext}`, URL servida `/media/evidencias/{uuid}.{ext}`.

### 5. Fechas: ventanas semiabiertas y date vs datetime
**Source:** `backend/app/services/priorizacion.py` líneas 151-160 (`rango_mes`), Pitfall 7 del RESEARCH.
**Apply to:** `ServicioComparativos` — ventanas `datetime(fecha_real) 00:00` ± 28 días, comparaciones `>=`/`<`; `es_vencida` compara `date` con `date.today()`.

### 6. Preferencias en localStorage con degradación silenciosa
**Source:** `frontend/src/utils/preferencias.ts` líneas 1-50 (try/catch + validación de tipo).
**Apply to:** filtro "Solo vencidos" del seguimiento (D-10) — nueva clave `cp:solo-vencidos` con la misma mecánica.

### 7. Estados de pantalla y foco (WR-01/WR-02/WR-03)
**Source:** `frontend/src/pages/Evento.tsx` líneas 41-51, 63-90, 148-178; `frontend/src/pages/Decisiones.tsx` (`solicitudVigente`).
**Apply to:** las 3 páginas nuevas — error de carga ≠ error de acción; el formulario sobrevive al fallo del POST; confirmación visible + temporizador antes de `navigate`.

### 8. Multipart en la frontera
**Source:** RESEARCH Pattern 2 + [CITED: fastapi.tiangolo.com/tutorial/request-files/].
**Apply to:** backend exige `python-multipart` (añadir a `pyproject.toml` con checkpoint:human-verify); front usa FormData SIN header Content-Type.

---

## No Analog Found

Ningún archivo de la fase quedó sin análogo. Los dos únicos mecanismos sin precedente directo en el repo (upload multipart y tabla de parámetros de una fila) están cubiertos por: (a) el esbozo completo de RESEARCH Pattern 2 (`guardar_evidencia` con magic bytes) y Pattern 3 (`banda_de` parametrizada + seed), y (b) los patrones get-or-create de `seed_catalogos.py`/`ingesta.py` que sí existen. El escenario demo de ejecuciones (D-19/D-20) no tiene análogo completo, pero se compone del patrón de siembra idempotente de `seed_catalogos.py` + las constantes de calibración de `generador.py` (`MESES_EXPANSION`, líneas 63-70) + la guardia de decisiones de `ingesta.py` líneas 213-231 (Pitfall 6: sembrado idempotente por marca determinista).

## Metadata

**Analog search scope:** `backend/app/models/`, `backend/app/routers/`, `backend/app/services/`, `backend/app/schemas/`, `backend/tests/`, `frontend/src/pages/`, `frontend/src/components/`, `frontend/src/api/`, `frontend/src/utils/`
**Files scanned:** 24 análogos leídos (todos verificados como git-tracked)
**Pattern extraction date:** 2026-11-23
**Fuentes complementarias:** 04-CONTEXT.md, 04-RESEARCH.md (Patterns 1-5, Pitfalls 1-8), `.github/skills/sketch-findings-movial/` (design system obligatorio para el front)
