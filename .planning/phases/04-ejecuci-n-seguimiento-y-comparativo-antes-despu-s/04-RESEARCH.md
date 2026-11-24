# Phase 4: Ejecución, seguimiento y comparativo antes/después - Research

**Researched:** 2026-11-23
**Domain:** Flujo de ejecución con evidencia (multipart upload), máquina de estados de decisión, comparativo temporal antes/después con bandas recalculadas y parámetros configurables en BD
**Confidence:** HIGH (investigación anclada al código real de Fases 1–3, leído esta sesión; UI-SPEC y CONTEXT verificados contra el repo)

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

**Registro de ejecución y evidencia (EXEC-01)**
- **D-01:** La evidencia es **una o varias fotografías que muestren el cambio de la situación puntual + un texto obligatorio de quien ejecutó explicando qué se hizo**. No se exige documento PDF.
- **D-02:** **Cantidad de fotos: las que el ejecutor estime convenientes, mínimo una obligatoria**; la nota de texto también es obligatoria. — *Reversibility: costly.*
- **D-03:** Las fotos se guardan **como archivos en el backend (carpeta de estáticos, ej. `static/evidencias/`) y la BD guarda la ruta** — mismo patrón que `video_url` de los clips (D-23 de Fase 1).
- **D-04:** Sin login (ADR-0002): el formulario de ejecución **sugiere el responsable de ejecución ya registrado en la decisión** y **permite cambiarlo**.

**Máquina de estados y cierre del caso (EXEC-02, EXEC-03)**
- **D-05:** **Transición automática de estados:** Decidida → **En curso** apenas queda registrada la decisión → **Seguimiento** cuando el ejecutor sube foto + texto → **Cerrado** solo por el decisor.
- **D-06:** **Separación de funciones — "no juez y parte":** quien ejecuta registra la evidencia; **solo una persona con otro rol (el decisor) cierra el caso**.
- **D-07:** Al cerrar, el decisor tiene **dos opciones: "Cerrar caso" o "Requiere nueva intervención"** — en el segundo caso el sistema guía el registro de una nueva decisión (v{n+1}) y el caso vuelve a **En curso** con nuevo responsable y fecha objetivo.
- **D-08:** **Nota al cerrar: opcional** (campo de observaciones).
- **D-09:** **"Vencido" es una vista computada, no un estado en BD:** fecha objetivo pasada y el caso sin ejecución registrada.
- **D-10:** Los vencidos se destacan con **contador + filtro rápido "solo vencidos"** — mismo patrón que "solo sin decisión" (D-17 de Fase 3).
- **D-11:** La **"próxima revisión" (EXEC-03) se pide al registrar la ejecución**, **sugerida a +4 semanas** de la ejecución y **editable**.

**Comparativo antes/después (COMP-01, COMP-02)**
- **D-12:** **Ventanas fijas de 4 semanas**: Antes = 4 semanas previas a la fecha real de ejecución; Después = 4 semanas posteriores.
- **D-13:** Si la ventana "después" aún no cumple las 4 semanas, el comparativo **muestra el dato parcial con un aviso** de que aún no se cumple el tiempo estimado de comparación.
- **D-14:** El comparativo muestra: **conteo de eventos por banda de severidad (crítico/alto/moderado) antes vs. después + PET mínimo como cifra titular**. No se pide desglose por actor en esta fase.
- **D-15:** **Ubicación del comparativo (S-09) → SE DECIDE CON SKETCH/CONFIRMACIÓN** — el modelo de datos y la API no dependen de esto. (El 04-UI-SPEC recomienda vista aparte "Comparativos" + entrada contextual; el planner DEBE confirmar con la usuaria antes de cerrar el plan de front.)

**Umbrales de bandas configurables (COMP-03)**
- **D-16:** Los umbrales viven en una **tabla de parámetros de la BD y se editan desde la pantalla `/admin`**.
- **D-17:** Alcance **global**: un solo set de umbrales para toda la aplicación (tablero, tarjeta, comparativo).
- **D-18:** **Congelación con recalculo del comparativo:** cada evento **guarda la banda con que fue clasificado** (trazabilidad); los umbrales nuevos solo aplican a eventos que lleguen después. **PERO el comparativo recalcula ambas ventanas con los umbrales vigentes.** El PET guardado nunca cambia. — *Reversibility: costly.*

**Datos simulados para la demo**
- **D-19:** Escenario demo sembrado: **1–2 intervenciones ya ejecutadas en fechas pasadas, con mejora visible en la ventana después**, todo marcado "Datos simulados".
- **D-20:** La ejecución demo lleva **fecha pasada**, dejando ambas ventanas (4+4 semanas) **dentro del rango de datos cargado (feb–oct 2026)**.

### the agent's Discretion
- Mecánica de archivos: nombres de archivo, validación de tipos/tamaño, manejo de errores de subida, limpieza de huérfanos.
- Modelo de datos exacto (tabla de ejecución/evidencias, tabla de parámetros), endpoints y DTOs — patrones de Fase 1–3.
- Cálculo SQL/ORM de las ventanas y del recálculo de bandas del comparativo con umbrales vigentes.
- Valor y mecánica de la sugerencia de próxima revisión (+4 semanas) y su edición.
- Estructura de la lista de seguimiento (columnas, orden, paginación) siguiendo los patrones de las tablas existentes.
- Cómo el caso demo sembrado aparece en Decisiones y Seguimiento sin romper la ingesta normal.

### Deferred Ideas (OUT OF SCOPE)
- **Email en el catálogo de ejecutores + alerta de vencimiento:** V2 completa (email + envío juntos, V2-03). No se agrega el campo email en esta fase.
- **S-09 — ubicación del comparativo y detalle visual de la pantalla 6:** el 04-UI-SPEC ya resuelve la forma (sketches 007/008/009 bloqueados); SOLO falta confirmar la ubicación con la usuaria.
- **Cuentas y roles reales:** Fase 5 (ROLE-01..03).
- **Exportación del comparativo a PDF/Excel:** Fase 5 (EXPORT-03/04).
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| EXEC-01 | El ejecutor marca la decisión como "ejecutada" adjuntando fotos, documento oficial y/o nota con la fecha real | Upload multipart con `UploadFile` de FastAPI (requiere `python-multipart`, [CITED: fastapi.tiangolo.com/tutorial/request-files/]); archivos en `static/evidencias/` servidos por el mount `/media` existente; BD guarda la ruta (patrón D-23) |
| EXEC-02 | Al registrarse la ejecución el caso pasa a seguimiento y arranca la ventana "después"; el decididor cierra el caso | Transiciones de estado D-05 sobre `Decision.estado`; el enum completo ya existe (`ESTADOS_DECISION`, verificado); cierre con dos opciones (D-07) en la pantalla del evento |
| EXEC-03 | El seguimiento muestra estado y próxima revisión por caso | Endpoint `GET /api/seguimiento` con `es_vencida`/`dias_vencido` computados en el servidor (D-09); patrón C-2 de nombres resueltos de `listar_decisiones` |
| COMP-01 | Comparativo por intersección con bandas de severidad en ventanas 4 semanas antes/después | Query ORM por `fecha_hora` en ventanas semiabiertas; conteos por banda recalculados con umbrales vigentes (D-18) vía `banda_de` parametrizada |
| COMP-02 | PET mínimo como cifra titular | `func.min(EventoNearness.pet_segundos)` por ventana; formato con coma decimal ya existe (`formatoPet`) |
| COMP-03 | Umbrales de bandas configurables | Tabla de parámetros en BD + `GET/PUT /api/parametros/bandas`; sección nueva en `Admin.tsx`; refactor de `banda_de` (hoy con constantes 1.0/3.0 hardcodeadas, verificado en `priorizacion.py:69-77`) |
</phase_requirements>

## Summary

La Fase 4 cierra el ciclo del producto: la decisión registrada en Fase 3 se convierte en un **caso de trabajo** que avanza por una máquina de estados (En curso → Seguimiento → Cerrada, con re-intervención D-07), el ejecutor registra evidencia fotográfica con nota y fecha real (upload multipart), y un comparativo por intersección demuestra el impacto con el PET mínimo y conteos por banda en ventanas fijas de 4+4 semanas alrededor de la fecha real de ejecución. Los umbrales de las bandas pasan de constantes hardcodeadas a una **tabla de parámetros en BD** editable desde `/admin` (D-16/D-17), con **congelación** de la banda por evento (trazabilidad, D-18) y **recálculo** de ambas ventanas del comparativo con la vara vigente.

El código de Fase 3 (ya completo según STATE.md) deja la base lista y verificada esta sesión: el enum completo de estados **ya existe** en `backend/app/models/decision.py` (solo se creaban filas `decidida`/`anulada` — mover `en_curso`/`seguimiento`/`cerrada` era trabajo explícitamente reservado a esta fase), el patrón de archivos servidos como estáticos (`/media` → `backend/static/`) está montado en `main.py`, el patrón C-2 de DTOs con nombres resueltos por JOIN está establecido en `listar_decisiones`, y la cerradura de proceso compartida (`cerradura_ingesta`) es el punto de serialización que los nuevos servicios de ejecución/cierre deben reutilizar. La única dependencia nueva del backend es **`python-multipart`**, exigida por FastAPI para cualquier `UploadFile`/`Form` ([CITED: fastapi.tiangolo.com/tutorial/request-files/] — "To receive uploaded files, first install python-multipart"); no se requiere ninguna librería nueva en el front (FormData nativo + eventos drag&drop HTML5 + react-bootstrap existente).

Los tres riesgos mayores identificados: (1) **migración de esquema** — `Base.metadata.create_all` crea tablas nuevas pero **no añade columnas a tablas existentes**, y D-18 exige una columna `banda` congelada en `evento_nearness` (y las tablas nuevas de ejecución/evidencias sí las crea create_all sin problema); para el piloto la ruta pragmática es borrar el SQLite de demo y re-ingestar, documentada como paso de operación. (2) **`banda_de` con umbrales configurables** — hoy la función usa constantes fijas y la recurrencia del tablero usa `PET_CRITICO_SEGUNDOS = 1.0`; D-17 (alcance global) obliga a que ambos lean de la tabla de parámetros sin romper los tests existentes (mantener defaults compatibles). (3) **Interacción del escenario demo (D-19) con la purga** — sembrar decisiones+ejecuciones sobre eventos simulados activa la guardia `_guardar_decisiones` y bloquea la purga con 409, comportamiento ya existente y coherente, pero que debe quedar documentado en el manual de administración.

**Primary recommendation:** Construir sobre los patrones existentes — servicio `ServicioEjecucion` bajo `cerradura_ingesta` con tablas nuevas `ejecucion` + `evidencia` (rutas relativas a `static/evidencias/`, nombres de archivo generados server-side con UUID), endpoint multipart `POST /api/decisiones/{id}/ejecucion`, endpoints de seguimiento/cierre/comparativo con el patrón C-2, tabla `parametros_bandas` sembrada en el lifespan, y refactor mínimo de `banda_de` a umbrales inyectables. Añadir `python-multipart` como única dependencia nueva. Nada de gráficos en el front: el comparativo es el duelo de cifras del sketch 009.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Transiciones de estado del caso (D-05/D-07) | API / Backend | — | Regla de negocio auditable; el cliente NUNCA deriva estados ni etiquetas (UI-SPEC: `ETIQUETAS_ESTADO` las sirve el backend) |
| Validación y almacenamiento de evidencia (D-01..D-03) | API / Backend | Database / Storage (rutas) | Tipos/tamaño/tamaño y nombres de archivo se validan server-side; el disco guarda el binario, la BD la ruta relativa |
| Cálculo de "vencida" (D-09) | API / Backend | — | `es_vencida`/`dias_vencido` llegan computados; el cliente nunca deriva (D-09 + UI-SPEC) |
| Ventanas 4+4 y conteos por banda (D-12/D-14) | API / Backend | — | Decisión de stack fijada: cálculo de severidad NUNCA en el navegador; el cliente solo mapea banda→clase CSS (`claseBanda`) |
| Recálculo de bandas con umbrales vigentes (D-18) | API / Backend | Database (parámetros) | La tabla de parámetros vive en BD; `banda_de` es la fuente única server-side |
| Edición de umbrales (D-16) | API / Backend | Frontend (`/admin`) | Formulario en la pantalla admin existente; validación 0 < X < Y en el backend (Pydantic) |
| Banda congelada por evento (D-18) | Database (columna) | API (escritura en ingesta) | La banda se persiste al ingestar; lectura directa en DTOs del tablero/detalle |
| Subida de fotos desde el navegador | Browser / Client | API (recepción) | Dropzone propia con FormData nativo; sin librerías de upload |
| Sugerencia de próxima revisión +4 semanas (D-11) | API / Backend | Frontend (editable) | El backend sugiere el valor por defecto; el formulario permite editarlo |
| Escenario demo con ejecuciones pasadas (D-19/D-20) | API / Backend (generador) | — | Sembrado post-ingesta en el servicio de ingesta/generador, sin alterar la carga normal |
| Filtro rápido "Solo vencidos" (D-10) | Browser / Client (persistencia) | API (aplicación del filtro) | Preferencia en localStorage (patrón `preferencias.ts`); el filtro se aplica en el backend como `solo_sin_decision` |

## Standard Stack

### Core (ya presente — sin dependencias nuevas de frontend)

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| FastAPI | 0.163.2 (instalada, verificada) | `UploadFile`/`File`/`Form` para el multipart de evidencia; routers nuevos | [VERIFIED: `uv run python -c "import fastapi"` → 0.163.2] Motor ya elegido (ADR-0001) |
| python-multipart | a añadir | **OBLIGATORIO** para `UploadFile`/`Form` en FastAPI | [CITED: fastapi.tiangolo.com/tutorial/request-files/ y /request-forms/ — "To receive uploaded files, first install python-multipart. Add it to your project: `uv add python-multipart`"] Sin él, el endpoint multipart falla al validar la request |
| SQLAlchemy | 2.1.9 (instalada, verificada) | Tablas `ejecucion`/`evidencia`/`parametros_bandas`, queries de ventanas con `func.min`/`func.count` | [VERIFIED: import directo] Patrón 2.0 tipado ya establecido |
| Pydantic v2 | >=2.14.3 | DTOs de ejecución/seguimiento/comparativo/parámetros | Patrón de `schemas/api.py` y `schemas/decisiones.py` |
| React 19 + react-bootstrap 2.10.10 + react-router-dom 7.18.5 | fijadas en `frontend/package.json` | Páginas `Seguimiento`/`RegistroEjecucion`/comparativo, Form.Control, Table, Pagination, Modal, Tooltip | [VERIFIED: frontend/package.json leído] Sin paquetes nuevos: FormData nativo, drag&drop nativo |

### Supporting

| Library | Purpose | When to Use |
|---------|---------|-------------|
| (ninguna) — validación de imágenes por magic bytes, sin Pillow | Verificar que el binario es JPEG/PNG/WebP/PDF leyendo los primeros bytes | Siempre: basta para el piloto; Pillow NO se añade (no está instalada, verificado; re-codificar imágenes es out of scope) |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Dropzone propia (botón + drag&drop nativo) | `react-dropzone` | El 04-UI-SPEC bloquea la dropzone propia del sketch 008; añadir una librería para un `<button>` con `onDragOver/onDrop` es peso muerto y contradice "sin librería de iconos/componentes nueva" |
| Validación con Pillow | Whitelist de content-type + extensión + magic bytes propios | Pillow no está en el venv (verificado); para el piloto basta la triple validación ligera. Re-codificación/exif se difiere |
| Columna `banda` en `evento_nearness` | Recalcular banda en cada lectura | D-18 exige trazabilidad del porqué ("cada evento guarda la banda con que fue clasificado") — la lectura con umbrales actuales destruiría la congelación |
| Tabla `parametros_bandas` de una fila | Tabla clave/valor genérica | La tabla de una fila con dos columnas tipadas (`critico_max`, `alto_max`) permite validación estructural 0 < X < Y en Pydantic/ORM y seed explícito; el KV genérico difiere la validación a strings |
| Estado del caso actualizado in-place en `Decision.estado` | Tabla aparte de transiciones de estado | El estado es flujo de trabajo, no contenido versionado; D-07 reserva el versionado (v1, v2…) para cambios de contenido de la decisión. La tabla `ejecucion` ya deja auditoría de la transición clave (quién, cuándo, evidencia). El cierre añade columnas de auditoría a la decisión vigente (ver Pitfall 2) |

**Installation:**
```bash
uv add --project backend python-multipart
```
*(comando equivalente al documentado por FastAPI: `uv add python-multipart` ejecutado desde `backend/`)*

**Version verification:** ejecutada esta sesión — `fastapi 0.163.2`, `sqlalchemy 2.1.9` importables en el venv del backend; `python-multipart` NO instalado (`ModuleNotFoundError: No module named 'multipart'`, verificado); `pillow` NO instalado (verificado).

## Package Legitimacy Audit

> Ejecutado con el gate de legitimidad (`package-legitimacy check --ecosystem pypi`) + verificación directa en el venv.

| Package | Registry | Age | Downloads | Source Repo | Verdict | Disposition |
|---------|----------|-----|-----------|-------------|---------|-------------|
| python-multipart | PyPI | madura (mantenida por Kludex, core de FastAPI; release reciente detectado por el seam) | no disponibles para el seam | github.com/Kludex/python-multipart | [SUS] | **Aprobada con warning** — es el paquete que la documentación oficial de FastAPI exige para file uploads; el veredicto SUS proviene de stats de descarga no disponibles y de un release muy reciente, no de señales reales de riesgo. El planner debe insertar `checkpoint:human-verify` antes de instalarla |
| pillow | PyPI | madura | no disponibles | github.com/python-pillow/Pillow | [SUS] (mismo ruido de stats) | **RECHAZADA por decisión de diseño** — no se instala: la validación ligera (content-type + extensión + magic bytes) basta para el piloto; menos superficie de dependencias |

**Packages removed due to [SLOP] verdict:** ninguno.
**Packages flagged as suspicious [SUS]:** `python-multipart` — warning documentado arriba; el planner inserta checkpoint:human-verify antes de su instalación. `pillow` queda fuera de la lista de instalación (no se usa).

*Ningún paquete nuevo de npm: el front usa FormData nativo, eventos drag&drop HTML5 y react-bootstrap ya instalado.*

## Architecture Patterns

### System Architecture Diagram

```mermaid
flowchart TD
    subgraph Frontend["Frontend (React + Bootstrap)"]
        TAB["Tablero / Decisiones<br/>(chip de estado ampliado)"] -->|Registrar ejecución| SEGU["/seguimiento<br/>pestañas + KPIs + tabla densa"]
        SEGU -->|/ejecucion/:decisionId| EJEC["/ejecucion/:decisionId<br/>tarjeta enfocada + dropzone"]
        SEGU -->|fila → /evento/:id| EV["/evento/:id<br/>bloque de evidencia + cierre"]
        EJEC -->|FormData: fotos + nota + fechas| API1
        EV -->|Cerrar caso / Nueva intervención| API2
        EV -->|Ver comparativo| COMP["Comparativo<br/>duelo PET + tabla de conteos"]
        ADM["/admin<br/>sección Bandas de severidad"] -->|GET/PUT| API3
        COMP -->|GET| API4
        SEGU -->|GET| API5
    end

    subgraph Backend["Backend (FastAPI)"]
        API1["POST /api/decisiones/{id}/ejecucion<br/>(multipart)"] --> SVC["ServicioEjecucion<br/>bajo cerradura_ingesta"]
        API2["POST cierre / nueva intervención"] --> SVC
        SVC -->|guarda binarios| DISK["backend/static/evidencias/"]
        SVC -->|rutas + nota + fechas| DB[("SQLite<br/>ejecucion · evidencia ·<br/>parametros_bandas · evento.banda")]
        API3["GET/PUT /api/parametros/bandas"] --> DB
        API4["GET /api/comparativos"] -->|ventanas 4+4 +<br/>banda_de(umbrales vigentes)| DB
        API5["GET /api/seguimiento<br/>es_vencida computado"] --> DB
        MEDIA["mount /media<br/>(StaticFiles)"] --> DISK
        GEN["Generador/ingesta<br/>(D-19: siembra demo)"] --> DB
        GEN --> DISK
    end

    DISK -->|fotos servidas por URL| Frontend
```

### Recommended Project Structure

```
backend/app/
├── models/
│   ├── ejecucion.py          # NUEVO: Ejecucion + Evidencia (D-01..D-03)
│   └── parametros.py         # NUEVO: ParametrosBandas (D-16/D-17)
├── routers/
│   ├── ejecucion.py          # NUEVO: POST ejecución (multipart), cierre, nueva intervención
│   ├── seguimiento.py        # NUEVO: GET /api/seguimiento (filas C-2 + es_vencida)
│   ├── comparativos.py       # NUEVO: GET /api/comparativos
│   └── parametros.py         # NUEVO: GET/PUT /api/parametros/bandas
├── schemas/
│   ├── ejecucion.py          # NUEVO DTOs ejecución/seguimiento/comparativo
│   └── parametros.py         # NUEVO DTOs umbrales
└── services/
    ├── ejecucion.py          # NUEVO: ServicioEjecucion (cerradura, validación archivos, transiciones)
    ├── comparativos.py       # NUEVO: ventanas 4+4, recálculo de bandas, PET mínimo
    └── parametros.py         # NUEVO: lectura/escritura de umbrales con seed
frontend/src/
├── pages/
│   ├── Seguimiento.tsx       # NUEVO: /seguimiento (sketch 007)
│   ├── RegistroEjecucion.tsx # NUEVO: /ejecucion/:decisionId (sketch 008)
│   └── Comparativos.tsx      # NUEVO: ubicación según S-09 (sketch 009)
├── components/
│   ├── DropzoneEvidencia.tsx # NUEVO: dropzone accesible + chips de archivos
│   └── Comparativo.tsx       # NUEVO: bloque autocontenido del duelo (reutilizable)
└── api/cliente.ts            # ampliar: multipart, seguimiento, comparativos, parámetros
```

### Pattern 1: Máquina de estados sobre la decisión vigente (D-05)

**What:** El caso es la decisión vigente (mayor versión, `ServicioDecisiones.decision_vigente`). El estado se mueve por transiciones definidas, no por escritura libre del cliente.

**When to use:** Todo cambio de estado pasa por el servicio, que valida la transición y la identidad de quien la ejecuta.

**Ejemplo de tabla de transiciones (contrato del servicio):**

| Desde | Acción | Hacia | Quién | Validaciones |
|-------|--------|-------|-------|--------------|
| decidida | registrar decisión (Fase 3) → enmienda D-05 | en_curso | sistema (automática) | — las decisiones NUEVAS nacen en_curso (UI-SPEC: "● En curso al registrar"); `decidida` queda para filas históricas |
| decidida / en_curso | registrar ejecución con evidencia | seguimiento | ejecutor (catálogo `ejecucion`) | nota + ≥1 foto + fecha real obligatorias (D-01/D-02); responsable editable (D-04) |
| seguimiento | "Cerrar caso" | cerrada | decisor (catálogo `decision`) | observaciones opcionales (D-08); quien cierra ≠ quien ejecutó en la interfaz (D-06) |
| seguimiento | "Requiere nueva intervención" | en_curso (versión nueva v{n+1}) | decisor | guía el registro de nueva decisión (D-07); nuevo responsable y fecha objetivo |
| decidida / en_curso | (vista computada) | — | — | `es_vencida = fecha_objetivo < hoy` — NUNCA se almacena (D-09) |

**Regla de identidad sin login (ADR-0002):** quien ejecuta y quien cierra llegan como `persona_id` de los catálogos (autodeclarado). La separación de funciones es de FLUJO (la UI pide identidades distintas), no de seguridad — Fase 5 trae el control real.

### Pattern 2: Upload multipart con almacenamiento por referencia (D-03)

**What:** Un solo endpoint multipart recibe fotos (lista, ≥1), documento oficial (opcional), nota, fecha real, próxima revisión y responsable. Los binarios van a `backend/static/evidencias/` con **nombre generado server-side**; la BD guarda la ruta relativa (patrón `video_url`).

**When to use:** EXEC-01. La URL servida es `/media/evidencias/{archivo}` — el mount `/media` de `main.py` ya sirve todo el árbol `backend/static/` [VERIFIED: backend/app/main.py:76-81].

**Example:**
```python
# Source: fastapi.tiangolo.com/tutorial/request-files/ (patrón oficial UploadFile)
import uuid
from fastapi import File, Form, UploadFile

EVIDENCIAS_DIR = BACKEND_ROOT / "static" / "evidencias"   # mismo patrón que clips_dir
EXTENSIONES_PERMITIDAS = {".jpg": "image/jpeg", ".jpeg": "image/jpeg",
                          ".png": "image/png", ".webp": "image/webp",
                          ".pdf": "application/pdf"}
MAGIC_BYTES = (  # prefijos de archivo: JPEG FF D8 FF · PNG 89 50 4E 47 · WebP RIFF…WEBP · PDF %PDF
    (b"\xff\xd8\xff", ".jpg"), (b"\x89PNG", ".png"),
    (b"RIFF", ".webp"), (b"%PDF", ".pdf"),
)
TAMANO_MAXIMO = 10 * 1024 * 1024  # 10 MB por archivo

def guardar_evidencia(archivo: UploadFile) -> str:
    """Valida tipo/tamaño y guarda con nombre UUID. Devuelve la ruta relativa."""
    contenido = archivo.file.read(TAMANO_MAXIMO + 1)
    if len(contenido) > TAMANO_MAXIMO:
        raise EvidenciaInvalida("El archivo supera el tamaño máximo.")
    if not any(contenido.startswith(prefijo) for prefijo, _ in MAGIC_BYTES):
        raise EvidenciaInvalida("Ese archivo no es una foto válida (JPG, PNG o WebP) o supera el tamaño máximo.")
    extension = EXTENSIONES_PERMITIDAS.get((archivo.filename or "").lower().split(".")[-1] if "." in (archivo.filename or "") else "", ".jpg")
    # NUNCA usar archivo.filename como ruta (path traversal) — nombre generado:
    destino = EVIDENCIAS_DIR / f"{uuid.uuid4().hex}{extension}"
    destino.write_bytes(contenido)
    return f"evidencias/{destino.name}"   # la BD guarda la ruta relativa bajo /media/
```

**Frontend — FormData sin header Content-Type:**
```typescript
// Source: MDN Fetch API — el navegador fija el boundary del multipart
export async function registrarEjecucion(decisionId: number, cuerpo: FormData): Promise<Decision> {
  const respuesta = await pedir(`/api/decisiones/${decisionId}/ejecucion`, {
    method: "POST",
    body: cuerpo, // NUNCA fijar Content-Type: el boundary lo pone el navegador
  });
  return procesar<Decision>(respuesta);
}
```

### Pattern 3: Tabla de parámetros con seed idempotente (D-16/D-17)

**What:** Una fila única con los umbrales globales (`critico_max`, `alto_max`), sembrada en el `lifespan` junto a `sembrar_catalogos` (get-or-create). `banda_de` pasa a aceptar umbrales inyectables con defaults compatibles.

**Example:**
```python
# Source: patrón de services/priorizacion.py (banda_de) + lifespan de main.py
def banda_de(pet_segundos: float, critico_max: float = 1.0, alto_max: float = 3.0) -> str:
    """Banda server-side con límite superior ABIERTO (moderado ≥ alto_max)."""
    if pet_segundos < critico_max:
        return "critico"
    if pet_segundos < alto_max:
        return "alto"
    return "moderado"

# Lectura con caché por request: el comparativo y los DTOs del tablero leen
# la MISMA fila (D-17). PUT valida 0 < critico_max < alto_max (Pydantic).
```

**Congelación (D-18):** la ingesta escribe `banda=banda_de(pet)` en cada fila nueva de `evento_nearness` (columna nueva); el tablero y el detalle leen la columna congelada; el comparativo IGNORA la columna y recalcula ambas ventanas con los umbrales vigentes.

### Pattern 4: Comparativo — ventanas semiabiertas + agregación por banda (D-12/D-14/D-18)

**What:** Ancla = última fecha real de ejecución de la intersección (supuesto del UI-SPEC #8, a confirmar en planificación). Ventanas: `[fecha_real − 28 días, fecha_real)` y `[fecha_real, fecha_real + 28 días)` — semiabiertas como el patrón de mes de `priorizacion.py` (`>= inicio, < fin`).

**Example:**
```python
# Source: patrón de filtros de priorizacion.py (inicio/fin semiabiertos)
from datetime import timedelta
from sqlalchemy import func, select

def comparativo(session: Session, interseccion_id: int, ejecucion: "Ejecucion") -> ComparativoDTO:
    cuatro_semanas = timedelta(weeks=4)
    antes_fin = ejecucion.fecha_real
    antes_inicio = antes_fin - cuatro_semanas
    despues_inicio = ejecucion.fecha_real
    despues_fin = despues_inicio + cuatro_semanas

    umbrales = leer_parametros(session)  # (critico_max, alto_max) vigentes
    eventos = session.scalars(
        select(EventoNearness).where(
            EventoNearness.interseccion_id == interseccion_id,
            EventoNearness.fecha_hora >= antes_inicio,
            EventoNearness.fecha_hora < despues_fin,
        )
    ).all()
    # Recálculo con la vara VIGENTE para ambas ventanas (D-18) — el PET
    # guardado nunca cambia; la banda congelada no se usa aquí.
    conteos = {"antes": Counter(), "despues": Counter()}
    pet_min = {"antes": None, "despues": None}
    for e in eventos:
        lado = "antes" if e.fecha_hora < despues_inicio else "despues"
        conteos[lado][banda_de(e.pet_segundos, *umbrales)] += 1
        if pet_min[lado] is None or e.pet_segundos < pet_min[lado]:
            pet_min[lado] = e.pet_segundos
    parcial = despues_fin > date.today()  # D-13: días restantes si aplica
    ...
```

### Pattern 5: Siembra del escenario demo post-ingesta (D-19/D-20)

**What:** Tras `cargar()`/`recargar()`, el servicio de ingesta siembra 1–2 intervenciones ejecutadas con fecha real pasada (p. ej. 2026-08-15 → ventanas jul 18–ago 14 / ago 16–sep 12, dentro de feb–oct 2026 [VERIFIED: `MESES_EXPANSION` en generador.py:63-70]), con evidencia demo (foto marcada) y mejora visible (más moderados, PET mínimo que sube). Debe ser idempotente (no duplicar en recargar) y coherente con `registro_ingesta`.

**Coherencia con la purga:** las decisiones demo activan la guardia `_guardar_decisiones` → purga 409 [VERIFIED: backend/app/services/ingesta.py:213-231]. Comportamiento correcto y ya documentado; el manual de administración debe mencionarlo.

### Anti-Patterns to Avoid

- **Confiar en `UploadFile.filename` para la ruta de disco:** path traversal (el SPA catch-all de `main.py` ya resolvió un caso análogo con `resolve()` + `is_relative_to`). Nombres siempre generados server-side.
- **Derivar bandas o estados en el cliente:** `claseBanda` solo mapea; `ETIQUETAS_ESTADO` solo se muestra. El comparativo jamás calcula en el navegador (regla de stack).
- **Guardar "vencida" como estado:** es computada (D-09). Filtrar con `estado IN ('decidida','en_curso') AND fecha_objetivo < hoy`.
- **Recalcular el comparativo con la banda congelada:** rompería D-18 (misma vara para antes/después). La congelación es para trazabilidad del tablero, no para el comparativo.
- **Ventanas de distinto tamaño o sin fechas declaradas:** bloqueado por el sketch 009 (las fechas de las ventanas SIEMPRE al pie).
- **Añadir Pillow o librerías de upload al front:** dependencias sin necesidad para el piloto (ver Package Legitimacy Audit).

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Recepción multipart | Parser multipart propio | `UploadFile`/`File`/`Form` de FastAPI + `python-multipart` | Edge cases de encoding/boundary ya resueltos; [CITED: fastapi.tiangolo.com/tutorial/request-files/] |
| Drag & drop de archivos | Librería de dropzone | `<button>` + eventos nativos `onDragOver/onDragLeave/onDrop` + input file oculto | El sketch 008 la define así; ~40 líneas, sin dependencia |
| Detección de tipo de archivo | Parser de formatos | Magic bytes (4 prefijos) + whitelist de extensión + content-type | Suficiente para el piloto; Pillow es dependencia pesada sin necesidad |
| Formato de cifras/fechas es-CO | `replace(".", ",")` ad-hoc | `formatoPet`/`formatoFechaHora` de `utils/formato.ts` (Intl) | Pitfall 5 ya documentado en el repo |
| Etiquetas de estado | Diccionario duplicado en el front | `estado_etiqueta` servida por el backend (`ETIQUETAS_ESTADO`) | El cliente NUNCA deriva etiquetas (UI-SPEC) |
| Persistencia de preferencias | localStorage sin guardas | `utils/preferencias.ts` (degradación silenciosa) | Patrón probado con corrupto/denegado/privado |
| Paginación y conteos de lista | Lógica propia por página | Patrón `total/offset/limit` de `listar_decisiones` con `func.count` sobre subquery | Consistencia con las 3 listas existentes |

**Key insight:** todo lo complejo de esta fase (multipart, agregación temporal, validación de formularios) ya está cubierto por el stack existente — la Fase 4 es principalmente *composición de patrones ya validados en el repo*, no construcción de primitivas.

## Common Pitfalls

### Pitfall 1: `create_all` no añade columnas a tablas existentes
**What goes wrong:** D-18 exige una columna `banda` (congelada) en `evento_nearness` y las tablas nuevas de ejecución/evidencias. `Base.metadata.create_all` crea las tablas NUEVAS pero ignora columnas nuevas en tablas existentes — un SQLite viejo queda con el esquema viejo y las queries contra `banda` revientan con `OperationalError: no such column`.
**Why it happens:** create_all es additivo solo a nivel de tabla; no hay migrador en el proyecto (Alembic "llega cuando lleguen datos reales", según `main.py`).
**How to avoid:** para el piloto con datos simulados: borrar `backend/data/cali_previene.db` y volver a ingestar (documentado en el manual de administración); las pruebas ya usan SQLite temporal por test (conftest) y no sufren. Alternativa: `ALTER TABLE evento_nearness ADD COLUMN banda VARCHAR(20)` como paso de arranque idempotente.
**Warning signs:** tests que pasan en CI (BD fresca) y fallan en la BD local del desarrollador.

### Pitfall 2: El append-only de Decision no aplica al estado de flujo
**What goes wrong:** el docstring de `Decision` dice "jamás se actualiza una fila registrada" — pero D-05/D-07 exigen mover `estado` (seguimiento, cerrada) sin crear versión nueva. Un planner literal podría crear v2 para un cierre y duplicar la recomendación en el historial.
**Why it happens:** el versionado (D-07 de Fase 3) protege el CONTENIDO de la decisión (recomendación/texto/responsables); el estado es flujo de trabajo del caso.
**How to avoid:** definir explícitamente en el plan: el estado se actualiza in-place en la fila vigente; el historial de versiones queda intacto; la auditoría de transiciones vive en la tabla `ejecucion` (quién, cuándo, evidencia) y en columnas de cierre (`cerrada_por_id`, `fecha_cierre`, `observaciones_cierre`). Añadir comentario al docstring del modelo.
**Warning signs:** historial con versiones "fantasma" cuyo único cambio es el estado.

### Pitfall 3: `banda_de` y `PET_CRITICO_SEGUNDOS` con umbrales hardcodeados
**What goes wrong:** D-17 exige umbrales globales; si el tablero sigue clasificando con constantes 1.0/3.0 y el comparativo con la tabla, la misma cifra muestra bandas distintas en pantallas distintas.
**Why it happens:** `banda_de` (`priorizacion.py:69-77`) y `PET_CRITICO_SEGUNDOS` (`priorizacion.py:52`) son constantes de módulo usadas en varios DTOs y en la recurrencia.
**How to avoid:** refactor único: `banda_de(pet, critico_max, alto_max)` con defaults compatibles + un solo lector de parámetros con sesión; la recurrencia crítica pasa a comparar contra `critico_max` vigente (o contra la banda congelada — decisión del planner, ver Open Questions). Los tests existentes de priorización deben seguir verdes con los defaults.
**Warning signs:** pill del tablero y fila del comparativo en desacuerdo para el mismo PET.

### Pitfall 4: Uploads sin límites → disco lleno y archivos trampa
**What goes wrong:** sin límite de tamaño/cantidad ni validación de tipo, `/ejecucion` acepta binarios arbitrarios (un "webp" que es un ejecutable) y agota el disco del servidor del piloto.
**Why it happens:** `UploadFile` hace spooling a disco temporal sin tope por defecto.
**How to avoid:** límite por archivo (p. ej. 10 MB), máximo de archivos por ejecución (p. ej. 10), whitelist de magic bytes + extensión + content-type, nombres UUID server-side. Responder 422 con el copy bloqueado del UI-SPEC ("Ese archivo no es una foto válida…").
**Warning signs:** archivos de 0 bytes o `.exe` renombrado en `static/evidencias/`.

### Pitfall 5: La ventana "después" parcial sin aviso (D-13)
**What goes wrong:** mostrar el comparativo de una ejecución reciente como si las 4 semanas estuvieran completas — comparación injusta que la usuaria pidió evitar explícitamente.
**Why it happens:** `fecha_real + 28 días > hoy` es fácil de olvidar cuando el dato ya existe.
**How to avoid:** el DTO del comparativo SIEMPRE viaja con `ventana_completa: bool` y `dias_restantes: int | None`; el front muestra el aviso amarillo bloqueado. Test dedicado con fecha real reciente.
**Warning signs:** comparativo "completo" para una ejecución de la semana pasada.

### Pitfall 6: El escenario demo rompe la purga/recarga de /admin
**What goes wrong:** sembrar ejecuciones demo con decisiones sobre eventos simulados activa `_guardar_decisiones` → `DELETE /api/admin/ingesta` y `/recargar` responden 409 "Hay decisiones registradas sobre eventos de demostración…". Si el sembrado no es idempotente, cada `recargar` duplica ejecuciones demo.
**Why it happens:** la guardia existe desde Fase 3 (protege REC-04) y las decisiones demo SON decisiones registradas.
**How to avoid:** sembrado idempotente (get-or-create por marca determinista, p. ej. una nota de ejecución con texto fijo) y documentar en `docs/manuales/administracion.md` que tras sembrar la demo la purga queda bloqueada por diseño. La demo de un caso "Vencida" adicional (sugerencia del UI-SPEC) es opcional — confirmar con la usuaria.
**Warning signs:** contador de ejecuciones que crece en cada recargar.

### Pitfall 7: Fechas `date` vs `datetime` en ventanas y comparaciones
**What goes wrong:** `fecha_real` es `date` (del `<input type="date">`), `fecha_hora` del evento es `datetime` — comparar `date` contra `datetime` en Python lanza `TypeError`, y en SQLite las comparaciones mixtas ordenan mal.
**Why it happens:** el modelo mezcla `Date` (fecha_objetivo) y `DateTime` (fecha_hora, fecha_registro) — patrón ya presente en `decision.py`.
**How to avoid:** normalizar en el servicio: ventanas como `datetime(fecha_real) 00:00` / `datetime(fecha_real + 28d) 00:00`; `es_vencida` compara `fecha_objetivo < date.today()` (ambos `date`). Mismo trato que el patrón de mes de `priorizacion.py`.
**Warning signs:** `TypeError: can't compare datetime.datetime to datetime.date` en tests.

### Pitfall 8: Foco y estado tras el POST de ejecución (móvil en campo)
**What goes wrong:** un fallo de red en campo pierde la nota y las fotos elegidas — el UI-SPEC lo bloquea ("Las fotos y la nota se conservan").
**Why it happens:** re-montar el formulario tras el error limpia el estado de React y los File objects.
**How to avoid:** el error del POST se muestra DENTRO de la tarjeta (patrón WR-03 de `Evento.tsx`), sin desmontar el formulario; los chips de archivos viven en estado del componente. La navegación de éxito ocurre solo tras confirmación visible (patrón de temporizador de `Evento.tsx`).
**Warning signs:** formulario vacío tras un "Reintentar".

## Code Examples

### DTO del seguimiento con computados server-side (C-2 + D-09)

```python
# Source: patrón de DecisionFilaDTO (schemas/decisiones.py) — nombres resueltos, cliente pasivo
class SeguimientoFilaDTO(BaseModel):
    decision_id: int
    evento_id: int
    version: int
    estado: str                    # valor crudo del enum
    estado_etiqueta: str           # ETIQUETAS_ESTADO — el cliente nunca deriva
    interseccion_id: int
    interseccion_nombre: str
    recomendacion_titulo: str | None
    pet_segundos: float
    responsable_nombre: str
    fecha_objetivo: date | None
    proxima_revision: date | None  # D-11 — de la ejecución registrada
    es_vencida: bool               # computado: fecha_objetivo < hoy y sin ejecución
    dias_vencido: int | None       # computado — "▲ N días vencido"
    fecha_real_ejecucion: date | None
```

### Transición de estado bajo la cerradura compartida

```python
# Source: patrón de ServicioDecisiones.registrar_decision (cerradura_ingesta)
class ServicioEjecucion:
    def registrar_ejecucion(self, decision_id: int, datos: "EjecucionNuevaDTO",
                            fotos: list[UploadFile], documento: UploadFile | None) -> Ejecucion:
        with cerradura_ingesta:  # MISMA cerradura que ingesta y decisiones (C-3)
            decision = self.session.get(Decision, decision_id)
            if decision is None:
                raise DecisionNoEncontrada("Decisión no encontrada.")
            if decision.estado not in ("decidida", "en_curso"):
                raise EstadoInvalido("Solo un caso decidido o en curso acepta ejecución.")
            # ... validar nota/fecha/fotos (422 con copies del UI-SPEC) ...
            # ... guardar binarios en static/evidencias/ (nombres UUID) ...
            ejecucion = Ejecucion(decision_id=decision.id, ...)
            self.session.add(ejecucion)
            decision.estado = "seguimiento"   # D-05: transición automática
            self.session.commit()
            return ejecucion
```

### PUT de umbrales con validación estructural (D-16)

```python
# Source: patrón Pydantic del proyecto + regla 0 < X < Y del UI-SPEC
class ParametrosBandasDTO(BaseModel):
    critico_max: float = Field(gt=0, description="Crítico: menos de {X} s")
    alto_max: float = Field(gt=0, description="Alto: de {X} a {Y} s")

    @model_validator(mode="after")
    def _orden_valido(self) -> "ParametrosBandasDTO":
        if self.alto_max <= self.critico_max:
            raise ValueError("El umbral alto debe ser mayor que el crítico (0 < crítico < alto).")
        return self
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Uploads con base64 en JSON | `UploadFile` multipart nativo | estándar de FastAPI desde 0.x | Streaming a disco con spooling; menos memoria |
| Constantes de negocio en código | Tabla de parámetros + seed en lifespan | decisión D-16 de esta fase | Cambio de umbrales sin deploy, operable por ENRUTA |
| Gráfico de tendencia semanal | Cifra titular (duelo PET) | sketch 009 (2026-11-22) | Menos ruido visual; la usuaria rechazó el gráfico |

**Deprecated/outdated:**
- Parser multipart manual o base64 en JSON: innecesario con `python-multipart`.
- Validación de imágenes con Pillow para el piloto: triple validación ligera basta.

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Las decisiones nuevas nacen `en_curso` (enmienda D-05 del UI-SPEC) y `decidida` queda para filas históricas y el enum | Pattern 1 | Si la usuaria mantiene `decidida` al registrar, la transición a en_curso sería un paso adicional; afecta el chip del tablero y las pestañas |
| A2 | El estado del caso se actualiza in-place en la fila vigente (el append-only protege contenido, no flujo) | Pitfall 2 | Si se exigiera append-only total, cada transición crearía versión — el historial se llenaría de filas sin cambio de contenido |
| A3 | El comparativo se ancla a la ÚLTIMA fecha real de ejecución de la intersección (re-intervención D-07) | Pattern 4 | Con otra regla (p. ej. primera ejecución), las ventanas y la nota de fechas del sketch 009 cambian |
| A4 | La recurrencia crítica del tablero pasa a usar `critico_max` vigente (o banda congelada) — propuesta, decisión del planner | Pitfall 3 | Cambia el orden del ranking si los umbrales se alejan de 1 s |
| A5 | Límites de upload propuestos: 10 MB por archivo, máx. 10 archivos por ejecución | Pattern 2 / Pitfall 4 | Valores no validados con la usuaria ni con ENRUTA — son propuestas operativas razonables |
| A6 | Sembrado demo idempotente por marca determinista (nota de ejecución con texto fijo) | Pitfall 6 | Otra marca (p. ej. campo booleano) exige columna nueva y migración |
| A7 | `python-multipart` es segura pese al veredicto [SUS] del seam (paquete documentado por FastAPI, mantenedor core) | Package Audit | Riesgo residual bajo; el checkpoint:human-verify del planner lo cubre |

## Open Questions — todas RESUELTAS en planificación

1. **S-09 — ubicación del comparativo (D-15)**
   - What we know: el 04-UI-SPEC recomienda vista aparte "Comparativos" + entrada contextual desde el caso; el bloque es autocontenido y reutilizable.
   - What's unclear: la usuaria no ha confirmado la ubicación final.
   - Recommendation: el planner confirma con la usuaria antes de cerrar el plan de front (no adoptar en silencio); el backend no depende de esto.
   - **RESUELTA (enrutamiento):** la decisión se toma con la usuaria en el checkpoint:decision bloqueante de Task 1 de 04-04 (D-15) ANTES de implementar la vista — no se adopta en silencio; el backend (04-02) no depende de esto.

2. **¿La recurrencia crítica del tablero usa la banda congelada o el umbral vigente?**
   - What we know: D-17 pide umbrales globales; D-18 congela la banda por evento.
   - What's unclear: qué clasificación debe contar la recurrencia (la que ve el usuario o la vigente).
   - Recommendation: usar la banda congelada (coherencia tablero↔ranking); dejar el umbral vigente como alternativa documentada.
   - **RESUELTA (04-02 Task 2):** la recurrencia crítica cuenta por la banda CONGELADA del evento (coherencia tablero↔ranking con lo que el usuario ve); el umbral vigente queda documentado como alternativa.

3. **¿Se muestra el tope de 5 s de COMP-03 como nota en /admin?**
   - What we know: COMP-03 dice "1/3/5 s iniciales [POR VALIDAR]"; el moderado es abierto (≥ 3 s) y el UI-SPEC deja el 5 s "POR VALIDAR — decidir en planificación si se muestra como nota".
   - What's unclear: si la usuaria quiere ver el 5 s pendiente en la pantalla admin.
   - Recommendation: mostrar la nota "El tope de 5 s queda por validar con el Observatorio/ENRUTA" — costo cero, honestidad institucional.
   - **RESUELTA (04-04 Task 3):** se muestra la nota "El tope de 5 s del moderado queda por validar con el Observatorio/ENRUTA." en la sección de umbrales de /admin (costo cero, honestidad institucional).

4. **Columna `banda` congelada: ¿backfill por SQL o reset de BD para el piloto?**
   - What we know: create_all no añade columnas (Pitfall 1); los datos son simulados.
   - What's unclear: si el equipo prefiere un ALTER TABLE idempotente o documentar el reset.
   - Recommendation: reset documentado para la demo (datos simulados), ALTER TABLE solo si aparece una BD con decisiones que valga preservar.
   - **RESUELTA (04-02 Tasks 2–3):** reset documentado para el piloto — borrar `backend/data/cali_previene.db` y volver a ingestar (paso que aplica la columna `banda`, documentado en el manual de administración); ALTER TABLE solo si aparece una BD que valga preservar.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| uv | backend (tests, deps) | ✓ | 0.13.8 | — |
| Node.js | frontend (vitest, build) | ✓ | 22.15.0 | — |
| npm | frontend scripts | ✓ | 10.9.2 | — |
| Python | backend runtime | ✓ | 3.11.9 | — |
| fastapi / sqlalchemy | backend | ✓ | 0.163.2 / 2.1.9 (verificadas) | — |
| python-multipart | upload multipart | ✗ (no instalada) | — | instalar con `uv add --project backend python-multipart` (única dependencia nueva) |
| SQLite | BD del piloto | ✓ (embebida) | — | — |

**Missing dependencies with no fallback:** ninguna.
**Missing dependencies with fallback:** `python-multipart` — disponible en PyPI, instalación de una línea.

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest >=9.2.0 (backend) · vitest 5.1.0 + @testing-library/react 16.3.3 (frontend) |
| Config file | `backend/pyproject.toml` [tool.pytest.ini_options] · `frontend/vitest.config.ts` |
| Quick run command | `uv run --directory backend pytest tests/test_ejecucion.py -q` |
| Full suite command | `uv run --directory backend pytest -q` + `npm --prefix frontend test -- --run` |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| EXEC-01 | POST multipart guarda fotos en `static/evidencias/`, ruta en BD, 422 sin foto o sin nota | integration | `uv run --directory backend pytest tests/test_ejecucion.py -q` | ❌ Wave 0 |
| EXEC-02 | Transición decidida/en_curso → seguimiento; cierre solo desde seguimiento; nueva intervención → en_curso v{n+1} | integration | `uv run --directory backend pytest tests/test_ejecucion.py -q` | ❌ Wave 0 |
| EXEC-03 | GET /api/seguimiento trae estado, próxima revisión, es_vencida/dias_vencido computados y paginación | integration | `uv run --directory backend pytest tests/test_ejecucion.py -q` | ❌ Wave 0 |
| COMP-01 | Ventanas 4+4 semiabiertas; conteos por banda recalculados con umbrales vigentes | unit+integration | `uv run --directory backend pytest tests/test_comparativos.py -q` | ❌ Wave 0 |
| COMP-02 | PET mínimo por ventana como titular | unit | `uv run --directory backend pytest tests/test_comparativos.py -q` | ❌ Wave 0 |
| COMP-03 | GET/PUT parámetros con validación 0<X<Y; recálculo del comparativo cambia con los umbrales; banda congelada NO cambia | integration | `uv run --directory backend pytest tests/test_parametros_bandas.py -q` | ❌ Wave 0 |
| UI Seguimiento | Pestañas con contadores, fila vencida, filtro "Solo vencidos" persistente | component | `npm --prefix frontend test -- --run src/pages/Seguimiento.test.tsx` | ❌ Wave 0 |
| UI Ejecución | Dropzone accesible, validación nota+foto, éxito con transición | component | `npm --prefix frontend test -- --run src/pages/RegistroEjecucion.test.tsx` | ❌ Wave 0 |
| UI Comparativo | Duelo PET, aviso D-13, tabla de conteos | component | `npm --prefix frontend test -- --run src/pages/Comparativos.test.tsx` | ❌ Wave 0 |
| Regresión | Suite completa de fases 1–3 sigue verde con `banda_de` parametrizada | regression | `uv run --directory backend pytest -q` | ✅ existente |

### Sampling Rate
- **Per task commit:** quick command del módulo tocado
- **Per wave merge:** full suite (backend + frontend)
- **Phase gate:** suite completa verde antes de `/gsd-verify-work`

### Wave 0 Gaps
- [ ] `backend/tests/test_ejecucion.py` — cubre EXEC-01/02/03 (multipart con TestClient: `files=`/`data=` de httpx)
- [ ] `backend/tests/test_comparativos.py` — cubre COMP-01/02 (eventos artesanales en ventanas, umbrales modificados)
- [ ] `backend/tests/test_parametros_bandas.py` — cubre COMP-03 (PUT válido/inválido, recálculo)
- [ ] `frontend/src/pages/Seguimiento.test.tsx`, `RegistroEjecucion.test.tsx`, `Comparativos.test.tsx` — cubren UI
- [ ] Fixture de archivos de prueba (bytes de PNG/PDF mínimos inline) — sin binarios en el repo

## Security Domain

### Applicable ASVS Categories (nivel 1, `security_enforcement: true`)

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no (ADR-0002 — brecha transitoria, Fase 5) | Documentado como aceptado; la identidad es autodeclarada de catálogos |
| V3 Session Management | no | Sin sesión en el piloto |
| V4 Access Control | parcial (flujo, no seguridad) | Separación ejecutar/cerrar en la UI (D-06); control real en Fase 5 |
| V5 Input Validation | **yes** | Pydantic v2 en todos los DTOs; whitelist de tipos + límites de tamaño/cantidad en upload; validación 0 < X < Y en parámetros |
| V6 Cryptography | no | Sin secretos nuevos; no hay cifrado en el piloto |

### Known Threat Patterns for FastAPI + archivos subidos

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Path traversal vía `filename` del upload | Tampering / Elevation | Nombre de archivo generado server-side (UUID hex + extensión whitelist); jamás usar el nombre del cliente en rutas |
| Archivo disfrazado (content-type mentiroso) | Tampering | Magic bytes + extensión + content-type (triple validación); servir como estático sin ejecución |
| DoS por tamaño/cantidad | Denial of Service | Límite 10 MB/archivo, máx. 10 archivos; rechazo 422 temprano |
| Lectura arbitraria por el SPA catch-all | Information Disclosure | Ya mitigado en `main.py` (resolve + is_relative_to); el mount `/media` solo expone `backend/static/` |
| Evidencias de personas en espacio público (Ley 1581) | Compliance | Fuera de alcance en Fase 4 (deferred a Fase 5, ROLE-03); las evidencias viven en el servidor del piloto sin acceso público |
| SQL injection | Tampering | SQLAlchemy parametrizado en todo el código (patrón existente) |

## Sources

### Primary (HIGH confidence)
- Código del repo leído esta sesión: `backend/app/models/decision.py`, `evento.py`, `persona.py`, `interseccion.py`, `__init__.py`; `backend/app/main.py`, `config.py`, `db.py`; `backend/app/routers/decisiones.py`, `admin_ingesta.py`; `backend/app/services/priorizacion.py`, `decisiones.py`, `ingesta.py`, `generador.py`; `backend/app/schemas/decisiones.py`; `backend/tests/conftest.py`, `test_decisiones.py`; `frontend/src/App.tsx`, `api/cliente.ts`, `utils/formato.ts`, `utils/preferencias.ts`, `pages/Evento.tsx`, `components/Layout.tsx`, `package.json`, `backend/pyproject.toml`
- `.planning/phases/04-.../04-CONTEXT.md` y `04-UI-SPEC.md` (contrato de la fase)
- `.github/skills/sketch-findings-movial/` — SKILL.md + references/007, 008, 009 (CSS y copies bloqueados)

### Secondary (MEDIUM confidence)
- [CITED: fastapi.tiangolo.com/tutorial/request-files/] — requisito `python-multipart`, patrones `UploadFile`/`File`/`Form`, lista de archivos, atributos de `UploadFile`
- [CITED: fastapi.tiangolo.com/tutorial/request-forms/] — `Form`, warning de Body+Form incompatibles (el endpoint multipart NO puede mezclar JSON body)

### Tertiary (LOW confidence)
- Veredictos [SUS] del seam de legitimidad (stats de descarga PyPI no disponibles para la herramienta) — tratados en el Package Legitimacy Audit

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — dependencias existentes verificadas por import directo; única adición documentada por la fuente oficial de FastAPI
- Architecture: HIGH — patrones C-2/cerradura/estáticos leídos directamente del código de Fases 1–3
- Pitfalls: HIGH — Pitfalls 1/2/3/6 derivados de comportamiento verificado del código; 4/5/7/8 son estándar del dominio con mitigaciones concretas

**Research date:** 2026-11-23
**Valid until:** 2026-12-23 (30 días — stack estable, sin releases que afecten)
