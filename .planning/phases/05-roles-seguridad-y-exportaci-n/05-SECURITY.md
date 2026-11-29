---
phase: "05"
slug: "roles-seguridad-y-exportaci-n"
status: verified
# threats_open = count of OPEN threats at or above workflow.security_block_on severity (the blocking gate)
threats_open: 0
asvs_level: 1
created: "2026-11-29"
---

# Phase 05 — Security

> Per-phase security contract: threat register, accepted risks, and audit trail.

---

## Trust Boundaries

| Boundary | Description | Data Crossing |
|----------|-------------|---------------|
| Navegador → API | Toda request /api/* pasa de anónima a autenticada: la cookie de sesión y el rol declarado se validan server-side (nunca se confía en el cliente) | Eventos, decisiones, ejecuciones, usuarios |
| Navegador → /media | Los clips y evidencias (personas en espacio público, Ley 1581) cruzan esta frontera: exige sesión antes de resolver la ruta | Video de personas (habeas data, Ley 1581) |
| URL directa → SPA | El guardián de rutas del front es cosmética; la frontera real es la dependencia require_rol en cada endpoint | Vista de secciones por rol |
| Administrador → cuentas y catálogo | Quien administra usuarios/catálogo puede crear accesos o cambiar sugerencias: el poder se limita (no se auto-desactiva, no borra, no lee hashes, guard de referencias) | Credenciales, recomendaciones del catálogo |
| API → documento descargado | El documento sale del perímetro de la aplicación: marca DATOS SIMULADOS, nota Ley 1581, escalonado por rol (D-02) y fila en bitácora (D-10) son el control de salida | Datos de personas en PDF/Excel |
| Cadena de suministro → dependencias | Instalación de paquetes (uv/pip) auditada contra registro y fuente autorizada antes de instalarse | Código de terceros |

---

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
|-----------|----------|-----------|----------|-------------|------------|--------|
| T-5-01 | Information Disclosure | GET /media/{ruta} (clips y evidencias de personas) | critical | mitigate | `usuario_actual` antes de resolver la ruta; sin sesión → 401 (implementado en 05-02, `routers/media.py`) | closed |
| T-5-02 | Information Disclosure | POST /api/auth/login | medium | mitigate | DUMMY_HASH + mensaje único "Usuario o contraseña incorrectos" + verificación pwdlib en tiempo constante — anti-enumeración (`app/auth.py`) | closed |
| T-5-03 | Spoofing | Cookie de sesión | high | mitigate | Token opaco `secrets.token_urlsafe(32)` rotado en cada login, cookie httpOnly SameSite=Lax, tabla `sesion` revocable (logout/desactivación borran filas) | closed |
| T-5-04 | Elevation of Privilege | Routers sin dependencia de rol | high | mitigate | `require_rol` en TODOS los routers + matriz parametrizada rol × familia en `tests/test_roles_matriz.py` | closed |
| T-5-05 | Tampering | POST ejecución por rol operación | high | mitigate | Guard server-side CasoNoPropio: `Decision.responsable_id == usuario.persona_id`, 403 en caso ajeno (`routers/ejecucion.py`) | closed |
| T-5-06 | Spoofing | Expiración de sesión | medium | mitigate | Ventana deslizante server-side: `ultima_actividad` evaluada en cada request, fila borrada al vencer (`app/auth.py`) | closed |
| T-5-07 | DoS | Fuerza bruta sobre login | low | accept | Riesgo aceptado — ver Accepted Risks Log | closed |
| T-5-08 | Information Disclosure | Respuestas de la API con usuarios | high | mitigate | DTOs Pydantic sin `password_hash` — la contraseña jamás sale de la API; test afirma la ausencia del campo (`schemas/usuarios.py`) | closed |
| T-5-09 | Information Disclosure | GET /media/{ruta} anónimo | critical | mitigate | `usuario_actual` antes de resolver la ruta; sin sesión → 401 (`routers/media.py`, cierra la mitad abierta de ROLE-03) | closed |
| T-5-10 | Elevation/Evasion | Resolución de rutas en /media | high | mitigate | Guard CR-01: `resolve()` + `is_relative_to` contra la raíz estática — path traversal → 404; test lo afirma | closed |
| T-5-11 | Repudiation | Descarga de evidencias sin rastro | high | mitigate | BitacoraDescarga en cada descarga de evidencias/ (usuario, acción, fecha-hora); consulta paginada solo administración (`routers/media.py`, `admin_bitacora.py`) | closed |
| T-5-12 | Elevation of Privilege | CRUD de usuarios | high | mitigate | `dependencies=[require_rol("administracion")]` a nivel de router + tests de 403 por rol (`routers/admin_usuarios.py`) | closed |
| T-5-13 | Information Disclosure | Exposición de password_hash | high | mitigate | DTOs de listado/detalle sin el campo; test afirma su ausencia en TODAS las respuestas (`schemas/usuarios.py`) | closed |
| T-5-14 | DoS | Administrador se desactiva a sí mismo | low | mitigate | 409 "No puede desactivar su propia cuenta" — el seed garantiza al menos un admin activo (`routers/admin_usuarios.py`) | closed |
| T-5-15 | Elevation of Privilege | UI como único control percibido | medium | mitigate | La matriz server-side de 05-01 es el control real; los tests de UX afirman solo secciones visibles y los de 05-01 la autorización — ambos pasan | closed |
| T-5-16 | Information Disclosure | "Mis casos" mostrando casos ajenos | medium | mitigate | El filtro lo impone el backend (`require_rol("operacion")` + WHERE por persona_id); el front nunca envía el filtro (`routers/seguimiento.py`) | closed |
| T-5-17 | Information Disclosure | Documentos con datos de personas fuera de la app | high | mitigate | Marca DATOS SIMULADOS (D-15) + nota Ley 1581 (D-11) + escalonado D-02 + fila en bitácora por exportación (D-10) (`routers/exportaciones.py`) | closed |
| T-5-18 | Elevation of Privilege | Endpoints de exportación | high | mitigate | `require_rol` por documento según D-02 + tests parametrizados rol × documento (`routers/exportaciones.py`) | closed |
| T-5-19 | Tampering | Datos manipulados en el Excel crudo del Observatorio | medium | mitigate | PET como float crudo en celda numérica (`pet_segundos` sale de la BD, el front no calcula); test releyendo el archivo | closed |
| T-5-20 | Information Disclosure | Rango del informe más amplio del autorizado | low | accept | Riesgo aceptado — ver Accepted Risks Log | closed |
| T-5-21 | Elevation of Privilege | Mutaciones del catálogo | high | mitigate | `dependencies=[require_rol("administracion")]` a nivel de router + tests de 403 por rol (`routers/admin_catalogos.py`) | closed |
| T-5-22 | Tampering | Borrado de ítems referenciados por decisiones | medium | mitigate | Guard de referencias → 409 con mensaje en español; las decisiones conservan su recomendación histórica (`routers/admin_catalogos.py`) | closed |
| T-5-23 | Tampering | Entrada de texto sin acotar en el catálogo | low | mitigate | DTOs con `Field(max_length)` espejando las columnas `String(n)` del modelo — 422 en excesos (`schemas/catalogos.py`) | closed |
| T-5-24 | DoS | Temporizador de inactividad del cliente | low | accept | Riesgo aceptado — ver Accepted Risks Log | closed |
| T-5-SC | Tampering | Instalación de paquetes (uv/pip) | high | mitigate | Package Legitimacy Audit en 05-RESEARCH (verificado 2026-11-25): pwdlib, argon2-cffi, openpyxl, reportlab, secrets — todos Approved, ningún [SUS]/[SLOP] | closed |

*Status: open · closed · open — below high threshold (non-blocking)*
*Severity: critical > high > medium > low — only open threats at or above workflow.security_block_on count toward threats_open*
*Disposition: mitigate (implementation required) · accept (documented risk) · transfer (third-party)*

---

## Accepted Risks Log

| Risk ID | Threat Ref | Rationale | Accepted By | Date |
|---------|------------|-----------|-------------|------|
| AR-5-01 | T-5-07 | Contador en memoria de intentos fallidos sería proporcional (A7), pero el piloto tiene pocos usuarios y datos simulados; se revisa al pasar a datos reales | Melissa (decisión de plan 05-01) | 2026-11-25 |
| AR-5-02 | T-5-20 | El rango es libre por diseño (D-13); el rol que puede exportar el informe ya puede ver esas decisiones en pantalla — riesgo residual aceptado | Melissa (decisión de plan 05-04) | 2026-11-25 |
| AR-5-03 | T-5-24 | Un cliente alterado que omita el aviso solo se perjudica a sí mismo: la sesión muere igual por la ventana deslizante server-side de 05-01 (T-5-06) | Melissa (decisión de plan 05-06) | 2026-11-25 |

*Accepted risks do not resurface in future audit runs.*

---

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|------------|---------------|--------|------|--------|
| 2026-11-29 | 25 | 25 | 0 | GitHub Copilot (gsd-secure-phase, verificación L1 grep-depth) |

---

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [x] `threats_open: 0` confirmed
- [x] `status: verified` set in frontmatter

**Approval:** verified 2026-11-29
