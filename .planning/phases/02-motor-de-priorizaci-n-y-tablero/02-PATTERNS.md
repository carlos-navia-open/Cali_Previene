# Fase 2: Motor de priorización y tablero - Mapa de patrones

**Mapeado:** 2026-11-18
**Archivos analizados:** 14 (nuevos + modificados + eliminados)
**Análogos encontrados:** 13 / 14

## Clasificación de archivos

| Archivo nuevo/modificado | Rol | Flujo de datos | Análogo más cercano | Calidad |
|--------------------------|-----|----------------|---------------------|---------|
| `backend/app/services/priorizacion.py` | service | CRUD (consultas SELECT + agregación) | `backend/app/services/ingesta.py` + estilo de consulta de `backend/app/routers/eventos.py` | role-match |
| `backend/app/routers/prioridades.py` | route | request-response | `backend/app/routers/eventos.py` | exact |
| `backend/app/schemas/api.py` (extender) | config (DTOs) | transform | él mismo + DTOs inline de `routers/eventos.py` | exact |
| `backend/app/main.py` (extender) | config | — | él mismo (registro de routers) | exact |
| `backend/tests/test_priorizacion.py` | test | CRUD | `backend/tests/test_api.py` + `conftest.py` | exact |
| `frontend/src/pages/Tablero.tsx` | component (página) | request-response | `frontend/src/pages/Admin.tsx` | exact |
| `frontend/src/components/TablaPrioridades.tsx` | component | transform | `Admin.tsx` (render condicional) + `Layout.tsx` | role-match |
| `frontend/src/components/PanelExplicacion.tsx` | component | request-response | `frontend/src/components/ConfirmacionAccion.tsx` | exact |
| `frontend/src/components/IndicadoresMes.tsx` | component | transform | `Admin.tsx` (tarjetas Card) | role-match |
| `frontend/src/components/FiltrosTablero.tsx` | component | request-response | `Admin.tsx` (estado + callbacks) | role-match |
| `frontend/src/components/CoachMark.tsx` | component | event-driven (localStorage) | `ConfirmacionAccion.tsx` (patrón de cierre) — lógica localStorage sin análogo en código | partial |
| `frontend/src/api/cliente.ts` (extender) | service (cliente HTTP) | request-response | él mismo | exact |
| `frontend/src/utils/formato.ts` | utility | transform | `formatearFecha()` en `Admin.tsx` (líneas 13-16) | partial |
| `frontend/src/index.css` (extender) | config (estilos) | — | él mismo | exact |
| `frontend/src/App.tsx` + `App.test.tsx` (extender) | config / test | — | él mismo | exact |
| `frontend/src/pages/Inicio.tsx` | — | — | ELIMINAR (D-03); su contenido muere, `App.tsx` apunta a `Tablero` | — |

Nota: todos los análogos verificados como rastreados por git (`git ls-files`).

---

## Asignaciones de patrones

### `backend/app/routers/prioridades.py` (route, request-response)

**Análogo:** `backend/app/routers/eventos.py` — copiar su estructura completa.

**Encabezado e imports** (líneas 1-16 de `eventos.py`):
```python
"""API de consulta de eventos nearness paginada (DATA-02).
...
Pydantic valida los query params; SQLAlchemy parametriza (T-1-05).
"""
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import EventoNearness

router = APIRouter(tags=["eventos"])
```

**Firma del endpoint con filtros + paginación** (líneas 43-52):
```python
@router.get("/eventos", response_model=PaginaEventosDTO)
def listar_eventos(
    interseccion_id: int | None = None,
    actor_id: int | None = None,
    ...
    offset: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: Session = Depends(get_session),
) -> PaginaEventosDTO:
```
Para `prioridades.py`: mismo esqueleto, con `anio: int, mes: int` REQUERIDOS (D-09) y
`franja: Literal["manana", "tarde", "noche"] | None = None` (D-10). El `total` se calcula
con `select(func.count()).select_from(consulta.subquery())` (líneas 94-95 de `eventos.py`)
— mismo contrato `total/offset/limit` que `PaginaEventosDTO` (líneas 38-43).

**Encadenado de filtros condicionales** (líneas 54-93):
```python
consulta = select(EventoNearness)
if interseccion_id is not None:
    consulta = consulta.where(EventoNearness.interseccion_id == interseccion_id)
if actor_id is not None:
    ...  # principal o (principal | secundario) — D-17 de Fase 1
```
Nunca f-strings en SQL (T-1-01). El orden estable usa una segunda clave:
`.order_by(EventoNearness.fecha_hora, EventoNearness.id)` (línea 97) — para la cascada,
la clave final es `EventoNearness.id.asc()` (paginación sin filas repetidas).

**Sin manejo de errores propio:** los routers de consulta del proyecto NO usan try/except
(las excepciones las maneja FastAPI; los 404/409 solo existen en `admin_ingesta.py` para
escritura). `/api/prioridades` es de solo lectura — no se necesita.

### `backend/app/services/priorizacion.py` (service, CRUD + agregación)

**Análogo:** `backend/app/services/ingesta.py` — copiar la forma de la clase de servicio.

**Estructura de clase de servicio con inyección de sesión** (líneas 29-33 de `ingesta.py`):
```python
class ServicioIngesta:
    """Orquesta el proveedor y la persistencia todo-o-nada (D-11)."""

    def __init__(self, session: Session, proveedor: ProveedorEventos | None = None) -> None:
        self.session = session
        self.proveedor = proveedor or get_proveedor()
```
Para `ServicioPriorizacion`: `__init__(self, session: Session)` y métodos
`prioridades(...)` / `indicadores(...)` / `periodos()` que devuelven los DTOs.
El router instancia `ServicioPriorizacion(session)` dentro del handler.

**Excepciones de dominio como clases propias** (líneas 23-24 de `ingesta.py`):
```python
class FuenteYaCargada(ValueError):
    """La fuente ya tiene eventos cargados; se sugiere recargar (409)."""
```
Solo si el servicio necesita señalar algo (p. ej. mes inválido); la consulta de
prioridades es total (meses sin datos → `total: 0`, no error).

**Estilo de consultas SQLAlchemy 2.0** — de `eventos.py` y `ingesta.py`:
```python
from sqlalchemy import func, select
total = int(session.scalar(select(func.count()).select_from(...)) or 0)   # eventos.py:94
existentes = self.session.scalar(select(func.count(EventoNearness.id)).where(...))  # ingesta.py:48
filas = session.scalars(consulta.order_by(...).offset(offset).limit(limit)).all()   # eventos.py:96-98
```
El modelo `EventoNearness` ya tiene lo necesario [VERIFIED: `backend/app/models/evento.py:33-53`]:
`pet_segundos: Mapped[float]`, `actor_principal_id`, `actor_secundario_id` nullable,
`interseccion_id`, `fecha_hora: Mapped[datetime]`, `es_simulado`, `video_url`, y el índice
`ix_evento_actor_principal_pet` (líneas 16-19) creado para esta fase.

**Convención de documentación:** docstring de módulo citando decisiones (D-XX, PRIOR-XX)
y constantes de módulo con comentario justificativo (como `_cerradura_ingesta` en
`ingesta.py:21-22`). La cascada vive aquí, NUNCA en el navegador (decisión de stack).

---

### `backend/app/schemas/api.py` (extender — DTOs de respuesta)

**Análogo:** él mismo + DTOs inline de `routers/eventos.py`.

**Estilo Pydantic v2 del proyecto** (`schemas/api.py:1-21`):
```python
"""DTOs de la API (Pydantic v2 valida toda la frontera — ASVS V5)."""
from datetime import date, datetime
from pydantic import BaseModel

class EstadoIngestaDTO(BaseModel):
    """Resumen de estado D-20 para /admin."""
    total_eventos: int
    periodo_inicio: date | None = None
    ...
```
**Con `from_attributes`** cuando el DTO se construye desde un ORM (`eventos.py:29-31`):
```python
    # IN-03: estilo Pydantic v2 (class Config es deprecado desde la 2.0).
    model_config = ConfigDict(from_attributes=True)
```
Nuevos DTOs (RESEARCH, sección "Code Examples"): `PrioridadDTO` (con `rank`, `banda`,
`es_actor_prioritario`, `recurrencia` calculados en backend), `PaginaPrioridadesDTO`
(mismo contrato `total/offset/limit` de `PaginaEventosDTO`), `IndicadoresDTO`
(campos `| None` para "sin datos"), `PeriodoDTO` (`anio`, `mes`, `etiqueta` es-CO).
Comentario de decisión en cada campo no obvio, como en `evento.py:46-49`.

---

### `backend/app/main.py` (extender — registro del router)

**Análogo:** él mismo. Registrar ANTES del montaje `/media` y del catch-all del SPA
(Pitfall 12 de RESEARCH) — líneas 46-49:
```python
app.include_router(admin_ingesta.router, prefix="/api")
app.include_router(catalogos.router, prefix="/api")
app.include_router(eventos.router, prefix="/api")
```
Añadir `app.include_router(prioridades.router, prefix="/api")` en ese bloque y
`prioridades` en el import de la línea 16: `from app.routers import admin_ingesta, catalogos, eventos, prioridades`.
NO tocar nada por debajo de la línea 52 (montaje `/media`, catch-all condicional).

### `backend/tests/test_priorizacion.py` (test, CRUD)

**Análogo:** `backend/tests/test_api.py` + `conftest.py`.

**Fixture de cliente con datos cargados** (`test_api.py:10-14`):
```python
@pytest.fixture
def cliente_con_datos(cliente: TestClient) -> TestClient:
    """Cliente con la fuente simulada ya cargada."""
    respuesta = cliente.post("/api/admin/ingesta")
    assert respuesta.status_code == 201
    return cliente
```
**Fixture de sesión directa para obtener IDs reales** (`test_api.py:17-31`):
```python
@pytest.fixture
def sesion_datos(sesion_prueba) -> Iterator[Session]:
    with sesion_prueba:
        yield sesion_prueba

def _ids(sesion: Session) -> tuple[int, int]:
    from app.models import ActorVial, Interseccion
    inter = sesion.query(Interseccion).order_by(Interseccion.id).first()
    ...
```
**Afirmaciones de contrato a replicar:** paginación estable sin solapamiento entre páginas
(`test_api.py:70-89`), filtro que no coincide → vacío con 200 y no error
(`test_api.py:96-103`), contrato de IDs con nombres resueltos por catálogos
(`test_api.py:64-68`). Para la cascada (Pitfall 1 de RESEARCH): afirmar que un evento de
motociclista con PET 3,80 s aparece ANTES que uno de automovilistas con PET 1,40 s.

**Limitación clave de los fixtures:** la fuente simulada carga meses fijos (feb–oct 2026,
`MESES_EXPANSION` en `generador.py:60-67`); los tests de mes deben usar esas fechas,
no `date.today()`. Si se necesita control fino de la cascada, insertar eventos directos
con `sesion_datos` (patrón de `test_calibracion.py` con horas valle 2–5 a.m.).

---

### `frontend/src/pages/Tablero.tsx` (component página, request-response)

**Análogo:** `frontend/src/pages/Admin.tsx` — copiar su esqueleto de página.

**Estado + carga inicial con manejo de error en español** (`Admin.tsx:29-45`):
```tsx
const [estado, setEstado] = useState<EstadoIngesta | null>(null);
const [mensajeError, setMensajeError] = useState<string | null>(null);

useEffect(() => {
  obtenerEstadoIngesta()
    .then(setEstado)
    .catch((error: Error) => setMensajeError(error.message));
}, []);
```
Para el tablero: 4 cargas paralelas (`obtenerPeriodos`, `obtenerPrioridades`,
`obtenerIndicadores`, catálogos) con `Promise.all` o estados independientes; el mes
se inicializa con el primero de `/api/periodos` (Pitfall 11: NUNCA `new Date()`).

**Render condicional por estado de datos** (`Admin.tsx:60-95`):
```tsx
{mensajeError && (
  <Alert variant="danger" role="alert" data-testid="mensaje-error">
    {mensajeError}
  </Alert>
)}
<Card className="shadow-sm mb-3">
  <Card.Body>
    <Card.Title>...</Card.Title>
```
**Spinner de carga** (`Admin.tsx:104-110`):
```tsx
<Spinner as="span" size="sm" className="me-2" aria-hidden="true" />
```
**DOS estados vacíos con copy bloqueado** (D-08 vs filtros sin resultados — Pitfall 9):
distinguir con `total_eventos == 0` global (estado D-08 + botón a `/admin` con
`<Link to="/admin">` como en `Inicio.tsx:36`) frente a `total == 0` filtrado.

**Eliminación de `Inicio.tsx`:** borrar el archivo; en `App.tsx:29` cambiar
`import Inicio from "./pages/Inicio"` → `import Tablero from "./pages/Tablero"` y
`<Route path="/" element={<Inicio />} />` → `<Route path="/" element={<Tablero />} />`.

### `frontend/src/components/PanelExplicacion.tsx` (component, modal)

**Análogo:** `frontend/src/components/ConfirmacionAccion.tsx` — ÚNICO modal del código.

**Props tipadas + cierre por estado** (líneas 5-17):
```tsx
interface ConfirmacionAccionProps {
  titulo: string;
  ...
  abierto: boolean;
  enConfirmar: () => void;
  enCancelar: () => void;
}
```
**Devolución de foco al elemento que abrió** (líneas 33-41):
```tsx
const botonQueAbrio = useRef<HTMLElement | null>(null);

useEffect(() => {
  if (!abierto) return;
  botonQueAbrio.current = document.activeElement as HTMLElement;
  return () => {
    // Devolver el foco al botón que abrió el modal, solo al cerrar.
    botonQueAbrio.current?.focus();
  };
}, [abierto]);
```
**Modal de react-bootstrap con aria** (líneas 43-49):
```tsx
<Modal show={abierto} onHide={enCancelar} centered aria-labelledby="titulo-confirmacion">
```
Diferencias para `PanelExplicacion` (según 02-UI-SPEC.md / RESEARCH Pattern 6):
`backdropClassName="cp-mascara"`, `dialogClassName="cp-panel"`, `contentClassName`,
`aria-labelledby="panel-titulo"`, y `CloseButton` con `aria-label="Cerrar"` SIEMPRE
(Pitfall 6: el default es "Close" en inglés). El cierre triple (Esc / ✕ / clic en capa)
lo resuelve `onHide` nativamente.

---

### `frontend/src/api/cliente.ts` (extender — cliente HTTP tipado)

**Análogo:** él mismo. Copiar el patrón de las 3 piezas:

1. **Interfaz del contrato** (líneas 7-21): `export interface EstadoIngesta { ... }` —
   añadir `Prioridad`, `PaginaPrioridades`, `Indicadores`, `Periodo` espejando los DTOs.
2. **Función GET con `pedir` + `procesar`** (líneas 55-58):
```ts
export async function obtenerEstadoIngesta(): Promise<EstadoIngesta> {
  const respuesta = await pedir("/api/admin/ingesta/estado");
  return procesar<EstadoIngesta>(respuesta);
}
```
3. **Docstring JSDoc con el endpoint** (línea 54): `/** GET /api/admin/ingesta/estado — resumen D-20. */`

NO duplicar `procesar`/`pedir`: toda llamada nueva pasa por ellas (manejo de
`ErrorApi` + mensaje de red en español IN-09, líneas 25-49). Query params con
`URLSearchParams` o interpolación simple — el archivo aún no los usa; seguir el
estilo más simple posible.

---

### `frontend/src/utils/formato.ts` (utility, transform)

**Análogo parcial:** `formatearFecha()` en `Admin.tsx:13-16`:
```tsx
function formatearFecha(valor: string | null): string {
  if (!valor) return "—";
  return valor.slice(0, 10);
}
```
Ese helper vive inline en la página; `formato.ts` lo extrae a módulo propio con
`Intl` (RESEARCH "Formateadores es-CO"): `formatoPet(pet)` → "0,74 s" (coma decimal
+ unidad, Pitfall 5), `formatoFechaHora(iso)` → "12 oct 2026 · 17:42",
`bandaDe(pet)` → clase CSS (la banda canónica la calcula el backend; esta solo
mapea a clases). Nada de `String(pet).replace(".", ",")` ad-hoc.

---

### Componentes de tabla, filtros, indicadores y coach-mark

**Análogo general:** `Admin.tsx` (composición de Cards/estado/callbacks) y
`Layout.tsx` (componente puro de presentación con props).

**Componente puro con props tipadas** (`Layout.tsx:6-9`):
```tsx
interface LayoutProps {
  children: ReactNode;
}
```
**Callbacks hacia el padre** (patrón de `ConfirmacionAccion.tsx:14-16`):
`enConfirmar`/`enCancelar` → `FiltrosTablero` recibe `valor` + `enCambiar*`
(componente controlado); `TablaPrioridades` recibe filas + `enAbrirDetalle` +
`fijadas` + `enAlternarFijado`. Sin estado de datos dentro de estos componentes.

**Columna Fijar SIEMPRE al final de la tabla** (corrección doble de la usuaria,
`sketch-findings-movial/references/000-transversales.md`). `aria-label` de la
estrella: "Fijar intersección {nombre}" / "Quitar fijación de {nombre}".

**localStorage con degradación silenciosa** (RESEARCH Pattern 5, sin análogo en el
código — copy tal cual del research): claves `cp:intersecciones-fijadas` y
`cp:coach-visto`; `try/catch` con retorno `[]` (modo privado). jsdom lo soporta
en los tests. `CoachMark.tsx` reutiliza el patrón de cierre del modal
(`ConfirmacionAccion.tsx`) para su aviso de primera visita.

**Iconos:** solo glifos Unicode (★ ☆ › ✕ ▶ 🕐 🚨 ⏱️ 📍 🏍️ 📡) — PROHIBIDO instalar
librería de iconos en esta fase.

### `frontend/src/index.css` (extender) y `index.html` (fuentes)

**Análogo:** él mismo. La estructura actual (`index.css:1-52`): comentario de
justificación con referencias (D-19, sketch del PMV), `:root` con variables
`--cp-*`, reglas de foco visible, clases `cp-severidad-*`. Extender con los tokens
del tema del skill `sketch-findings-movial/sources/themes/default.css`
(`--color-bg: #f4f6f9`, `--font-display: 'Space Grotesk'`, `--radius-lg: 14px`,
`--shadow-lg`, etc.), alineando `--cp-fondo: #f3f6fa` → `#F4F6F9`. Mantener las
clases `cp-severidad-*` o migrar a los patrones `.banda`/`.pet-num` del skill.

**Fuentes Google** (`Inter`, `Space Grotesk`, `IBM Plex Mono`): `<link>` en
`frontend/index.html` — pendiente desde Fase 1, no existe hoy.

---

### `frontend/src/App.test.tsx` (actualizar smoke)

**Análogo:** él mismo. La aserción del placeholder viejo (`App.test.tsx:31-33`):
```tsx
expect(
  screen.getByText(/Bienvenido a Cali Previene/i),
).toBeInTheDocument();
```
DEBE actualizarse al copy del tablero en la MISMA tarea que crea `Tablero.tsx`
(Pitfall 10). El patrón de `fetch` simulado (líneas 17-24) se extiende para
responder `/api/periodos`, `/api/prioridades`, `/api/indicadores` — ver el mock
más completo de `Admin.test.tsx:41-70` (`respuestaJson`, ruteo por URL + método,
estado mutable).

---

## Patrones compartidos

### Validación en la frontera (backend)
**Fuente:** `backend/app/routers/eventos.py` (Query con límites) + `schemas/api.py`
**Aplicar a:** `routers/prioridades.py`
```python
offset: int = Query(0, ge=0),
limit: int = Query(100, ge=1, le=1000),
```

### SQL parametrizado, sin f-strings (T-1-01)
**Fuente:** `routers/eventos.py:54-97`, `routers/catalogos.py:2-4`
**Aplicar a:** todo el servicio `priorizacion.py`
```python
consulta = select(EventoNearness)
if interseccion_id is not None:
    consulta = consulta.where(EventoNearness.interseccion_id == interseccion_id)
```

### Literales en español (UI y errores de red)
**Fuente:** `api/cliente.ts:39-41` ("No se pudo conectar con el servidor."),
`Admin.tsx` (todos los textos), `Layout.tsx:38-41` (nombre de la fuente:
"Plataforma central CGM Cali y analítica de tráfico" — NUNCA otra marca).
**Aplicar a:** todos los componentes nuevos. Prohibidos en UI: "near-miss", "KPI",
punto decimal en PET, insignias de confianza (D-12/D-14).

### Accesibilidad básica
**Fuente:** `index.css:22-31` (foco visible), `ConfirmacionAccion.tsx` (foco
devuelto + `aria-labelledby`), `Admin.tsx` (`role="alert"`, `data-testid`).
**Aplicar a:** tabla (botones de fijar con `aria-label`), panel (cierre triple),
tooltips con `OverlayTrigger` + `trigger={['hover','focus']}`.

### Fixtures de prueba backend
**Fuente:** `tests/conftest.py` (engine SQLite temporal + override de `get_session`)
**Aplicar a:** `test_priorizacion.py` — reutilizar `cliente`, `sesion_prueba`,
`cliente_con_datos` tal como están; NO duplicar fixtures.

## Sin análogo encontrado

| Archivo | Rol | Flujo de datos | Razón |
|---------|-----|----------------|-------|
| `frontend/src/components/CoachMark.tsx` | component | event-driven (localStorage) | No existe ningún uso de localStorage en el código; copiar la lógica de RESEARCH Pattern 5 y el patrón de cierre de `ConfirmacionAccion.tsx` |

## Metadatos

**Alcance de búsqueda:** `backend/app/` (routers, services, schemas, models), `backend/tests/`, `frontend/src/` (pages, components, api, css)
**Archivos leídos:** 14 análogos + 2 documentos de fase
**Fecha de extracción:** 2026-11-18
