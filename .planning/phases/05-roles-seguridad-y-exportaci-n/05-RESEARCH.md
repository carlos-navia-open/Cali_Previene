# Phase 5: Roles, seguridad y exportación - Research

**Researched:** 2026-11-25
**Domain:** Autenticación/autorización FastAPI + React (sesiones con cookie, 4 roles), salvaguardas Ley 1581 de 2012, generación de documentos PDF/Excel en el backend
**Confidence:** HIGH

## Summary

Esta fase cierra la brecha transitoria de ADR-0002: agrega autenticación con 4 roles (consulta, decisión, operación, administración), protege `/admin` y los endpoints de ingesta, y entrega los 4 documentos de exportación. El backend ya es FastAPI + SQLAlchemy 2.0 + Pydantic v2 sobre SQLite, y el frontend es React 19 + Bootstrap 5 con cliente `fetch` tipado y proxy de desarrollo same-origin — la fase se apoya en esos patrones sin introducir frameworks nuevos.

**Primary recommendation:** Sesión server-side con token opaco en cookie httpOnly + tabla `sesion` en BD (expiración deslizante de ~30 min, revocable, auditable), hash de contraseñas con `pwdlib[argon2]` siguiendo el patrón oficial actual de FastAPI (`PasswordHash.recommended()` + hash dummy anti-enumeración), autorización por dependencias FastAPI (`require_rol(...)`) en CADA router, y documentos generados en el backend con `reportlab` (PDF, puro Python — sin dependencias de sistema en Windows) y `openpyxl` (Excel). Los archivos de `/media` dejan de servirse por el montaje estático anónimo y pasan por un endpoint autenticado que conserva el contrato de URL `/media/...` — requisito para la bitácora de descargas (D-10) y para Ley 1581 (ROLE-03).

**Hallazgo clave de arquitectura:** el montaje actual `app.mount("/media", StaticFiles(...))` sirve videos y evidencias SIN autenticación y sin punto de instrumentación. La bitácora de descargas de evidencia (D-10) y las salvaguardas de datos personales (D-09..D-11, ROLE-03) exigen servir ese contenido a través de un endpoint con sesión. El navegador envía la cookie automáticamente en las peticiones de `<video>`/`<img>` same-origin, así que el cambio es transparente para la interfaz.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Decisions (bloqueadas — investigar ESTO, no alternativas)

**Mapa de permisos por rol**
- **D-01:** El rol operación **ve todo el tablero (solo lectura) y además tiene una vista "Mis casos"**; solo puede registrar evidencia en sus casos asignados. El resto del flujo (decidir, cerrar, administrar) le queda bloqueado. ("prefiero la 3 para que haya transversalidad de la información y en caso de que un funcionario no esté, otros puedan ver qué había pendiente"). *Nota: D-01 refine ROLE-02 ("ve solo sus casos asignados") — manda D-01 por ser la decisión posterior de la usuaria.*
- **D-02:** **Exportación escalonada por rol:** consulta → ficha PDF de un caso; decisión → ficha + informe de decisiones + comparativo PDF; administración → todo, incluido el Excel crudo; operación → nada.
- **D-03:** **Todos los roles ven el video** del evento en el detalle.
- **D-04:** El rol administración gestiona **todo lo que hoy es /admin más usuarios**: usuarios, catálogo de recomendaciones/causas (CRUD, D-13 de Fase 3), ingesta de datos y parámetros de bandas.

**Cuentas de usuario**
- **D-05:** **El rol administración crea y edita usuarios desde la UI** (nombre, usuario, contraseña, rol). Sin dependencia de correo corporativo ni TI externo.
- **D-06:** **Contraseña olvidada = el admin la reinicia**: asigna una contraseña temporal desde la pantalla de usuarios. Sin flujo autoservicio por email.
- **D-07:** **Sesión: botón "Cerrar sesión" visible + expiración automática por inactividad (~30 min)**.
- **D-08:** **Un rol por usuario** — Reversibility: costly (el modelo de usuarios y todos los chequeos de permisos asumen un rol único).

**Salvaguardas Ley 1581 de 2012 (ROLE-03)**
- **D-09:** **Nivel de seguridad: básico + bitácora**: contraseñas con hash, acceso por roles, sesión con expiración y bitácora de accesos. HTTPS queda como nota de despliegue.
- **D-10:** **La bitácora registra solo descargas/exportaciones de evidencia** (usuario, acción, fecha-hora), no cada visualización del video. Consultable para el rol administración.
- **D-11:** **Aviso breve en el login + nota en los documentos que contienen datos de personas** ("Datos protegidos por Ley 1581 de 2012 — uso institucional").

**Documentos de exportación**
- **D-12:** El **informe de decisiones (EXPORT-02) sale solo en Excel** — contenido: qué, quién, cuándo, estado.
- **D-13:** El **periodo del informe es un rango de fechas libre** — no atado al mes del tablero.
- **D-14:** El **Excel crudo (EXPORT-04) tiene 3 hojas en un solo archivo**: eventos crudos (PET, intersección, actores, fecha), decisiones con su ejecución y estado, y catálogos.
- **D-15:** **Todos los documentos exportados llevan la marca "DATOS SIMULADOS"** mientras la fuente sea simulada.

### the agent's Discretion
- Mecánica técnica de sesión y auth (cookies vs tokens, librerías), algoritmo de hash y política de contraseñas.
- Librerías de generación PDF/Excel y estructura interna de las plantillas (encabezado institucional sobrio según el design system).
- Endpoints, DTOs y modelo de usuarios/roles — patrones de Fases 1–4.
- Bootstrap del primer usuario administración (seed/primera ejecución) y detalle de la vista "Mis casos".
- Dónde viven los botones de exportación en la interfaz según el design system.

### Fuera de alcance (NO investigar)
- Recuperación de contraseña autoservicio por correo (sin SMTP).
- HTTPS / política formal de retención (notas de despliegue y definición institucional posterior).
- CRUD del catálogo de intersecciones/actores (solo recomendaciones/causas).
- Notificaciones (V2-03); cambios al flujo de decisión/ejecución ya construido (solo control de acceso sobre él).
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| ROLE-01 | Acceso con usuarios y 4 roles: consulta, decisión, operación, administración | Modelo `Usuario` + `Sesion`, endpoints `/api/auth/*`, dependencias `usuario_actual`/`require_rol`, matriz de permisos server-side (sección Architecture Patterns) |
| ROLE-02 | Operación ve sus casos asignados, registra ejecución con evidencia, sin decidir ni administrar | Vista "Mis casos" filtrada por `persona_id` del usuario (D-01), guard server-side de propiedad en ejecución, matriz por rol |
| ROLE-03 | Cumplimiento Ley 1581 de 2012 en videos y datos de personas | `/media` autenticado, bitácora de descargas (D-10), avisos D-11, hash argon2id, sesión con expiración (Security Domain) |
| EXPORT-01 | Ficha PDF del caso | `reportlab` platypus: evento + prioridad explicada + recomendación + decisión + estado |
| EXPORT-02 | Informe de decisiones del periodo (Excel — D-12) | `openpyxl`, rango de fechas libre (D-13), columnas qué/quién/cuándo/estado |
| EXPORT-03 | Comparativo antes/después en PDF | Reutiliza `ServicioComparativos.comparativo()` (bandas + PET mínimo) → plantilla reportlab |
| EXPORT-04 | Datos crudos en Excel para el Observatorio | `openpyxl` con 3 hojas en un archivo (D-14) |
</phase_requirements>

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Autenticación (login/logout/sesión) | API/Backend | — | El backend emite la cookie, valida la sesión y expira por inactividad; el navegador nunca decide identidad |
| Autorización (4 roles, D-01..D-04) | API/Backend | Frontend (solo UX) | Los chequeos viven en dependencias FastAPI; ocultar botones en React es cosmética, nunca el control |
| "Mis casos" (operación) | API/Backend | Frontend | El filtro por `persona_id` del usuario es un `WHERE` server-side; el front solo pinta |
| Bitácora de descargas (D-10) | API/Backend | — | Solo el backend sabe quién descarga qué; se escribe en los endpoints de exportación y evidencia |
| Protección de `/media` | API/Backend | — | Reemplaza el montaje estático anónimo por endpoint autenticado (mismo contrato de URL) |
| Generación PDF/Excel | API/Backend | — | `reportlab`/`openpyxl` son librerías Python; el navegador no genera documentos |
| Descarga de documentos | Browser/Client | API/Backend | El front pide con `fetch` (cookie automática) y dispara el guardado del blob |
| Menú por rol + chip de identidad | Browser/Client | API (sirve el rol) | Sketch 011: "lo prohibido ni aparece" — el menú se arma con el rol de `GET /api/auth/me` |
| Pantalla de login + avisos D-11 | Browser/Client | API (valida) | Sketch 010: tarjeta centrada, avisos como pie |
| Alta/edición de usuarios (D-05/D-06) | API/Backend | Frontend (modal) | El hash y la política de contraseñas viven en el backend; el modal es un formulario más |
| Expiración por inactividad (D-07) | API/Backend | Frontend (redirección) | `ultima_actividad` se actualiza en cada request autenticado; el front reacciona al 401 |

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| `pwdlib[argon2]` | 0.4.2 | Hash de contraseñas (argon2id) | Es la librería que la documentación OFICIAL actual de FastAPI usa en sus tutoriales de seguridad (`from pwdlib import PasswordHash`; `PasswordHash.recommended()`), reemplazo moderno de passlib [VERIFIED: fastapi.tiangolo.com/advanced/security/oauth2-scopes/ + resolución PyPI 2026-11-25] |
| `openpyxl` | 3.1.5 | Generación de .xlsx (EXPORT-02, EXPORT-04) | Estándar de facto para Excel en Python, puro Python, sin dependencias de sistema [VERIFIED: resolución PyPI vía uv] |
| `reportlab` | 5.1.2 | Generación de PDF (EXPORT-01, EXPORT-03) | El generador PDF puro Python de referencia; su capa `platypus` estructura documentos con párrafos y tablas; sin GTK/dependencias nativas en Windows [VERIFIED: resolución PyPI; enfoque platypus ASSUMED] |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| `secrets` (stdlib) | — | Token de sesión opaco (`secrets.token_urlsafe(32)`) | Crear el token de cada sesión — nunca `random` ni hash del user-agent |
| `itsdangerous` | 2.2.0 | Firma de cookies (alternativa) | SOLO si se eligiera cookie firmada sin tabla de sesiones — no es la recomendación principal [VERIFIED: resolución PyPI] |
| `argon2-cffi` | 25.1.0 | Backend argon2id de pwdlib | Llega como dependencia del extra `[argon2]` |
| (nada más) | — | — | Sin JWT, sin OAuth2 flows, sin librerías de sesión de terceros: la sesión es una tabla y una dependencia FastAPI |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Sesión en BD + cookie opaco | JWT Bearer (patrón OAuth2 de los docs) | JWT no es revocable ni expira por inactividad sin refresh tokens; los elementos `<video>` no mandan header `Authorization`. Para SPA same-origin con administración de usuarios, la sesión en BD es más simple y auditable |
| Sesión en BD + cookie opaco | `SessionMiddleware` de Starlette (cookie firmada con `itsdangerous`) | La cookie firmada no da expiración deslizante ni revocación (desactivar un usuario no mata sus cookies) sin hacks; como igualmente hay que consultar la BD por la bitácora y el rol vigente, la tabla `sesion` no cuesta más |
| `reportlab` | `weasyprint` (HTML→PDF) | weasyprint requiere librerías nativas GTK/Pango en Windows — riesgo de instalación para el equipo pequeño [ASSUMED]; reportlab es puro Python |
| `pwdlib` | `passlib[bcrypt]` (tutoriales antiguos) | passlib 1.7.4 (2020) tiene incompatibilidad conocida con bcrypt>=4.1 y está sin mantenimiento [ASSUMED]; los docs oficiales de FastAPI ya migraron a pwdlib [VERIFIED: docs FastAPI] |
| `openpyxl` | `xlsxwriter` / `pandas` | xlsxwriter solo escribe (sirve) pero pandas arrastra numpy para un piloto; openpyxl permite además RELEER el archivo en los tests |

**Installation:**
```bash
uv add --directory backend "pwdlib[argon2]" openpyxl reportlab
```
(npm: ninguna dependencia nueva en el frontend — la descarga es `fetch` + blob nativo.)

## Package Legitimacy Audit

> Verificación ejecutada 2026-11-25: resolución contra PyPI con `uv pip install --dry-run` (ecosistema correcto: Python/PyPI) y contraste con la documentación oficial de FastAPI. El shim `gsd-tools query package-legitimacy` no está disponible en este entorno (Windows/PowerShell); la verificación manual cubre existencia en registro + fuente autorizada.

| Package | Registry | Age | Downloads | Source Repo | Verdict | Disposition |
|---------|----------|-----|-----------|-------------|---------|-------------|
| pwdlib | PyPI | — | — | github.com/frankie567/pwdlib [ASSUMED] | OK* | Approved — referenciado por la documentación oficial de FastAPI [VERIFIED: docs FastAPI] |
| argon2-cffi | PyPI | ~10 yrs | muy alta | github.com/phxql/argon2-cffi [ASSUMED] | OK | Approved — estándar argon2 en Python |
| openpyxl | PyPI | ~15 yrs | muy alta | bitbucket.org/openpyxl/openpyxl [ASSUMED] | OK | Approved — estándar xlsx |
| reportlab | PyPI | ~20+ yrs | muy alta | hg/reportlab + github mirror [ASSUMED] | OK | Approved — estándar PDF puro Python |
| secrets (stdlib) | — | — | — | CPython | OK | Approved |

**Packages removed due to [SLOP] verdict:** none
**Packages flagged as suspicious [SUS]:** none

*Nota: las señales de antigüedad/descargas son conocimiento de entrenamiento [ASSUMED]; lo VERIFIED es (a) que resuelven en PyPI hoy y (b) que pwdlib es el patrón de los docs oficiales de FastAPI. Ninguna dependencia nueva del frontend.

## Architecture Patterns

### System Architecture Diagram

```mermaid
flowchart TD
    Navegador[Navegador - React SPA] -->|"POST /api/auth/login<br/>(usuario + contraseña)"| Auth[Router auth]
    Auth -->|"1. busca Usuario por 'usuario'"| BD[(SQLite)]
    Auth -->|"2. pwdlib verify vs hash<br/>(o vs DUMMY_HASH si no existe)"| Hash[argon2id]
    Auth -->|"3. crea fila Sesion<br/>token = secrets.token_urlsafe"| BD
    Auth -->|"4. Set-Cookie httpOnly<br/>SameSite=Lax"| Navegador
    Navegador -->|"cada request /api/* y /media/*<br/>(cookie va sola, same-origin)"| Dep[Dependencia usuario_actual]
    Dep -->|"lee cookie → fila Sesion<br/>¿ultima_actividad + 30 min?<br/>actualiza ultima_actividad"| BD
    Dep -->|"rol OK → handler<br/>rol NO → 403<br/>sin sesión → 401"| Routers[Routers existentes<br/>+ admin/usuarios + exportaciones]
    Routers -->|"GET /media/{ruta}<br/>FileResponse con sesión válida"| Media[Videos y evidencias]
    Routers -->|"genera documento"| Docs[reportlab PDF<br/>openpyxl XLSX]
    Docs -->|"marca DATOS SIMULADOS · PILOTO<br/>+ nota Ley 1581 (D-11/D-15)"| Navegador
    Routers -->|"cada descarga/exportación →<br/>INSERT bitacora_descarga (D-10)"| BD
    Navegador -->|"fetch → blob → <a download>"| Save[Guardado local del documento]
```

### Recommended Project Structure
```
backend/app/
├── auth.py                 # NUEVO: hashing, sesión, dependencias usuario_actual/require_rol
├── models/
│   └── usuario.py          # NUEVO: Usuario, Sesion, BitacoraDescarga
├── routers/
│   ├── auth.py             # NUEVO: /api/auth/login, /logout, /me, /cambiar-contrasena
│   ├── admin_usuarios.py   # NUEVO: CRUD usuarios + restablecer (D-05/D-06)
│   ├── admin_bitacora.py   # NUEVO: consulta de bitácora (D-10)
│   ├── exportaciones.py    # NUEVO: los 4 documentos (EXPORT-01..04)
│   └── media.py            # NUEVO: /media/{ruta} autenticado (reemplaza StaticFiles mount)
├── services/
│   ├── exportacion_pdf.py  # NUEVO: plantillas platypus (ficha, comparativo)
│   └── exportacion_xlsx.py # NUEVO: informe de decisiones + datos crudos (3 hojas)
└── schemas/
    └── usuarios.py         # NUEVO: DTOs Pydantic de usuarios/sesión
frontend/src/
├── api/cliente.ts          # + funciones auth/exportación; manejo centralizado de 401
├── contexto/SesionContexto.tsx   # NUEVO: usuario actual, login/logout, carga inicial
├── components/
│   ├── RutaProtegida.tsx   # NUEVO: envuelve rutas; redirige a /login sin sesión
│   └── Layout.tsx          # menú por rol + chip de identidad + Cerrar sesión (sketch 011)
└── pages/
    ├── Login.tsx           # NUEVO (sketch 010)
    ├── MisCasos.tsx        # NUEVO: casos de ejecución del usuario operación
    ├── Exportar.tsx        # NUEVO: 4 fichas (sketch 013)
    └── Admin.tsx           # + sección Usuarios (sketch 012)
```

### Pattern 1: Sesión server-side con cookie httpOnly (mecánica recomendada)
**What:** Token opaco en cookie + tabla `sesion` con `ultima_actividad`. La expiración deslizante de D-07 y la revocación (desactivar usuario, logout) son triviales; la bitácora y el rol vigente se consultan de la BD en cada request.
**When to use:** Siempre en esta fase — SPA same-origin (el backend sirve el frontend en producción; en dev el proxy de Vite hace same-origin [VERIFIED: frontend/vite.config.ts:5-11]).
**Example:**
```python
# Patrón de sesión — mecanismo propio (discretion), primitivas stdlib
import secrets
from datetime import datetime, timedelta

MINUTOS_INACTIVIDAD = 30  # D-07

# POST /api/auth/login (JSON {usuario, contrasena})
# 1) Buscar usuario; si NO existe → verificar contra DUMMY_HASH igualmente
#    (anti-enumeración por tiempo — patrón de los docs oficiales de FastAPI:
#    DUMMY_HASH = password_hash.hash("dummypassword")) [VERIFIED: docs FastAPI]
# 2) Si existe y la contraseña verifica Y activo:
token = secrets.token_urlsafe(32)
sesion = Sesion(token=token, usuario_id=u.id,
                ultima_actividad=datetime.now())
response.set_cookie(
    "sesion_cali_previene", token,
    httponly=True, samesite="lax",  # secure=True queda como nota de despliegue (D-09)
)
```
**Reglas de la dependencia `usuario_actual`:** sin cookie o sesión inexistente → 401; `ultima_actividad` vencida → borrar fila y 401; usuario `activo=False` → 401 (borrar la sesión); sesión válida → actualizar `ultima_actividad` (deslizante) y exponer `Usuario`. `require_rol(*roles)` envuelve a `usuario_actual` y lanza 403 si el rol no está.

### Pattern 2: Modelo de usuarios sobre el catálogo de personas
**What:** Tabla `usuario` separada con FK única a `persona` (el catálogo de Fase 3 que ya usan `decision.registrado_por_id` y `ejecucion.responsable_id` [VERIFIED: backend/app/models/decision.py:56-63, backend/app/models/ejecucion.py:36-38]). Así "Mis casos" filtra ejecuciones por `persona_id` sin duplicar identidad.
**When to use:** Siempre — no mezclar autenticación con el catálogo (hay personas que no son usuarios, p. ej. apoyo externo).
**Example:**
```python
# Valores de rol RECOMENDADOS (discretion — D-08: un rol por usuario):
ROLES_USUARIO = ("consulta", "decision", "operacion", "administracion")

class Usuario(Base):
    __tablename__ = "usuario"
    id: Mapped[int] = mapped_column(primary_key=True)
    persona_id: Mapped[int] = mapped_column(ForeignKey("persona.id"), unique=True)
    usuario: Mapped[str] = mapped_column(String(60), unique=True)  # login
    password_hash: Mapped[str] = mapped_column(String(255))
    rol: Mapped[str] = mapped_column(String(20))  # ∈ ROLES_USUARIO — validación en schema (patrón D-08 de Persona)
    activo: Mapped[bool] = mapped_column(default=True)  # desactivar ≠ borrar (sketch 012)
    ultimo_ingreso: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

class Sesion(Base):
    __tablename__ = "sesion"
    token: Mapped[str] = mapped_column(String(64), primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"), index=True)
    ultima_actividad: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

class BitacoraDescarga(Base):
    __tablename__ = "bitacora_descarga"
    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"))
    accion: Mapped[str] = mapped_column(String(60))   # p. ej. "ficha_pdf", "evidencia", "excel_crudo"
    detalle: Mapped[str | None] = mapped_column(String(300), nullable=True)
    fecha_hora: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
```
⚠ Los roles de acceso (`decision`, `operacion`, …) NO son el mismo espacio de valores que `Persona.rol` (`"decision" | "ejecucion"` del catálogo) [VERIFIED: backend/app/models/persona.py:14-18]. No reutilizar la columna para dos semánticas.

### Pattern 3: Matriz de permisos server-side (D-01..D-04, D-02)
**What:** Cada router declara su dependencia de rol; la propiedad del caso se verifica en el servicio, no en el front.
**When to use:** En TODOS los endpoints, incluidos los que ya existen.
**Example:**
```python
# Matriz RECOMENDADA (los derechos de administración heredan todo):
#  Ver tablero/detalle/seguimiento/comparativos : consulta, decision, operacion, administracion
#  Decidir / anular (POST decisiones)           : decision, administracion
#  Registrar ejecución (POST ejecucion)         : operacion (SOLO casos propios), decision*, administracion
#    * D-01: decisión también puede registrar evidencia de su caso; el sketch 008
#      concentra la tarea en el ejecutor — resolver en plan (ver Open Questions 3).
#  Cerrar caso                                  : decision, administracion (D-06 de Fase 4: no juez y parte)
#  /api/admin/* (ingesta, usuarios, catálogo, parámetros, bitácora) : administracion
#  Exportaciones (D-02)                         : ficha → todos menos operacion;
#    informe + comparativo → decision, administracion; excel crudo → administracion
@router.post("/api/admin/ingesta", dependencies=[Depends(require_rol("administracion"))])
def cargar_datos(...): ...
```

### Pattern 4: Descarga de documentos desde React
**What:** `fetch` con cookie automática (same-origin), luego `blob` + `<a download>`. Nunca `window.open` a una URL protegida (pierde control de errores y del estado "Generando…" del sketch 013).
**When to use:** Los 4 documentos y la descarga de evidencias.
**Example:**
```typescript
// cliente.ts — descarga con estado y manejo de error en español
export async function descargarDocumento(url: string, nombre: string): Promise<void> {
  const respuesta = await pedir(url);            // fetch + cookies same-origin
  if (!respuesta.ok) await procesar(respuesta);  // lanza ErrorApi con detail (403/404)
  const blob = await respuesta.blob();
  const enlace = document.createElement("a");
  enlace.href = URL.createObjectURL(blob);
  enlace.download = nombre;
  enlace.click();
  URL.revokeObjectURL(enlace.href);
}
```
**Manejo de 401 centralizado:** en `procesar`/`pedir` de `cliente.ts` [VERIFIED: frontend/src/api/cliente.ts:104-142] — si `status === 401`, notificar al `SesionContexto` (evento o callback) para redirigir a `/login` con mensaje "Su sesión finalizó por inactividad".

### Pattern 5: Plantillas de documentos con reportlab platypus
**What:** `SimpleDocTemplate` + `Paragraph`/`Table`/`Spacer` para la ficha y el comparativo; `openpyxl` normal (no write-only — el volumen del piloto es pequeño y los tests releen el archivo).
**When to use:** EXPORT-01..04.
**Example:**
```python
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table

def ficha_pdf(datos: dict) -> bytes:
    bufer = BytesIO()
    doc = SimpleDocTemplate(bufer, pagesize=letter, title="Ficha del caso — Cali Previene")
    estilos = getSampleStyleSheet()
    # Estilo sobrio institucional; Helvetica (WinAnsi) cubre á é í ó ú ñ · — [ASSUMED]
    marca = ParagraphStyle("marca", parent=estilos["Normal"], textColor="#9A7B0A", fontSize=9)
    historia = [
        Paragraph("DATOS SIMULADOS · PILOTO", marca),           # D-15
        Paragraph("Cali Previene — Secretaría de Movilidad de Santiago de Cali", estilos["Title"]),
        Spacer(1, 6),
        Paragraph("Datos protegidos por Ley 1581 de 2012 — uso institucional", estilos["Italic"]),  # D-11
        Table([[k, v] for k, v in datos.items()], colWidths=[150, 350]),  # etc.
    ]
    doc.build(historia)
    return bufer.getvalue()
# Respuesta: Response(content=pdf, media_type="application/pdf",
#                     headers={"Content-Disposition": 'attachment; filename="ficha-EV-1042.pdf"'})
```

### Anti-Patterns to Avoid
- **JWT stateless para esta SPA:** no revoca (desactivar usuario no cierra sesión), no expira por inactividad sin refresh tokens, y los `<video>` no mandan `Authorization`. Sesión en BD.
- **Delegar la autorización al frontend:** ocultar botones (sketch 011) es UX; si el endpoint no tiene dependencia de rol, el rol no existe.
- **passlib con bcrypt moderno:** incompatibilidad documentada con bcrypt>=4.1 [ASSUMED] — usar `pwdlib`.
- **Servir evidencias por el montaje estático anónimo:** sin bitácora posible (D-10) y sin control de acceso (ROLE-03).
- **Borrar usuarios:** solo desactivar conservando historial (sketch 012; las decisiones/ejecuciones referencian `persona`).
- **Mensajes de login específicos:** "El usuario no existe" habilita enumeración — siempre "Usuario o contraseña incorrectos".
- **Reusar el token de sesión en re-login:** generar token NUEVO en cada login (rotación — evita fijación de sesión).

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Hash de contraseñas | MD5/SHA caseros, sal manual | `pwdlib` `PasswordHash.recommended()` (argon2id) | Argon2id resiste GPU; el manejo de sal/kms es fácil de hacer mal |
| Comparación de hash | comparar strings | `password_hash.verify()` | Verificación en tiempo constante del algoritmo |
| Tokens de sesión | `uuid4`/`random` | `secrets.token_urlsafe(32)` | CSPRNG del stdlib; uuid4 también sirve pero `secrets` comunica intención |
| Generar .xlsx | XML a mano, CSV con extensión .xlsx | `openpyxl` | CSV no tiene hojas múltiples (D-14 exige 3 hojas) ni formatos |
| Generar PDF | imprimir a PDF, HTML a mano | `reportlab` platypus | Paginación, tablas y estilos resueltos; puro Python |
| Expulsión de sesión por inactividad | temporizadores en el front | `ultima_actividad` en BD evaluada server-side | El reloj que manda es el del servidor; el front solo reacciona al 401 |

**Key insight:** todo lo criptográfico y todo lo de formato de archivo ya tiene solución estándar; el valor de esta fase está en el cableado (dependencias FastAPI, matriz de roles, bitácora) y en la interfaz (sketches 010–013), no en inventar primitivas.

## Common Pitfalls

### Pitfall 1: `/media` sigue anónimo después del login
**What goes wrong:** `app.mount("/media", StaticFiles(...))` en `main.py` [VERIFIED: backend/app/main.py:113-120] sirve clips y evidencias a cualquiera con la URL, sin sesión y sin bitácora — cierra ROLE-03 por la mitad y hace imposible D-10.
**Why it happens:** el montaje estático de Fase 1 era correcto sin login; se olvida al agregar auth porque no pasa por `/api`.
**How to avoid:** reemplazar el montaje por una ruta `GET /media/{ruta:path}` que exija `usuario_actual` (y para `evidencias/`, opcionalmente propiedad del caso), sirviendo con `FileResponse` tras validar que la ruta resuelta quede DENTRO de la raíz estática (mismo guard CR-01 del catch-all del SPA [VERIFIED: backend/app/main.py:127-133]).
**Warning signs:** un `curl` sin cookie descarga una evidencia; la tabla `bitacora_descarga` no crece al descargar evidencia.

### Pitfall 2: Confundir 401 con 403
**What goes wrong:** el front redirige a `/login` en 403, o muestra "no autorizado" cuando solo había que iniciar sesión.
**How to avoid:** convención fija — **401** sin sesión válida (redirigir a login); **403** con sesión pero rol/propiedad insuficiente (pantalla de "no autorizado", NO redirigir).
**Warning signs:** bucles de redirección; usuarios de rol consulta viendo el login al hacer clic en algo visible.

### Pitfall 3: La expiración "por inactividad" se implementa como expiración absoluta
**What goes wrong:** con `max_age` de cookie o JWT `exp` desde el login, un funcionario que lleva 35 min trabajando recibe logout en plena decisión (D-07 pide inactividad, no duración total).
**How to avoid:** `ultima_actividad` actualizada en cada request autenticado; la ventana de 30 min se mide desde el ÚLTIMO uso.
**Warning signs:** quejas de "me saca aunque esté trabajando"; sesiones que viven para siempre tras un solo login.

### Pitfall 4: Enumeración de usuarios en el login
**What goes wrong:** responder rápido y distinto cuando el usuario no existe deja sondear qué cuentas existen (dato personal, Ley 1581).
**How to avoid:** patrón de los docs oficiales de FastAPI — verificar contra `DUMMY_HASH` cuando el usuario no existe [VERIFIED: fastapi.tiangolo.com/advanced/security/oauth2-scopes/], mismo mensaje de error para ambos casos.
**Warning signs:** tiempos de respuesta distintos entre "usuario inexistente" y "contraseña mala".

### Pitfall 5: Doble semántica de "rol" (acceso vs catálogo de personas)
**What goes wrong:** reutilizar `Persona.rol` (`"decision" | "ejecucion"`) [VERIFIED: backend/app/models/persona.py:14-18] para los 4 roles de acceso corrompe el catálogo y las listas de sugerencia.
**How to avoid:** `Usuario.rol` con sus 4 valores propios; la FK `persona_id` conecta identidad de acceso con identidad de catálogo.
**Warning signs:** una persona "ejecucion" desaparece del selector de responsables porque se le asignó rol consulta.

### Pitfall 6: "Contraseña temporal" sin forma de cambiarla
**What goes wrong:** D-06 hace que el admin asigne contraseñas temporales; si el usuario no puede cambiarla, el admin conoce permanentemente las credenciales de todos.
**How to avoid:** endpoint `POST /api/auth/cambiar-contrasena` para el usuario autenticado (verificar la actual, exigir mínimo de longitud) + entrada en la interfaz (ver Open Questions 1).
**Warning signs:** el manual sugiere "pídale la contraseña al administrador".

### Pitfall 7: PET con coma decimal dentro del Excel crudo
**What goes wrong:** escribir "0,74" como texto rompe los cálculos del Observatorio (D-14: "El Observatorio cruza lo que quiera").
**How to avoid:** números crudos en celdas numéricas (`pet_segundos` como float); la coma decimal es SOLO presentación de la interfaz y de los PDF.
**Warning signs:** celdas alineadas a la izquierda en Excel; `=PROMEDIO()` da #VALOR!.

### Pitfall 8: El informe de decisiones filtra por mes del tablero
**What goes wrong:** reusar el selector de mes del tablero viola D-13 (rango de fechas libre, ej. feb–oct completo).
**How to avoid:** parámetros `desde`/`hasta` propios del endpoint de exportación, validados (`desde <= hasta`).
**Warning signs:** el comité pide "de febrero a octubre" y recibe un solo mes.

### Pitfall 9: Tests de rol que se saltan la matriz
**What goes wrong:** probar solo "el admin puede todo" deja pasar que un rol bajo acceda por un router olvidado.
**How to avoid:** test parametrizado (rol × familia de endpoint) que afirme 401/403/200 según la matriz; el `TestClient` de FastAPI conserva cookies entre requests [ASSUMED — comportamiento estándar de `httpx.Client`], así que cada test hace login real y encadena la petición.

### Pitfall 10: Seed del primer administrador bloqueado por bootstrap
**What goes wrong:** sin usuarios, nadie puede crear el primer admin desde la UI.
**How to avoid:** en el `lifespan` (junto a `sembrar_catalogos` y `sembrar_parametros` [VERIFIED: backend/app/main.py:26-38]), si `usuario` está vacía → sembrar el admin con contraseña desde `Settings` (p. ej. `admin_contrasena_inicial`, exigible cambiar en el primer ingreso). Documentarla en `docs/manuales/administracion.md`.
**Warning signs:** BD nueva sin forma de entrar.

## Code Examples

### Endpoint de login completo (backend)
```python
# Patrón: docs oficiales de FastAPI (pwdlib + DUMMY_HASH) adaptado a cookie de sesión
# Source: https://fastapi.tiangolo.com/advanced/security/oauth2-scopes/ (verify_password/authenticate_user)
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel

router = APIRouter(prefix="/auth", tags=["autenticación"])

class Credenciales(BaseModel):
    usuario: str
    contrasena: str

@router.post("/login")
def login(cuerpo: Credenciales, response: Response,
          session: Session = Depends(get_session)) -> dict:
    u = session.execute(
        select(Usuario).where(Usuario.usuario == cuerpo.usuario)
    ).scalar_one_or_none()
    if u is None:
        hash_dummy.verify(cuerpo.contrasena)          # gastar el mismo tiempo
        raise HTTPException(401, "Usuario o contraseña incorrectos")
    if not password_hash.verify(cuerpo.contrasena, u.password_hash) or not u.activo:
        raise HTTPException(401, "Usuario o contraseña incorrectos")
    token = secrets.token_urlsafe(32)                  # token NUEVO en cada login
    session.add(Sesion(token=token, usuario_id=u.id, ultima_actividad=datetime.now()))
    u.ultimo_ingreso = datetime.now()
    session.commit()
    response.set_cookie("sesion_cali_previene", token, httponly=True, samesite="lax")
    return {"nombre": u.persona.nombre, "rol": u.rol}
```

### Dependencias de autorización
```python
from fastapi import Depends, HTTPException
from fastapi.security.utils import get_authorization_scheme_param  # no aplica; se lee cookie

def usuario_actual(token: str | None = Depends(cookie_sesion),
                   session: Session = Depends(get_session)) -> Usuario:
    if token is None:
        raise HTTPException(401, "Debe iniciar sesión")
    sesion = session.get(Sesion, token)
    if sesion is None or datetime.now() - sesion.ultima_actividad > timedelta(minutes=30):
        if sesion is not None:
            session.delete(sesion); session.commit()
        raise HTTPException(401, "Su sesión finalizó por inactividad")
    sesion.ultima_actividad = datetime.now(); session.commit()
    u = session.get(Usuario, sesion.usuario_id)
    if u is None or not u.activo:
        raise HTTPException(401, "Usuario inactivo")
    return u

def require_rol(*roles: str):
    def dependencia(u: Usuario = Depends(usuario_actual)) -> Usuario:
        if u.rol not in roles:
            raise HTTPException(403, "No tiene permisos para esta acción")
        return u
    return dependencia
```

### Endpoint de exportación con bitácora y escalonado (D-02/D-10/D-15)
```python
@router.get("/exportaciones/datos-crudos")
def datos_crudos(u: Usuario = Depends(require_rol("administracion")),
                 session: Session = Depends(get_session)) -> Response:
    xlsx = generar_excel_crudo(session)          # 3 hojas — D-14
    session.add(BitacoraDescarga(usuario_id=u.id, accion="excel_crudo",
                                 detalle="3 hojas"))
    session.commit()
    return Response(xlsx, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="datos-crudos-cali-previene.xlsx"'})
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| passlib en tutoriales FastAPI | pwdlib (`PasswordHash.recommended()`) | Ya vigente en los docs actuales de FastAPI | Los nuevos tutoriales con passlib quedaron desactualizados; pwdlib es lo documentado [VERIFIED: docs FastAPI] |
| Cookie firmada (itsdangerous) como sesión "por defecto" en Starlette | Tabla de sesiones para apps con revocación/auditoría | — | La bitácora D-10 y la desactivación de usuarios inclinan a la tabla [razonamiento propio] |
| reportlab 4.x | 5.x (5.1.2 en PyPI) | actual | API platypus estable; misma forma de uso [VERIFIED: resolución PyPI] |

**Deprecated/outdated:**
- passlib: sin mantenimiento, roto con bcrypt>=4.1 [ASSUMED] — no usar en código nuevo.

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | El usuario autenticado puede cambiar su propia contraseña (implícito en D-06 "contraseña temporal"; no está escrito) | Pitfall 6, Open Questions 1 | Medio — el admin conoce credenciales permanentes; se decide en plan |
| A2 | Seed del primer admin con contraseña desde `Settings` (env/`.env`), documentada en el manual | Pitfall 10 | Bajo — discretion explícita del CONTEXT |
| A3 | Helvetica/WinAnsi de reportlab cubre el español (á é í ó ú ñ · —) sin registrar TTF; sin tipografías Space Grotesk en PDF | Pattern 5 | Bajo — estético; registrar TTF del design system es mejora opcional |
| A4 | La bitácora vive en tabla SQLite propia (no syslog/external) y alcanza para el piloto (D-09 "básico + bitácora") | Pattern 2 | Bajo — coherente con el nivel decidido |
| A5 | `TestClient` conserva cookies entre requests (login real en tests de rol) | Pitfall 9 | Bajo — si no, se copia la cookie a mano en el test |
| A6 | Política de contraseñas mínima: longitud ≥ 8, sin reglas de complejidad | Standard Stack (discretion) | Bajo — ajustable en una constante |
| A7 | Bloqueo de intentos fallidos de login en memoria del proceso (sin Redis/dependencias) es proporcional al piloto | Security Domain | Bajo — si se juzga excesivo, se deja como nota |
| A8 | Clipping: los clips demo bajo `/media` autenticado no rompen el UAT de fases previas (el `<video src="/media/clips/...">` recibe la cookie same-origin) | Pitfall 1 | Medio — si fallara, servir clips por query param firmado o mantener demo público |
| A9 | Nombres exactos de valores de rol (`"consulta"`, `"decision"`, `"operacion"`, `"administracion"`) — discretion, no leídos de un contrato existente | Pattern 2 | Bajo — quedan fijados en el plan |

## Open Questions (RESOLVED — por el planner en los planes de la fase)

1. **¿Cambio de contraseña propia?**
   - What we know: D-06 crea contraseñas temporales; A1 asume que el usuario puede cambiarla.
   - What's unclear: ¿la fase incluye la pantalla/endpoint "Cambiar contraseña" para el usuario, o solo el restablecimiento del admin?
   - Recommendation: incluirla (pequeña, cierra el ciclo de la contraseña temporal); decidir en plan.
   - **RESUELTA (planner):** SÍ se incluye — endpoint `POST /api/auth/cambiar-contrasena` + botón terciario "Cambiar contraseña" junto al chip de identidad, modal con el patrón ConfirmacionAccion (05-01 Task 1).

2. **¿Dónde consulta la bitácora el rol administración?**
   - What we know: D-10 dice "consultable para el rol administración"; el sketch 011 muestra el panel con 4 tarjetas (Usuarios, Catálogo, Parámetros, Exportar) — sin pestaña de bitácora.
   - What's unclear: ¿quinta tarjeta/pestaña en /admin, o basta con la tabla consultable vía datos?
   - Recommendation: agregar una sección simple de bitácora en /admin (tabla densa, solo lectura) — poco costo, cierra D-10 visible.
   - **RESUELTA (planner):** La bitácora vive como sección al pie de /exportar, SOLO para administración (05-04 Task 2, sketch 013) — el API `GET /api/admin/bitacora` se construye en 05-02 Task 1; no se añade quinta tarjeta al panel.

3. **¿Quién puede registrar ejecución?**
   - What we know: ROLE-02 (operación registra evidencia) y el guard "no juez y parte" de Fase 4 (D-06: quien cierra ≠ quien ejecutó); D-01 dice que operación "solo puede registrar evidencia en sus casos asignados".
   - What's unclear: ¿el rol decisión también registra ejecuciones (p. ej. cuando él mismo ejecuta), o solo operación?
   - Recommendation: operación (solo propios) + administración (cualquiera); que el rol decisión mantenga su foco en decidir/cerrar — confirmar con la usuaria en plan.
   - **RESUELTA (planner):** Operación (solo casos propios) + administración (cualquiera); el rol decisión NO registra ejecución — require_rol("operacion", "administracion") en POST ejecución (05-01 Task 2).

4. **"Mis casos": alcance exacto del filtro.**
   - What we know: D-01 habla de "casos asignados" del rol operación; `Ejecucion.responsable_id` referencia `Persona` [VERIFIED: backend/app/models/ejecucion.py:36-38].
   - What's unclear: ¿"sus casos" = ejecuciones donde su Persona es responsable? ¿incluye decisiones donde es responsable pero sin ejecución?
   - Recommendation: ejecuciones vigentes donde `Ejecucion.responsable_id == usuario.persona_id`, con estado y plazo — columnas del sketch 011.
   - **RESUELTA (planner):** El filtro es sobre `Decision.responsable_id == usuario.persona_id` (decisiones vigentes, estados decidida/en_curso/seguimiento) — incluye los casos aún NO ejecutados, que son justamente la tarea del rol; la recomendación original dejaría invisibles esos casos (05-01 Task 2).

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | Backend (todo) | ✓ | 3.11.9 (pyproject: >=3.11) [VERIFIED: pyproject.toml:5 + terminal] | — |
| uv | Instalación de dependencias | ✓ | 0.13.8 [VERIFIED: terminal] | — |
| FastAPI/SQLAlchemy/Pydantic | Backend | ✓ | 0.163.2 / 2.1.9 / 2.14.3 [VERIFIED: venv] | — |
| Node.js + npm | Frontend (tests/build) | ✓ | 22.15.0 / 10.9.2 [VERIFIED: terminal] | — |
| pytest + httpx (TestClient) | Tests de roles/auth | ✓ | 9.2.0 / 0.28.1 [VERIFIED: venv] | — |
| Vitest + Testing Library | Tests de login/menú por rol | ✓ | 5.1.0 / 16.3.3 [VERIFIED: frontend/package.json] | — |
| `pwdlib[argon2]`, `openpyxl`, `reportlab` | NUEVAS — por instalar | ✗ (resuelven en PyPI) | 0.4.2 / 3.1.5 / 5.1.2 | — (instalación trivial con uv, sin dependencias nativas) |
| SMTP | No requerido (fuera de alcance) | ✗ | — | No aplica — D-06 |

**Missing dependencies with no fallback:** ninguna.
**Missing dependencies with fallback:** las 3 librerías nuevas aún no están instaladas; el plan debe incluirlas en el primer task (`uv add --directory backend "pwdlib[argon2]" openpyxl reportlab`).

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest 9.2.0 (backend, 121 tests ✓) + Vitest 5.1.0 con Testing Library (frontend, 92 tests ✓) |
| Config file | `backend/pyproject.toml` `[tool.pytest.ini_options]` (testpaths=["tests"]) · `frontend/vitest.config.ts` |
| Quick run command | `uv run --directory backend pytest -x -q tests/test_auth.py` · `npm --prefix frontend test -- --run src/test/` |
| Full suite command | `npm run test` (raíz: Vitest + pytest) [VERIFIED: package.json:8-9] |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| ROLE-01 | Login válido emite cookie; credenciales malas → 401 genérico; usuario inactivo → 401 | unit/integración | `uv run --directory backend pytest -x -q tests/test_auth.py` | ❌ Wave 0 |
| ROLE-01 | Matriz rol × endpoint (200/403 por familia: tablero, decidir, ejecutar, cerrar, /admin/*) | unit/parametrizada | `uv run --directory backend pytest -x -q tests/test_roles_matriz.py` | ❌ Wave 0 |
| ROLE-01 | `GET /api/auth/me` sirve nombre+rol; logout borra la sesión (2ª llamada → 401) | integración | mismo archivo | ❌ Wave 0 |
| ROLE-02 | Operación registra ejecución en caso propio → 200; en caso ajeno → 403 | integración | `uv run --directory backend pytest -x -q tests/test_roles_matriz.py::test_propiedad_casos` | ❌ Wave 0 |
| ROLE-02 | "Mis casos" lista solo ejecuciones de su Persona | unit | mismo archivo | ❌ Wave 0 |
| ROLE-03 | Descarga de evidencia / exportación INSERTA fila en `bitacora_descarga`; visualización de video NO | integración | `uv run --directory backend pytest -x -q tests/test_bitacora.py` | ❌ Wave 0 |
| ROLE-03 | `/media/{ruta}` sin sesión → 401; con sesión → 200 y el archivo queda dentro de la raíz estática (path traversal → 404) | integración | mismo archivo | ❌ Wave 0 |
| ROLE-03 | La contraseña NUNCA se guarda en claro (columna hash, no recuperable); aviso Ley 1581 en login y documentos | unit | tests/test_auth.py + test_exportacion.py | ❌ Wave 0 |
| EXPORT-01 | Ficha PDF: bytes inician con `%PDF`, contiene intersección/PET/estado | unit | `uv run --directory backend pytest -x -q tests/test_exportacion.py` | ❌ Wave 0 |
| EXPORT-02 | Informe Excel respeta rango desde/hasta (D-13) y columnas qué/quién/cuándo/estado | unit (relee con openpyxl) | mismo archivo | ❌ Wave 0 |
| EXPORT-03 | Comparativo PDF con conteos por banda + PET mínimo (datos de `ServicioComparativos`) | unit | mismo archivo | ❌ Wave 0 |
| EXPORT-04 | Excel crudo: 1 archivo, 3 hojas con los nombres esperadas (D-14); PET como número | unit | mismo archivo | ❌ Wave 0 |
| EXPORT-0x | Escalonado D-02: consulta NO puede excel crudo (403); operación → 403 en todos; admin → 200 | parametrizada | tests/test_roles_matriz.py | ❌ Wave 0 |
| UI (D-05..D-08) | Menú por rol, chip de identidad, login con estados, modal de usuarios, 4 fichas | component | `npm --prefix frontend test -- --run` | ❌ Wave 0 |

### Sampling Rate
- **Per task commit:** `uv run --directory backend pytest -x -q` + `npm --prefix frontend test -- --run`
- **Per wave merge:** `npm run test` (suite completa)
- **Phase gate:** suite completa verde antes de `/gsd-verify-work`

### Wave 0 Gaps
- [ ] `backend/tests/test_auth.py` — login/logout/me + hash + DUMMY_HASH (ROLE-01)
- [ ] `backend/tests/test_roles_matriz.py` — matriz parametrizada rol × endpoint + propiedad de casos (ROLE-01/02, D-02)
- [ ] `backend/tests/test_bitacora.py` — bitácora + `/media` autenticado (ROLE-03, D-10)
- [ ] `backend/tests/test_exportacion.py` — los 4 documentos + marca simulados + rango libre (EXPORT-01..04)
- [ ] `frontend/src/test/` — Login, menú por rol, Exportar, modal Usuarios (sketches 010–013)
- [ ] Instalar dependencias: `uv add --directory backend "pwdlib[argon2]" openpyxl reportlab`
- (El conftest existente con SQLite temporal y override de sesión se reutiliza tal cual [VERIFIED: backend/tests/conftest.py].)

## Security Domain

> `security_enforcement: true`, `security_asvs_level: 1` (.planning/config.json). ASVS L1 verificado contra el stack de la fase.

### Applicable ASVS Categories
| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | yes | pwdlib argon2id; mensajes genéricos + DUMMY_HASH (anti-enumeración); bloqueo temporal de intentos fallidos en memoria (A7); política mínima ≥ 8 (A6); restablecimiento solo por admin (D-06) |
| V3 Session Management | yes | Cookie httpOnly SameSite=Lax; token opaco rotado en cada login; expiración deslizante 30 min (D-07); logout y desactivación revocan filas; `secure=True` como nota de despliegue (D-09) |
| V4 Access Control | yes | `require_rol(...)` en cada router + propiedad de caso server-side (operación); IDOR: verificar `persona_id` del usuario en "Mis casos"/evidencias; admin hereda todo |
| V5 Input Validation | yes | Pydantic v2 en toda la frontera (patrón existente); `desde <= hasta` en exportaciones; whitelist de roles en schema (patrón D-08) |
| V6 Cryptography | yes | Nunca hand-roll: pwdlib para hash, `secrets` para tokens; nada de cifrado propio |

### Known Threat Patterns for FastAPI + SQLite + SPA same-origin
| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Enumeración de usuarios en login | Information Disclosure | DUMMY_HASH + mensaje único + tiempo constante |
| Fuerza bruta sobre login | DoS / Spoofing | Contador en memoria de intentos fallidos por usuario con espera (A7); proporcional al piloto |
| Path traversal al servir `/media` | Elevation/Evasion | Resolver y verificar `is_relative_to(raiz_static)` — patrón CR-01 ya aplicado al catch-all [VERIFIED: backend/app/main.py:127-133] |
| IDOR en evidencias/"Mis casos" | Tampering/Spoofing | Chequeo server-side de propiedad (`persona_id` del usuario) — el front no decide |
| Fijación de sesión | Spoofing | Token nuevo por login; cookie httpOnly (el JS no la lee) |
| CSRF en acciones de estado | Tampering | SameSite=Lax + endpoints JSON (no form GET); riesgo residual aceptable para el piloto — nota |
| Inyección SQL | Tampering | SQLAlchemy parametrizado (patrón existente del proyecto) |
| Filtración de datos personales en documentos | Information Disclosure | Bitácora (D-10), nota Ley 1581 en documentos (D-11), escalonado de exportación (D-02) |

## Sources

### Primary (HIGH confidence)
- fastapi.tiangolo.com/advanced/security/oauth2-scopes/ y /tutorial/security/first-steps/ — patrón oficial actual: `pwdlib` `PasswordHash.recommended()`, DUMMY_HASH anti-enumeración, `Security`/dependencias [VERIFIED: fetch 2026-11-25]
- Código del repo leído esta sesión: `backend/app/main.py`, `backend/app/db.py`, `backend/app/config.py`, `backend/app/models/persona.py`, `backend/app/models/decision.py`, `backend/app/models/ejecucion.py`, `backend/app/routers/admin_ingesta.py`, `backend/app/services/comparativos.py`, `backend/tests/conftest.py`, `frontend/src/api/cliente.ts`, `frontend/src/App.tsx`, `frontend/src/components/Layout.tsx`, `frontend/vite.config.ts`, `backend/pyproject.toml`, `frontend/package.json`, `package.json` [VERIFIED con rutas citadas arriba]
- Resolución PyPI 2026-11-25 (uv dry-run): pwdlib==0.4.2, argon2-cffi==25.1.0, bcrypt==5.0.0, openpyxl==3.1.5, reportlab==5.1.2 (+pillow 13.0.0), itsdangerous==2.2.0 [VERIFIED]

### Secondary (MEDIUM confidence)
- `.github/skills/sketch-findings-movial/` — sketches 010 (login), 011 (vistas por rol), 012 (admin usuarios), 013 (exportación) y design system: decisiones de UI validadas con la usuaria (obligatorias para esta fase)
- `docs/adr/0002-admin-sin-autenticacion-brecha-transitoria.md` — alcance del cierre exigido en Fase 5

### Tertiary (LOW confidence)
- Comparativa passlib vs pwdlib / weasyprint en Windows / señales de descargas y antigüedad de paquetes — conocimiento de entrenamiento, marcado [ASSUMED] donde aplica

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — versiones resueltas contra PyPI hoy y patrón pwdlib citado de los docs oficiales de FastAPI
- Architecture (sesión/matriz/media): HIGH — construida sobre archivos del repo leídos esta sesión; los valores nuevos de rol son discretion [ASSUMED]
- Pitfalls: HIGH para los del repo (verificados en código); MEDIUM para los de librerías (passlib/weasyprint, ASSUMED)
- Exportación (plantillas): MEDIUM — librerías verificadas, estructura interna de plantillas es propuesta (discretion)

**Research date:** 2026-11-25
**Valid until:** ~2026-12-25 (librerías estables; pwdlib/reportlab/openpyxl no cambian API a corto plazo)
