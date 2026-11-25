# Fase 5: Roles, seguridad y exportación — Mapa de patrones

**Mapeado:** 2026-11-25
**Archivos analizados:** 24 (10 nuevos backend, 2 servicios nuevos, 5 nuevos frontend, 7 modificados)
**Análogos encontrados:** 20/24 (4 sin análogo — primer módulo de auth, primer Context React, primer generador de documentos, primer guard de ruta)

> Todas las rutas de análogos verificadas como git-tracked (`git ls-files`) — ningún espejo de instalación.

## Clasificación de archivos

| Archivo nuevo/modificado | Rol | Flujo de datos | Análogo más cercano | Calidad del match |
|--------------------------|-----|----------------|---------------------|-------------------|
| `backend/app/auth.py` | utility (dependencias FastAPI) | request-response | `backend/app/db.py` (módulo transversal con dependencia `get_session`) | role-match |
| `backend/app/models/usuario.py` | model | CRUD | `backend/app/models/persona.py` + `backend/app/models/ejecucion.py` | exact |
| `backend/app/schemas/usuarios.py` | schema | transform | `backend/app/schemas/parametros.py` | exact |
| `backend/app/routers/auth.py` | router | request-response | `backend/app/routers/admin_ingesta.py` | role-match |
| `backend/app/routers/admin_usuarios.py` | router | CRUD | `backend/app/routers/admin_ingesta.py` + `backend/app/routers/parametros.py` | exact |
| `backend/app/routers/admin_bitacora.py` | router | CRUD (solo lectura) | `backend/app/routers/parametros.py` | exact |
| `backend/app/routers/exportaciones.py` | router | file-I/O | `backend/app/routers/ejecucion.py` | role-match |
| `backend/app/routers/media.py` | router | file-I/O | `backend/app/main.py` (catch-all SPA, guard CR-01) | exact |
| `backend/app/services/exportacion_pdf.py` | service | transform | `backend/app/services/comparativos.py` | role-match |
| `backend/app/services/exportacion_xlsx.py` | service | transform | `backend/app/services/comparativos.py` | role-match |
| `backend/app/main.py` (mod) | config (wiring) | request-response | sí mismo (mount/lifespan a ajustar) | exact |
| Routers existentes ×10 (mod) | router | request-response | `backend/app/routers/admin_ingesta.py` (declaración de dependencias) | exact |
| `backend/app/services/ejecucion.py` (mod) | service | CRUD | sí mismo (guard "no juez y parte" D-06 a extender con propiedad D-01) | exact |
| `backend/pyproject.toml` (mod) | config | — | sí mismo (lista `dependencies`) | exact |
| `backend/tests/test_auth.py` | test | request-response | `backend/tests/test_decisiones.py` | exact |
| `backend/tests/test_roles_matriz.py` | test | request-response | `backend/tests/test_decisiones.py` (fixtures artesanales + parametrización) | exact |
| `backend/tests/test_bitacora.py` | test | file-I/O | `backend/tests/test_decisiones.py` + `conftest.py` (`evidencias_tmp`) | role-match |
| `backend/tests/test_exportacion.py` | test | transform | `backend/tests/test_decisiones.py` | role-match |
| `frontend/src/contexto/SesionContexto.tsx` | store/provider | event-driven | — (primer Context React del proyecto) | sin análogo |
| `frontend/src/components/RutaProtegida.tsx` | component (guard) | request-response | — (primer guard de ruta; wiring en `frontend/src/App.tsx`) | sin análogo |
| `frontend/src/pages/Login.tsx` | component (page) | request-response | `frontend/src/pages/Admin.tsx` | role-match |
| `frontend/src/pages/MisCasos.tsx` | component (page) | CRUD | `frontend/src/pages/Decisiones.tsx` | exact |
| `frontend/src/pages/Exportar.tsx` | component (page) | file-I/O | `frontend/src/pages/Admin.tsx` | role-match |
| `frontend/src/api/cliente.ts` (mod) | api client | request-response | sí mismo (funciones `pedir`/`procesar` a extender) | exact |
| `frontend/src/components/Layout.tsx` (mod) | component | request-response | sí mismo (Nav a condicionar por rol) | exact |
| `frontend/src/pages/Admin.tsx` (mod) | component (page) | CRUD | sí mismo (patrón de tarjetas por sección a extender) | exact |
| `frontend/src/App.tsx` (mod) | route config | request-response | sí mismo (`<Routes>` a envolver) | exact |
| Tests frontend (Login, menú por rol, Exportar, modal Usuarios) | test | component | `frontend/src/pages/Admin.test.tsx` / `frontend/src/components/Layout.test.tsx` | exact |

## Asignaciones de patrones

### `backend/app/auth.py` (utility, request-response) — NUEVO

**Análogo:** `backend/app/db.py` — módulo transversal de infraestructura con la ÚNICA dependencia FastAPI existente (`get_session` con `yield`); `auth.py` replica esa forma con `usuario_actual`/`require_rol`.

**Patrón de dependencia con yield** (`backend/app/db.py`, líneas 43-46):
```python
def get_session() -> Iterator[Session]:
    """Una sesión por request (patrón del tutorial oficial de FastAPI)."""
    with SessionLocal() as session:
        yield session
```
**Cómo copiarlo:** `usuario_actual(...)` es otra dependencia con `Depends(get_session)` + lectura de cookie; `require_rol(*roles)` es una fábrica que devuelve una dependencia (cierro sobre los roles, ver RESEARCH Pattern 3). Constantes de módulo en mayúsculas arriba del todo (como `CUATRO_SEMANAS` en `services/comparativos.py` líneas 26-30): `MINUTOS_INACTIVIDAD = 30`, `NOMBRE_COOKIE = "sesion_cali_previene"`, `ROLES_USUARIO = ("consulta", "decision", "operacion", "administracion")`.

### `backend/app/models/usuario.py` (model, CRUD) — NUEVO

**Análogo exacto:** `backend/app/models/persona.py` (catálogo con rol validado en schema, Index, String acotado) — completo, 19 líneas:
```python
class Persona(Base):
    __tablename__ = "persona"
    __table_args__ = (Index("ix_persona_rol", "rol"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120), unique=True)
    # Valores válidos: "decision" (quien registra) | "ejecucion" (quien ejecuta).
    # La validación del valor vive en el schema (Literal), no en la BD — patrón D-08.
    rol: Mapped[str] = mapped_column(String(20))
```

**Patrón de FK + DateTime + docstring de decisión** (`backend/app/models/ejecucion.py`, líneas 32-52):
```python
class Ejecucion(Base):
    """..."""
    __tablename__ = "ejecucion"
    __table_args__ = (
        # Consulta principal: la ejecución (vigente) de un caso.
        Index("ix_ejecucion_decision", "decision_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    decision_id: Mapped[int] = mapped_column(ForeignKey("decision.id"), index=True)
    responsable_id: Mapped[int] = mapped_column(ForeignKey("persona.id"))
    nota: Mapped[str] = mapped_column(String(2000))  # D-01: obligatoria, qué se hizo
    fecha_real: Mapped[date] = mapped_column(Date)  # D-02: fecha real obligatoria
    # Fecha de registro naive local (mismo Supuesto A8 de Fase 3).
    fecha_registro: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
```
**Cómo copiarlo:** `Usuario`/`Sesion`/`BitacoraDescarga` usan `Mapped[...] = mapped_column(...)` con FK `"persona.id"` (unique en `usuario.persona_id`), `String(n)` acotados, `DateTime, default=datetime.now` (naive local, Supuesto A8), `Index` con nombre `ix_<tabla>_<campo>`. Docstring de clase cita las decisiones D-xx. **Exportar los 3 modelos en `backend/app/models/__init__.py`** (patrón de los modelos existentes). ⚠ `Usuario.rol` NO reutiliza el espacio de valores de `Persona.rol` (Pitfall 5 de RESEARCH).

### `backend/app/schemas/usuarios.py` (schema, transform) — NUEVO

**Análogo exacto:** `backend/app/schemas/parametros.py` (completo, 18 líneas) — validación cruzada con `model_validator` y mensaje en español operable:
```python
class ParametrosBandasDTO(BaseModel):
    """Umbrales de bandas — la validación 0 < crítico < alto vive en Pydantic
    y responde 422 automática con el mensaje operable."""

    critico_max: float = Field(gt=0)
    alto_max: float = Field(gt=0)

    @model_validator(mode="after")
    def _validar_orden(self) -> "ParametrosBandasDTO":
        if self.alto_max <= self.critico_max:
            raise ValueError(
                "El umbral alto debe ser mayor que el crítico (0 < crítico < alto)."
            )
        return self
```
**Cómo copiarlo:** `UsuarioNuevoDTO`/`UsuarioEditaDTO` con `rol: Literal["consulta", "decision", "operacion", "administracion"]` (patrón D-08: el Literal vive en el schema, no en la BD) y `contrasena: str = Field(min_length=8)` (A6). Mensajes de error en español. `UsuarioListaDTO`/`UsuarioDetalleDTO` sin `password_hash` (nunca sale de la API).

### `backend/app/routers/auth.py` + `admin_usuarios.py` + `admin_bitacora.py` (router, request-response/CRUD) — NUEVOS

**Análogo exacto:** `backend/app/routers/admin_ingesta.py` (completo, 58 líneas) — router delgado que delega en servicio, traduce excepciones de dominio a HTTP con `detail` en español:
```python
router = APIRouter(prefix="/admin/ingesta", tags=["administración"])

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

**Patrón de PUT con DTO** (`backend/app/routers/parametros.py`, líneas 28-40):
```python
@router.put("/bandas", response_model=ParametrosBandasDTO)
def actualizar_bandas(
    cuerpo: ParametrosBandasDTO,
    session: Session = Depends(get_session),
) -> ParametrosBandasDTO:
    """Actualiza los umbrales (0 < crítico < alto — validación server-side). ..."""
    fila = guardar_parametros(session, cuerpo)
    return ParametrosBandasDTO(critico_max=fila.critico_max, alto_max=fila.alto_max)
```
**Cómo copiarlo:** `admin_usuarios.py` usa `prefix="/admin/usuarios", tags=["administración"]` con GET listar / POST crear (201) / PUT editar / POST `/{id}/restablecer` (D-05/D-06); `admin_bitacora.py` con GET solo lectura paginado. **Diferencia clave con los análogos:** cada endpoint añade `usuario: Usuario = Depends(require_rol("administracion"))` — la dependencia de rol es el cambio transversal de esta fase (ver Patrones compartidos).

### `backend/app/routers/exportaciones.py` (router, file-I/O) — NUEVO

**Análogo:** `backend/app/routers/ejecucion.py` — router que recibe/entrega archivos y construye DTOs con helpers privados `_` del módulo (líneas 26-51):
```python
def _evidencias_de_sesion(session: Session, ejecucion_id: int) -> list[EvidenciaDTO]:
    """Evidencias de una ejecución con la URL servida computada server-side
    (patrón video_url: el cliente solo muestra `/media/{ruta}`)."""
    filas = session.scalars(
        select(Evidencia)
        .where(Evidencia.ejecucion_id == ejecucion_id)
        .order_by(Evidencia.id)
    ).all()
    return [...]
```
**Y la traducción de errores de dominio por código HTTP** (líneas 96-105): `404` no encontrado, `409` estado inválido, `422` dato inválido — misma tabla para exportaciones (intersección sin ejecuciones → 404, rango `desde > hasta` → 422).
**Cómo copiarlo:** 4 endpoints GET que devuelven `Response(content=bytes, media_type=..., headers={"Content-Disposition": 'attachment; filename="..."'} )` (RESEARCH Pattern 5), cada uno con `Depends(require_rol(...))` según D-02 y `session.add(BitacoraDescarga(...))` antes del `commit` (D-10). El rango propio `desde`/`hasta` como Query params (D-13) — NO reutilizar el selector de mes del tablero.

### `backend/app/routers/media.py` (router, file-I/O) — NUEVO

**Análogo exacto:** `backend/app/main.py` — el catch-all del SPA ya resuelve el path traversal que este router necesita (líneas 127-139):
```python
    @app.get("/{ruta:path}", include_in_schema=False)
    def spa(ruta: str) -> FileResponse:
        # Pitfall 6: cinturón y tirantes — /api y /media jamás caen aquí.
        if ruta.startswith(("api/", "media/")) or ruta in ("api", "media"):
            from fastapi import HTTPException

            raise HTTPException(status_code=404, detail="Recurso no encontrado")
        # CR-01: resolver y validar que el candidato quede DENTRO de _DIST.
        # Uvicorn hace unquote del path: una ruta tipo /%2e%2e/%2e%2e produce
        # "../../..." y serviría archivos fuera del SPA (lectura arbitraria).
        candidato = (_DIST / ruta).resolve()
        if ruta and candidato.is_file() and candidato.is_relative_to(_DIST.resolve()):
            return FileResponse(candidato)
        return FileResponse(_DIST / "index.html")
```
**Cómo copiarlo:** `GET /media/{ruta:path}` con `usuario_actual`, `candidato = (raiz_static / ruta).resolve()` + `is_relative_to(raiz_static.resolve())` (mismo guard CR-01) → `FileResponse(candidato)`; sin sesión → 401; ruta inexistente o fuera de la raíz → 404. Para `evidencias/` opcionalmente verificar propiedad (D-01/IDOR). **Este router REEMPLAZA el `app.mount("/media", StaticFiles(...))` de `main.py`** (líneas 108-123) — Pitfall 1 de RESEARCH.

### `backend/app/services/exportacion_pdf.py` / `exportacion_xlsx.py` (service, transform) — NUEVOS

**Análogo:** `backend/app/services/comparativos.py` — servicio con `Session` inyectada por constructor, excepciones de dominio propias, `select` tipado y constantes de módulo (líneas 38-50):
```python
class ComparativoNoDisponible(LookupError):
    """La intersección no existe o no tiene intervenciones ejecutadas (→ 404)."""


class ServicioComparativos:
    """Cálculo del impacto de las intervenciones por intersección."""

    def __init__(self, session: Session) -> None:
        self.session = session
```
**Y el patrón de agregación en memoria** (líneas 92-103): recorrer filas, contar por clave, trackear mínimo — la misma forma sirve para armar las filas del Excel (qué/quién/cuándo/estado, D-12) y las hojas del crudo (D-14).
**Cómo copiarlo:** funciones puras que reciben la sesión (o los DTOs ya calculados) y devuelven `bytes` — `ficha_pdf(datos) -> bytes`, `generar_excel_crudo(session) -> bytes` (RESEARCH Pattern 5). `ServicioComparativos.comparativo()` (EXPORT-03) se CONSUME, no se modifica. PET como float crudo en celdas (Pitfall 7). Marca "DATOS SIMULADOS · PILOTO" + nota Ley 1581 en TODOS los documentos (D-11/D-15).

### `backend/app/main.py` (mod, config/wiring)

**Cambios sobre sí mismo (3, todos con patrón ya presente en el archivo):**
1. **Lifespan — seed del primer admin** junto a los seeds existentes (líneas 28-37): mismo bloque `with db_module.SessionLocal() as sesion:` que ya ejecuta `sembrar_catalogos` y `sembrar_parametros` — agregar `sembrar_admin_inicial(sesion)` idempotente (get-or-create; Pitfall 10).
2. **Mount → router:** eliminar `app.mount("/media", StaticFiles(...))` (líneas 118-123) e incluir `media.router` — el contrato de URL `/media/...` NO cambia (patrón G-01-13 citado en los comentarios).
3. **Include routers nuevos** con `prefix="/api"` (líneas 65-75) y `Settings` con `admin_contrasena_inicial` en `backend/app/config.py` (patrón de `evidencias_dir`, líneas 44-49: campo pydantic-settings + comentario de decisión).

### Routers existentes ×10 (mod — decisiones, ejecucion, eventos, prioridades, seguimiento, comparativos, catalogos, detalle_evento, parametros, admin_ingesta)

**Patrón a aplicar (declaración de dependencia por endpoint o por router):** según la matriz D-01..D-04/D-02 de RESEARCH — `dependencies=[Depends(require_rol("administracion"))]` en `admin_ingesta.py` (ya tiene `router = APIRouter(prefix="/admin/ingesta", ...)`; se agrega el argumento `dependencies=`), y `Depends(require_rol(...))` por endpoint en los de flujo (decidir: decision+administracion; ejecutar: operacion-propio/decision/administracion; cerrar: decision+administracion; ver: todos los roles). El backend es quien hace cumplir (Responsibility Map); el front solo oculta.

### `backend/app/services/ejecucion.py` (mod — guard de propiedad D-01)

**Análogo: sí mismo** — el guard "no juez y parte" de D-06 ya valida identidad server-side en el cierre; la propiedad de "Mis casos" replica la forma: excepción de dominio propia (`CasoNoPropio`), levantada en el servicio cuando `Ejecucion.responsable_id != usuario.persona_id`, traducida a 403 en el router (patrón del bloque try/except de `routers/ejecucion.py` líneas 96-105).

### Tests backend ×4 (test, request-response/file-I/O/transform) — NUEVOS

**Análogo exacto:** `backend/tests/test_decisiones.py` — fixtures artesanales get-or-create sobre `sesion_prueba` (líneas 25-63):
```python
@pytest.fixture
def catalogo(sesion_prueba: Session) -> dict:
    """Causa + recomendación + personas (decision/ejecucion) artesanales.

    Get-or-create: con el seed activo (lifespan, Task 3) la causa "Semáforo"
    puede existir ya — las pruebas filtran por las filas que crean, no por
    conteos globales.
    """
    causa = (
        sesion_prueba.query(CausaProbable).filter(CausaProbable.nombre == "Semáforo").first()
    )
    if causa is None:
        causa = CausaProbable(nombre="Semáforo")
        sesion_prueba.add(causa)
        sesion_prueba.flush()
```
**Infraestructura reutilizada tal cual:** `backend/tests/conftest.py` — fixture `cliente` (TestClient con engine de prueba reemplazando `db_module.engine`/`SessionLocal`, líneas 57-83) y fixture `evidencias_tmp` (líneas 25-45: monkeypatch de env var + `get_settings.cache_clear()` antes y después — imprescindible si los tests de exportación/bitácora tocan archivos).
**Cómo copiarlo:** fixture propia `usuario_rol` parametrizada que crea `Persona` + `Usuario` con hash real de pwdlib y hace login real por `cliente.post("/api/auth/login", ...)` — el TestClient conserva cookies entre requests (A5), así que cada test encadena login → petición. Matriz parametrizada `@pytest.mark.parametrize` (rol × familia de endpoint) afirmando 401/403/200 (Pitfall 9). Exportación: afirmar `%PDF` inicial y releer xlsx con openpyxl.

### `frontend/src/api/cliente.ts` (mod) + manejo centralizado de 401

**Análogo: sí mismo.** El bloque a extender ya existe — `procesar` con extracción de `detail` (líneas 104-142):
```typescript
async function procesar<T>(respuesta: Response): Promise<T> {
  if (!respuesta.ok) {
    let detalle = `Error ${respuesta.status}`;
    try {
      // G-04-2: la validación de FastAPI (422) devuelve `detail` como ARRAY
      // de objetos de validación — se unen los .msg legibles (T-04-13: el
      // objeto crudo nunca llega a la UI). Un detail string (409/404/500)
      // se muestra tal cual; sin detail utilizable rige el fallback.
      const cuerpo = (await respuesta.json()) as {
        detail?: string | Array<{ msg?: string }>;
      };
      ...
    throw new ErrorApi(detalle, respuesta.status);
  }
  return (await respuesta.json()) as T;
}
```
**Cómo copiarlo:** (1) función `descargarDocumento(url, nombre)` nueva junto a `pedir`/`procesar` — fetch + `blob` + `<a download>` (RESEARCH Pattern 4; NUNCA `window.open`); (2) en `procesar`, si `estado === 401` notificar al `SesionContexto` (callback registrable o evento `window`) para redirigir a `/login` — 401 redirige, 403 NO (Pitfall 2); (3) funciones auth tipadas (`iniciarSesion`, `cerrarSesion`, `obtenerUsuarioActual`) con el mismo formato JSDoc `/** GET /api/... */` de las existentes; (4) interfaces espejo de los DTOs del backend con comentario de contrato.

### `frontend/src/pages/Login.tsx` (page, request-response) — NUEVO

**Análogo:** `frontend/src/pages/Admin.tsx` — estados de carga/éxito/error + Alert accesible + `data-testid` + deshabilitar botón mientras carga (líneas 39-56 y 137-155):
```typescript
const [mensajeExito, setMensajeExito] = useState<string | null>(null);
const [mensajeError, setMensajeError] = useState<string | null>(null);

async function ejecutar(accion: () => Promise<EstadoIngesta>, exito: string): Promise<void> {
    setCarga("cargando");
    setMensajeError(null);
    setMensajeExito(null);
    try {
      setEstado(await accion());
      ...
    } catch (error) {
      setMensajeError((error as Error).message);
      setCarga("error");
```
```tsx
{mensajeError && (
  <Alert variant="danger" role="alert" data-testid="mensaje-error">
    {mensajeError}
  </Alert>
)}
```
**Cómo copiarlo:** formulario controlado con `Form.Control` + `Form.Label` con `htmlFor` (Admin líneas 246-260), botón con `Spinner` inline mientras `cargando` (Admin líneas 160-172), mensajes genéricos ("Usuario o contraseña incorrectos" — Pitfall 4), aviso Ley 1581 como pie (D-11), y el design system de `sketch-findings-movial` (sketch 010: tarjeta centrada) — OBLIGATORIO según CONTEXT.

### `frontend/src/pages/MisCasos.tsx` (page, CRUD) — NUEVO

**Análogo exacto:** `frontend/src/pages/Decisiones.tsx` — tabla con datos RESUELTOS por el backend, filtros simples, paginación, guard de carreras con `solicitudVigente` (líneas 70-120):
```typescript
const solicitudVigente = useRef(0);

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
**Cómo copiarlo:** "Mis casos" es la misma tabla filtrada server-side (`Ejecucion.responsable_id == usuario.persona_id` — Open Question 4); el filtro NO se elige en pantalla (lo impone el rol). Copiar los estados vacíos/carga/error con copies en español y la tabla desplazable horizontal en móvil (sin tarjetas).

### `frontend/src/pages/Exportar.tsx` (page, file-I/O) — NUEVO

**Análogo:** `frontend/src/pages/Admin.tsx` — tarjetas por sección (`<Card className="shadow-sm mb-3">` con `Card.Title`/`Card.Text`/botones, líneas 133-180) y estados por acción independientes (patrón `carga`/`exitoUmbrales`/`errorUmbrales`: un par de estados por tarjeta, no globales).
**Cómo copiarlo:** una tarjeta por documento (ficha, informe, comparativo, crudo) con formulario de rango `desde`/`hasta` (D-13, campos `Form.Control type="date"`), botón que llama `descargarDocumento(...)` con estado "Generando…" (sketch 013) y visibilidad según rol (D-02). Design system sketch 013 obligatorio.

### `frontend/src/components/Layout.tsx` (mod) + `App.tsx` (mod)

**Análogo: sí mismos.** `Layout.tsx` ya tiene la Nav con `NavLink` y comentarios de decisión por fase (líneas 20-41) — el menú se condiciona con el rol de `SesionContexto` ("lo prohibido ni aparece", sketch 011) + chip de identidad + botón "Cerrar sesión" (D-07). `App.tsx` ya tiene el `<Routes>` plano (líneas 35-46) — envolver rutas con `RutaProtegida` y agregar `/login`, `/mis-casos`, `/exportar`. `NoEncontrado` (líneas 17-31) es el patrón de página de aviso para el 403 ("No tiene permisos…").

### `frontend/src/contexto/SesionContexto.tsx` + `components/RutaProtegida.tsx` — SIN análogo

Primer Context/Provider y primer guard de ruta del proyecto. El planner debe usar los patrones de RESEARCH (Patterns 1 y 4) y la convención de componentes funcionales tipados con `interface XProps` + default export del codebase (`ConfirmacionAccion.tsx` es la referencia de forma de componente).

### `frontend/src/components/ConfirmacionAccion.tsx` — análogo del modal de usuarios (D-05/D-06)

Modal controlado por estado React SIN bundle JS de Bootstrap, foco devuelto al abrir/cerrar (líneas 30-51):
```typescript
const botonQueAbrio = useRef<HTMLElement | null>(null);

useEffect(() => {
    if (!abierto) return;
    botonQueAbrio.current = document.activeElement as HTMLElement;
    return () => {
      // Devolver el foco al botón que abrió el modal, solo al cerrar.
      botonQueAbrio.current?.focus();
    };
}, [abierto]);

return (
    <Modal show={abierto} onHide={enCancelar} centered aria-labelledby="titulo-confirmacion">
```
**Cómo copiarlo:** el modal de crear/editar usuario y el de restablecer contraseña (D-06) reutilizan este patrón — el modal acepta `children` para campos de formulario (ya soportado, línea 22-23). WCAG: `aria-labelledby`, foco gestionado.

### Tests frontend (test, component)

**Análogo:** `frontend/src/pages/Admin.test.tsx` / `frontend/src/components/Layout.test.tsx` + `frontend/src/test/setup.ts` — Testing Library con `data-testid` para aserciones y mocks de las funciones de `cliente.ts`. Los tests de menú por rol mockean el usuario del contexto; los de login, el flujo con estados de error.

## Patrones compartidos (transversales)

### 1. Router delgado → servicio → excepciones de dominio → HTTPException con detail en español
**Fuente:** `backend/app/routers/admin_ingesta.py` (líneas 20-33) y `backend/app/routers/ejecucion.py` (líneas 96-105).
**Aplicar a:** TODOS los routers nuevos (auth, admin_usuarios, admin_bitacora, exportaciones, media).
```python
    try:
        servicio.cargar()
    except FuenteYaCargada as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
```
Convención de códigos: 401 sin sesión · 403 rol/propiedad · 404 no existe · 409 estado · 422 dato inválido · 503 fuente caída.

### 2. Dependencia FastAPI como mecanismo de corte transversal
**Fuente:** `backend/app/db.py` (líneas 43-46, `get_session`).
**Aplicar a:** `usuario_actual` y `require_rol(*roles)` en `backend/app/auth.py`; cada endpoint protegido declara `Depends(require_rol(...))`. La autorización vive SIEMPRE server-side; ocultar botones en React es cosmética (D-01..D-04).

### 3. Modelos SQLAlchemy 2.0 tipados con decisión citada
**Fuente:** `backend/app/models/persona.py` + `backend/app/models/ejecucion.py`.
**Aplicar a:** `models/usuario.py` (Usuario, Sesion, BitacoraDescarga) y su export en `models/__init__.py`. Validación de valores acotados (rol) en el schema con `Literal`, nunca en la BD (patrón D-08).

### 4. Seed idempotente en `lifespan`
**Fuente:** `backend/app/main.py` (líneas 28-37) + `backend/app/services/seed_catalogos.py` (get-or-create por nombre).
**Aplicar a:** `sembrar_admin_inicial` — si la tabla `usuario` está vacía, crear el admin con `Settings.admin_contrasena_inicial` (Pitfall 10); documentarla en `docs/manuales/administracion.md`.

### 5. Guard anti path-traversal al servir archivos
**Fuente:** `backend/app/main.py` (líneas 127-139, guard CR-01 `is_relative_to`).
**Aplicar a:** `routers/media.py` — mismo guard contra `raiz_static`; sin sesión → 401 ANTES de resolver la ruta.

### 6. Cliente fetch tipado con errores en español
**Fuente:** `frontend/src/api/cliente.ts` (líneas 104-160: `ErrorApi`, `procesar`, `pedir`).
**Aplicar a:** funciones auth/exportación nuevas + manejo centralizado de 401 (redirigir a `/login`); los literales SIEMPRE en español (IN-09).

### 7. Páginas React: estados carga/éxito/error + accesibilidad + data-testid
**Fuente:** `frontend/src/pages/Admin.tsx` (Alert `role="alert"`/`role="status"` con `data-testid`, Spinner en botones) y `frontend/src/pages/Decisiones.tsx` (guard de carrera `solicitudVigente`, datos resueltos server-side).
**Aplicar a:** Login, MisCasos, Exportar, sección Usuarios de Admin.

### 8. Modales controlados por React con foco gestionado
**Fuente:** `frontend/src/components/ConfirmacionAccion.tsx` (líneas 30-51).
**Aplicar a:** modal de crear/editar usuario y restablecer contraseña (D-05/D-06).

### 9. Design system validado (sketch-findings-movial)
**Fuente:** `.github/skills/sketch-findings-movial/SKILL.md` — sketches 010 (login), 011 (vistas por rol), 012 (admin usuarios), 013 (exportación).
**Aplicar a:** toda la UI nueva de esta fase — OBLIGATORIO según `05-CONTEXT.md` (Canonical References).

## Sin análogo encontrado

| Archivo | Rol | Flujo de datos | Razón |
|---------|-----|----------------|-------|
| `frontend/src/contexto/SesionContexto.tsx` | store/provider | event-driven | No existe ningún Context/Provider React en el codebase (la app es plana: páginas + cliente fetch). Usar RESEARCH Patterns 1/4 y la forma de componente de `ConfirmacionAccion.tsx`. |
| `frontend/src/components/RutaProtegida.tsx` | component (guard) | request-response | No hay guards de ruta ni uso de `<Navigate>` aún; el wiring de rutas es el `<Routes>` plano de `App.tsx`. |
| `backend/app/auth.py` | utility (dependencias de seguridad) | request-response | Primer módulo de autenticación del proyecto (ADR-0002 lo dejaba fuera a propósito). RESEARCH Patterns 1-3 son la especificación. |
| `backend/app/services/exportacion_pdf.py` / `exportacion_xlsx.py` | service | transform | No hay ningún generador de documentos; el patrón de servicio (`ServicioComparativos`) cubre la forma, las plantillas platypus/openpyxl vienen de RESEARCH Pattern 5. |

## Metadata

**Ámbito de búsqueda de análogos:** `backend/app/{routers,services,models,schemas}`, `backend/app/{main,db,config}.py`, `backend/tests/`, `frontend/src/{api,components,pages}`.
**Archivos escaneados:** 17 fuentes + pyproject.toml.
**Verificación tracked-source:** `git ls-files` sobre las 15 rutas nombradas — todas trackeadas (gate #3645 ✓).
**Fecha de extracción:** 2026-11-25.

