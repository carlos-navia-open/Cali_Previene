# Phase 5: Roles, seguridad y exportación - Context

**Gathered:** 2026-11-24
**Status:** Ready for planning

<domain>
## Phase Boundary

Cerrar la brecha transitoria de ADR-0002: autenticación con usuarios y los 4 roles (consulta, decisión, operación, administración) con vistas diferenciadas y pantalla de login; salvaguardas de Ley 1581 de 2012 proporcionales al piloto (hash de contraseñas, bitácora de descargas de evidencia, avisos de tratamiento de datos); panel de administración completo en /admin (usuarios, catálogo de recomendaciones/causas, ingesta, parámetros de bandas); y los 4 documentos de exportación (ficha PDF del caso, informe de decisiones en Excel, comparativo antes/después en PDF, Excel crudo de 3 hojas). Requisitos: ROLE-01..03, EXPORT-01..04.

NO incluye: flujo de recuperación de contraseña autoservicio por correo (sin SMTP en el piloto), HTTPS/política formal de retención (notas de despliegue y definición institucional posterior), CRUD del catálogo de intersecciones/actores (solo recomendaciones/causas según D-13 de Fase 3), notificaciones (V2-03), ni cambios al flujo de decisión/ejecución ya construido — solo el control de acceso sobre él.

</domain>

<decisions>
## Implementation Decisions

### Mapa de permisos por rol
- **D-01:** El rol operación **ve todo el tablero (solo lectura) y además tiene una vista "Mis casos"**; solo puede registrar evidencia en sus casos asignados. El resto del flujo (decidir, cerrar, administrar) le queda bloqueado. Palabra de la usuaria: "prefiero la 3 para que haya transversalidad de la información y en caso de que un funcionario no esté, otros puedan ver qué había pendiente".
- **D-02:** **Exportación escalonada por rol:** consulta → ficha PDF de un caso; decisión → ficha + informe de decisiones + comparativo PDF; administración → todo, incluido el Excel crudo; operación → nada.
- **D-03:** **Todos los roles ven el video** del evento en el detalle — es parte de la explicación del caso, coherente con la transversalidad de la información.
- **D-04:** El rol administración gestiona **todo lo que hoy es /admin más usuarios**: usuarios, catálogo de recomendaciones/causas (CRUD, D-13 de Fase 3), ingesta de datos y parámetros de bandas. La pantalla /admin se convierte en el panel de administración protegido.

### Cuentas de usuario
- **D-05:** **El rol administración crea y edita usuarios desde la UI** (nombre, usuario, contraseña, rol). Sin dependencia de correo corporativo ni TI externo — adecuado para el piloto con pocos usuarios.
- **D-06:** **Contraseña olvidada = el admin la reinicia**: asigna una contraseña temporal desde la pantalla de usuarios. Sin flujo autoservicio por email (no hay infraestructura SMTP en el piloto).
- **D-07:** **Sesión: botón "Cerrar sesión" visible + expiración automática por inactividad (~30 min)**, por los equipos compartidos de la Secretaría: si alguien se olvida de cerrar, la sesión muere sola.
- **D-08:** **Un rol por usuario** — simple de entender y de auditar: el rol define todo lo que el usuario puede hacer. — **Reversibility:** costly — el modelo de usuarios y todos los chequeos de permisos asumen un rol único; moverlo a varios roles por usuario toca esquema, asignación y cada verificación de acceso.

### Salvaguardas Ley 1581 de 2012 (ROLE-03)
- **D-09:** **Nivel de seguridad: básico + bitácora** (resuelve el [POR CONFIRMAR] del proyecto): contraseñas con hash, acceso por roles, sesión con expiración y bitácora de accesos. HTTPS queda como nota de despliegue para el servidor donde lo publique ENRUTA (configuración, no código). Con datos simulados y clips demo el riesgo real es bajo; las salvaguardas preparan la app para los videos reales.
- **D-10:** **La bitácora registra solo descargas/exportaciones de evidencia** (usuario, acción, fecha-hora), no cada visualización del video en pantalla. Consultable para el rol administración como auditoría.
- **D-11:** **Aviso breve en el login + nota en los documentos que contienen datos de personas** ("Datos protegidos por Ley 1581 de 2012 — uso institucional"). Sin textos legales formales todavía: se definen con la Secretaría después.

### Documentos de exportación
- **D-12:** El **informe de decisiones (EXPORT-02) sale solo en Excel** — el comité lo proyecta desde la hoja de cálculo y el análisis libre queda cubierto por el Excel crudo. Contenido por requisito: qué, quién, cuándo, estado.
- **D-13:** El **periodo del informe es un rango de fechas libre** (selector propio en la exportación, ej. feb–oct completo para el comité) — no atado al mes del tablero.
- **D-14:** El **Excel crudo (EXPORT-04) tiene 3 hojas en un solo archivo**: eventos crudos (PET, intersección, actores, fecha), decisiones con su ejecución y estado, y catálogos (intersecciones, causas, recomendaciones). El Observatorio cruza lo que quiera.
- **D-15:** **Todos los documentos exportados llevan la marca "DATOS SIMULADOS"** mientras la fuente sea simulada — honestidad institucional también fuera de la aplicación (consistente con D-12 de Fase 2).

### the agent's Discretion
- Mecánica técnica de sesión y auth (cookies vs tokens, librerías), algoritmo de hash y política de contraseñas.
- Librerías de generación PDF/Excel y estructura interna de las plantillas (encabezado institucional sobrio según el design system).
- Endpoints, DTOs y modelo de usuarios/roles — patrones de Fases 1–4.
- Bootstrap del primer usuario administración (seed/primera ejecución) y detalle de la vista "Mis casos" (columnas, orden) siguiendo los patrones de tablas existentes.
- Dónde viven los botones de exportación en la interfaz (detalle del evento, seguimiento, panel de administración) según el design system.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Alcance y dominio
- `.planning/REQUIREMENTS.md` — requisitos ROLE-01..03 y EXPORT-01..04 (esta fase); trazabilidad completa.
- `Idea/Context/ALCANCE_PANEL_DECISION.md` — documento maestro del producto (roles, exportación para comités, preguntas abiertas).

### Decisiones institucionales
- `docs/adr/0002-admin-sin-autenticacion-brecha-transitoria.md` — la brecha transitoria que esta fase CIERRA; define qué se prometió para Fase 5.
- Ley 1581 de 2012 (habeas data) — marco legal de las salvaguardas D-09..D-11; no está en el repo, citar como dominio en documentación.

### Contexto de fases previas (decisiones heredadas)
- `.planning/phases/04-ejecuci-n-seguimiento-y-comparativo-antes-despu-s/04-CONTEXT.md` — D-16/D-17 (parámetros de bandas editables en /admin, alcance global), D-06 (separación de funciones ejecutar/cerrar), D-03 (evidencias como archivos en estáticos), D-12..D-14 (comparativo: contenido que exporta el PDF).
- `.planning/phases/03-flujo-del-usuario-video-recomendaciones-y-decisi-n/03-CONTEXT.md` — D-13 (CRUD del catálogo = esta fase con rol administración), D-09 (catálogo de personas/ejecutores: base del modelo de usuarios).
- `.planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-CONTEXT.md` — D-15 (catálogos como tablas propias), D-23 (archivos por referencia en estáticos).

### Diseño y operación
- `.github/skills/sketch-findings-movial/SKILL.md` — design system validado (paleta, tipografías, pills, ayudas) OBLIGATORIO para login, vistas por rol y botones de exportación.
- `docs/manuales/administracion.md` — manual de administración que debe actualizarse con usuarios, roles y exportación.
- `docs/manuales/consulta.md` — manual de consulta a actualizar con login y documentos.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `backend/app/routers/admin_ingesta.py` + `frontend/src/pages/Admin.tsx` — la pantalla /admin actual donde se ancla el panel de administración protegido (D-04).
- Modelo `Persona` (Fase 3, catálogo de ejecutores/decisores) — base conceptual para la tabla de usuarios con rol.
- `backend/app/services/comparativos.py` — datos del comparativo que exporta el PDF (D-14 de Fase 4: conteos por banda + PET mínimo).
- Servicios de decisiones/seguimiento — fuente del informe de decisiones en Excel (D-12).
- `backend/static/evidencias/` — archivos de evidencia cuya descarga debe quedar en la bitácora (D-10).
- `frontend/src/api/cliente.ts` — cliente fetch tipado donde centralizar el manejo de 401/redirección al login.
- `frontend/src/components/Layout.tsx` — navegación donde entra el usuario activo y el botón "Cerrar sesión" (D-07).

### Established Patterns
- SQLAlchemy parametrizado + Pydantic v2 en toda la frontera; routers por dominio con prefijo `/api`.
- React + Bootstrap 5 + design system propio (sketch-findings); navegación por cliente con `react-router-dom`.
- Literales en español centralizados; lenguaje no técnico.
- Archivos servidos como estáticos con ruta en BD (patrón video_url / evidencias).

### Integration Points
- Dependencia de autorización FastAPI (`require_rol(...)`) aplicada a los routers existentes — el backend es quien hace cumplir los permisos (D-01..D-04).
- El frontend consulta el usuario activo al cargar y ajusta navegación y acciones visibles; las preferencias en localStorage (fijar, filtros) pasan a convivir con la identidad por usuario.
- Los botones de exportación llaman a nuevos endpoints que generan los documentos con la marca de datos simulados (D-15) y registran la descarga en la bitácora cuando aplica (D-10).
- La pantalla /admin gana la sección de usuarios (D-05) y el CRUD del catálogo de recomendaciones/causas (D-13 de Fase 3).

</code_context>

<specifics>
## Specific Ideas

- **Transversalidad de la información:** aunque las acciones están restringidas por rol, la información se ve transversal — si un funcionario falta, otros ven qué había pendiente (D-01).
- **El Excel crudo es del Observatorio:** 3 hojas para cruzar eventos, decisiones y catálogos libremente (D-14).
- **Honestidad exportada:** la marca de datos simulados acompaña a los documentos, no solo a la pantalla (D-15).
- **Proporcionalidad:** seguridad básica + bitácora de descargas alcanza para el piloto; producción formal (HTTPS, retención, textos legales) viene después con la Secretaría (D-09/D-11).

</specifics>
