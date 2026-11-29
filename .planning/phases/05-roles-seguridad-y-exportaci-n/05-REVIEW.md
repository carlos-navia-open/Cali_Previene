---
phase: 05-roles-seguridad-y-exportaci-n
depth: standard
files_reviewed: 69
status: issues_found
findings:
  critical: 0
  warning: 4
  info: 12
  total: 16
reviewed_at: 2026-11-29
reviewer: gsd-code-reviewer (inline, orchestrator)
scope_source: SUMMARY.md (05-01..05-06 key-files created+modified)
verification_baseline: "backend 212 passed · frontend 131 passed · tsc --noEmit limpio (re-ejecutado durante la revisión)"
---

# Code Review — Fase 05: Roles, seguridad y exportación

Revisión a profundidad `standard` de los 69 archivos del alcance de la fase
(SUMMARY.md de los planes 05-01 a 05-06, sin `--files`). Los cambios de la fase
están íntegramente en el working tree (sin commits), así que la revisión se hizo
sobre el contenido actual de los archivos, con `git diff` de apoyo para los
routers modificados.

**Veredicto: sin hallazgos críticos.** La frontera de seguridad quedó bien
construida: `require_rol` cableado en TODOS los routers (verificado por la matriz
parametrizada de `test_roles_matriz.py`), guard de path traversal en `/media`
(resolve + is_relative_to, con pruebas de la variante encoded `%2e%2e`),
anti-enumeración con DUMMY_HASH, rotación de token en cada login, expiración
deslizante server-side, `password_hash` ausente de todos los DTO (probado), guard
de propiedad `CasoNoPropio` ANTES de la validación de contenido, y guards 409 que
preservan la trazabilidad del catálogo. ADR-0002 quedó cerrado con evidencia.

Los 4 hallazgos Warning son de experiencia de usuario, riesgo operativo y
rendimiento — ninguno abre brecha de seguridad.

---

## Warnings

### WR-1: Ruta duplicada `/ejecucion/:decisionId` en App.tsx — el guard por rol de la segunda es código muerto

- **Archivo:** `frontend/src/App.tsx` (dos bloques `<Route path="/ejecucion/:decisionId">`)
- **Evidencia:** la ruta se declara DOS veces: la primera (~línea 67) con
  `<RutaProtegida>` SIN prop `roles`, y la segunda (~línea 103) con
  `roles={["operacion", "administracion"]}`. React Router resuelve el empate por
  orden de declaración: gana la PRIMERA, así que la restricción por rol nunca se
  evalúa.
- **Impacto:** un usuario `consulta` o `decision` que navegue directo a
  `/ejecucion/123` ve la página de registro de ejecución en vez de ser redirigido
  a su aterrizaje con el toast «Esa sección no está disponible para tu rol.»
  (contrato sketch 011 «lo prohibido ni aparece»). NO es brecha de seguridad: el
  backend rechaza el POST con 403 (`require_rol("operacion", "administracion")`
  en `routers/ejecucion.py`) y el guard de propiedad bloquea a operación en casos
  ajenos. Es una violación del contrato de UX y la prop `roles` es código muerto.
- **Por qué no lo atraparon los tests:** `Seguimiento.test.tsx` y `MisCasos.test.tsx`
  ejercitan la navegación como `operacion`/`decision`; ningún test monta
  `/ejecucion/:id` a través de `App` con rol `consulta`.
- **Sugerencia:** eliminar la PRIMERA declaración (la sin `roles`) y conservar la
  restringida. Añadir un test que monte `/ejecucion/1` con `rol: "consulta"` y
  afirme la redirección al aterrizaje.

### WR-2: `editar_usuario` permite al admin cambiar su propio rol — bloqueo operativo con un solo administrador

- **Archivo:** `backend/app/routers/admin_usuarios.py` (`editar_usuario`)
- **Evidencia:** `desactivar_usuario` bloquea el auto-desactivo con 409
  («No puede desactivar su propia cuenta.»), pero `editar_usuario` no tiene guard
  equivalente: el admin puede enviarse a sí mismo `rol: "consulta"`.
- **Impacto:** si hay un único administrador (el seed garantiza exactamente uno al
  arrancar), el cambio de rol propio deja el sistema sin administrador — la
  gestión de usuarios/catálogo/parámetros queda inaccesible y la recuperación
  exige tocar la BD. Es el mismo riesgo que T-5-14 ya decidió prevenir por la vía
  del desactivo.
- **Sugerencia:** en `editar_usuario`, responder 409 cuando
  `usuario_id == admin.id and cuerpo.rol != "administracion"` (inyectar
  `admin: Usuario = Depends(usuario_actual)` como ya hace `desactivar_usuario`).

### WR-3: El selector de la ficha PDF se trunca a los primeros 1000 eventos del catálogo (~24k cargados)

- **Archivos:** `frontend/src/pages/Exportar.tsx` (`cargarEventosParaSelector` →
  `listarEventos({ limit: 1000 })`), `frontend/src/api/cliente.ts` (`listarEventos`)
- **Evidencia:** el dataset de demostración carga ~23.971 eventos (ver
  `Admin.test.tsx`); la página `/exportar` pide `limit: 1000` sin paginación, sin
  búsqueda y sin aviso de truncamiento.
- **Impacto:** los eventos que no caen en la primera página del listado cronológico
  no son seleccionables para la ficha PDF — la ficha (EXPORT-01) queda
  inalcanzable para la gran mayoría del catálogo aunque el backend la serviría
  sin problema (`/api/exportaciones/ficha/{id}` no tiene límite).
- **Sugerencia:** mínimo viable — aviso visible cuando `respuesta.total > eventos.length`
  («Mostrando los primeros 1000 eventos de N»). Mejora posterior — búsqueda por
  intersección/fecha o selector que consuma `/api/prioridades` paginado.

### WR-4: `usuario_actual` escribe en la BD en CADA request autenticado (amplificación de escritura en SQLite)

- **Archivo:** `backend/app/auth.py` (`usuario_actual`)
- **Evidencia:** la ventana deslizante hace `sesion.ultima_actividad = ahora` +
  `session.commit()` en todos los requests con sesión válida, incluidos los GET
  de solo lectura. Con SQLite eso es una transacción de escritura por request
  (bloqueo de archivo, churn de WAL si se habilita) que además compite con la
  `cerradura_ingesta` de las operaciones de escritura reales.
- **Impacto:** tolerable al escala del piloto (pocas sesiones concurrentes), pero
  es el primer cuello de botella bajo carga y multiplica las oportunidades de
  `database is locked`.
- **Sugerencia:** throttle barato — solo escribir si la marca previa tiene más de
  N segundos (p. ej. 60): `if ahora - sesion.ultima_actividad > timedelta(seconds=60):
  sesion.ultima_actividad = ahora; session.commit()`. La ventana de 30 min sigue
  siendo correcta con un error de ±1 min.

---

## Info

### IN-1: Cookie de sesión sin `secure=True` — recordar en el despliegue

- **Archivos:** `backend/app/auth.py` (`NOMBRE_COOKIE`), `backend/app/routers/auth.py` (`set_cookie`)
- La omisión es decisión documentada (nota de despliegue D-09; ADR-0002 ya exige
  HTTPS en producción). Pendiente operativa: al desplegar tras HTTPS, activar
  `secure=True` (idealmente como campo de `Settings`, p. ej. `cookies_seguras: bool`).

### IN-2: Sin rate limiting ni bloqueo por intentos en `POST /api/auth/login`

- Argon2id encarece el brute-force por intento y el piloto corre local, pero no
  hay ningún freno a nivel de endpoint. Suficiente para el piloto; anotar como
  hardening futuro (p. ej. delay incremental o bloqueo temporal por usuario).

### IN-3: Las sesiones vencidas de usuarios que no vuelven nunca se purgan

- `usuario_actual` borra la fila solo cuando ESE usuario regresa. Las filas de
  sesiones abandonadas se acumulan indefinidamente (tabla `sesion`). Volumen
  ínfimo en el piloto; una limpieza oportunista en el lifespan (borrar
  `ultima_actividad < ahora - 30 min`) lo cierra.

### IN-4: `exportacion_xlsx.py` — `__import__("datetime").timedelta(days=1)` en línea y helper `io_bytes()` definido después de usarse

- `generar_informe` usa `__import__("datetime").timedelta` porque `datetime` está
  re-importado como clase desde el módulo; y `io_bytes()` se define tras
  `generar_informe` aunque él la llama. Funciona, pero es opaco. Limpiar:
  `from datetime import date, datetime, timedelta` y `from io import BytesIO` al
  tope del módulo.

### IN-5: `exportaciones.py` — anotaciones `usuario: object` que luego usan `usuario.id`, y diccionario de la ficha duplicado

- Todos los endpoints tipan el usuario como `object` y luego acceden `usuario.id`
  (mypy lo marcaría); donde se usa el id la anotación honesta es `Usuario`. Además
  `descargar_ficha` duplica ~15 claves del dict entre la rama `vigente` y la rama
  sin decisión — extraer la base común (`_datos_evento(evento, ...)`) y solo
  añadir las claves de decisión en la rama correspondiente.

### IN-6: `admin_catalogos.py` — `require_rol("administracion")` redundante por endpoint sobre el guard a nivel de router

- El router ya declara `dependencies=[Depends(require_rol("administracion"))]`;
  cada endpoint repite `usuario: object = Depends(require_rol("administracion"))`.
  Inofensivo (doble verificación), pero ruidoso: basta `usuario_actual` si se
  quiere el usuario, o nada si no se usa.

### IN-7: Alta de usuarios — get-or-create de Persona sensible a mayúsculas y mapeo de rol catálogo

- `crear_usuario` busca la Persona por `nombre` exacto: «ana perez» y «Ana Perez»
  crean dos personas. Y el mapeo `rol="ejecucion" if cuerpo.rol == "operacion" else "decision"`
  deja a un usuario de ACCESO `consulta` con Persona de catálogo «decision» —
  inocuo hoy (los guards usan `Usuario.rol`), pero puede confundir en el catálogo
  de personas. Considerar normalización (casefold) o al menos documentarlo.

### IN-8: `descargarDocumento` usa `fetch` directo y se salta el manejo central de 401

- Las descargas de `/api/exportaciones/*` no pasan por `pedir()`: un 401 (sesión
  muerta justo al descargar) muestra el toast «Error 401» en /exportar sin
  redirigir a /login. Inconsistencia menor con el manejo central de 401
  (D-07/Pitfall 2); usar `pedir()` o invocar el manejador en el `!respuesta.ok`.

### IN-9: `MisCasos` — `conteos.cerrados` siempre 0

- El endpoint `mis-casos` reusa `SeguimientoListaDTO`, cuyo contrato incluye
  `conteos.cerrados`; al filtrar solo estados vivos, el contador es estructuralmente
  0. Documentado implícitamente por el tipo compartido; si la vista no lo pinta,
  vale la nota para no buscar un bug que no existe.

### IN-10: El copy «2 minutos» de AvisoInactividad está desacoplado de las constantes 28/30

- `SesionContexto.tsx` define `MINUTOS_AVISO = 28` / `MINUTOS_CIERRE = 30`; el texto
  del modal («Tu sesión se cerrará por inactividad en 2 minutos») está duro en
  `AvisoInactividad.tsx`. Si alguien ajusta la mecánica, el copy miente. Extraer
  la diferencia (30-28) o el texto a una constante compartida.

### IN-11: La contraseña sembrada del admin no tiene mecanismo de cambio forzado

- `seed_usuarios` + `ADMIN_CONTRASENA_INICIAL` con fallback hardcodeado
  («CaliPreviene2026»): el manual exige cambiarla en el primer ingreso, pero nada
  la fuerza (no hay flag `debe_cambiar` ni expiración). Para un producto
  institucional, considerar en una fase futura un flag de cambio obligatorio o
  bloquear el login con la contraseña sembrada tras N días.

### IN-12: `Exportar.tsx` calcula «hasta» con fecha UTC (`toISOString`)

- `hoyISO = new Date().toISOString().slice(0,10)` da la fecha UTC: para Colombia
  (UTC-5), entre 19:00 y 24:00 locales el valor es el día SIGUIENTE. Solo afecta
  el valor por defecto del informe (editable por la usuaria); usar la fecha local
  (`new Date().toLocaleDateString("en-CA")` o armado manual) si se quiere exactitud.

---

## Lo que quedó bien (para el registro)

- **`auth.py`**: DUMMY_HASH anti-enumeración, rotación de token por login
  (anti-fijación), expiración deslizante y revocación de sesiones de cuentas
  desactivadas — los cuatro con prueba dedicada en `test_auth.py`.
- **`routers/media.py`**: guard CR-01 correcto (`resolve()` + `is_relative_to`)
  y `test_media_path_traversal_404` cubre la variante encoded real (uvicorn
  unquotea `%2e%2e`), no solo la normalizada por el cliente.
- **`test_roles_matriz.py`**: matriz rol × familia parametrizada con login real
  por cookie — el patrón correcto para que un cambio futuro de `require_rol`
  rompa tests en vez de abrir huecos.
- **`services/ejecucion.py`**: el guard `CasoNoPropio` corre ANTES de cualquier
  validación de contenido (no filtra existencia por respuesta diferencial).
- **`admin_catalogos.py`**: guards 409 por referencia (causa con recomendaciones,
  recomendación con decisiones) — la trazabilidad de la memoria de decisión queda
  intacta, con pruebas.
- **`schemas/usuarios.py` / DTOs**: `password_hash` jamás viaja — probado en
  crear/listar/me.
- **Manuales + ADR-0002**: coherentes con lo implementado (28/30, contraseña
  temporal por entrega personal, cierre del ADR con evidencia de tests).
