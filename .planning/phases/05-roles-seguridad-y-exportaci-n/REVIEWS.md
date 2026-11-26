# Phase 5 Plan Reviews — Roles, seguridad y exportación

**Reviewed:** 2026-11-25
**Reviewer:** GitHub Copilot (GLM) — revisión inline a solicitud del usuario (`realiza la revisión tú`), en lugar de CLIs externos
**Plans reviewed:** 05-01, 05-02, 05-03, 05-04, 05-05, 05-06 (6 planes · 5 waves)
**Fuentes de verificación:** `05-CONTEXT.md`, `05-RESEARCH.md`, `05-UI-SPEC.md`, `05-PATTERNS.md`, ROADMAP (sección Phase 5), REQUIREMENTS (ROLE-01..03, EXPORT-01..04), y el código real: `backend/app/main.py`, `backend/app/models/{decision,persona,recomendacion}.py`, `backend/app/routers/catalogos.py`, `backend/app/services/comparativos.py`, `backend/tests/conftest.py`, `frontend/vite.config.ts`.

## Veredicto global

**APPROVED WITH CHANGES** — Los planes son ejecutables y están bien anclados al código real (el mount `/media` en `main.py:90`, `Decision.responsable_id` en `decision.py:73`, los 6 campos REC-02 ya presentes en `RecomendacionCatalogo`, fixtures `cliente`/`sesion_prueba`/`evidencias_tmp` en conftest, proxy `/media` en Vite — todo verificado y correcto). Se requieren ajustes puntuales a los archivos de plan: 1 hallazgo HIGH (incoherencia de must_haves en 05-01), 3 MEDIUM y varios LOW. No hace falta replanificar.

| # | Severidad | Plan | Hallazgo | Acción sugerida |
|---|-----------|------|----------|-----------------|
| F-1 | **HIGH** | 05-01 | `must_haves.truths` y `success_criteria` afirman «Sin sesión, GET /media/{ruta} responde 401», pero NINGÚN task de 05-01 toca `/media`: `backend/app/routers/media.py` y el reemplazo del mount llegan en 05-02. Además el threat T-5-01 dice «Task 1 base» sin que Task 1 haga nada al respecto. Un verificador de plan (o el ejecutor) buscará esa verdad en 05-01 y fallará, o improvisará fuera de alcance. | Quitar esa verdad y la línea de `/media` de los `success_criteria` de 05-01 (05-02 ya la cubre con su propia verdad «Descargar una evidencia sin sesión devuelve 401»), o bien añadir a 05-01 Task 1 el reemplazo mínimo del mount. Alinear la disposición de T-5-01. |
| F-2 | **MEDIUM** | 05-05 | `depends_on: ["05-01", "05-02"]` NO incluye 05-04, pero solapa archivos con él (`backend/app/main.py`, `frontend/src/api/cliente.ts`, `frontend/src/index.css`). El ROADMAP lo resuelve por waves (W5 tras W4), pero un ejecutor que paralelice por `depends_on` podría correr 05-04 y 05-05 a la vez → conflictos de edición en `main.py` (dos `include_router`) y `cliente.ts`. | Añadir `"05-04"` a `depends_on` de 05-05 (y a su `context` el 05-04-SUMMARY si aplica). |
| F-3 | **MEDIUM** | 05-04 | El endpoint declarado `GET /api/exportaciones/comparativo?interseccion_id=` (opcional, «Todas») choca con `ServicioComparativos.comparativo(interseccion_id: int)` — parámetro OBLIGATORIO — y con el key_link «consume ServicioComparativos.comparativo() SIN modificarlo». El plan no dice cómo se materializa «Todas». | Especificar en Task 1: con «Todas» el router itera las intersecciones intervenidas llamando `comparativo()` por cada una y agrega la lista para `comparativo_pdf(datos)` (el PDF ya es «por intersección»). Sin modificar el servicio. |
| F-4 | **MEDIUM** | 05-01 / 05-03 | Solapamiento de RutaProtegida: 05-01 Task 1 ya describe la lógica completa «prop opcional roles → Navigate al aterrizaje del rol + toast», y 05-03 Task 1 la repite («añadir la redirección al aterrizaje con toast»). Además 05-03 dice «primer uso de Toast en el proyecto» cuando 05-01 ya introduce Toast en Login («¿Olvidó su contraseña?»). Riesgo de doble implementación o de que 05-01 deje a medias el mecanismo. | Dejar en 05-01 solo el guard básico (Spinner cargando + Navigate a /login con `state.from`) y mover la lógica roles/aterrizaje/toast a 05-03; o documentar explícitamente que 05-03 AMPLÍA lo sembrado en 05-01. Corregir «primer uso de Toast». |
| F-5 | LOW | 05-02 | Task 2 contiene una frase autocorregida sin limpiar: «NO cierra sus sesiones activas en el piloto... sí las cierra: borrar las filas Sesion». La intención final es clara (borrar sesiones al restablecer/desactivar), pero un ejecutor literal puede quedarse con la primera mitad. | Dejar una sola afirmación: restablecer y desactivar borran las filas `Sesion` del usuario. |
| F-6 | LOW | 05-02 / 05-03 / 05-04 | Enlace muerto entre waves: tras 05-02 la tarjeta 📄 del panel enlaza a `/exportar`, que no existe hasta 05-04; el placeholder solo lo prevé 05-03 (W3). Entre 05-02 (W2) y 05-03 queda un enlace roto. | Mover la creación del placeholder `/exportar` («Sección disponible en breve») a 05-02 Task 3, o hacer que la tarjeta 📄 quede deshabilitada hasta 05-04. |
| F-7 | LOW | 05-03 (spec) | El menú de Consulta (UI-SPEC línea 186) omite «Comparativos», pero la transversalidad D-01 (línea 310) dice que las vistas de lectura «incl. Comparativos» se muestran a todos, y la matriz backend da GET comparativos a cualquier rol autenticado. Los planes siguen el contrato bloqueado del sketch — coherente — pero la tensión es real. | Sin cambio en planes. Anotar como pregunta para la usuaria al verificar (UAT): ¿Consulta ve Comparativos en el menú? |
| F-8 | LOW | 05-04 | Task 3 lee ADR-0002 pero no lo actualiza; la fase CIERRA la brecha que el ADR documenta. | Añadir a Task 3: nota de cierre en `docs/adr/0002-...md` (estado: cerrada en Fase 5). |
| F-9 | INFO | 05-01 | `admin_contrasena_inicial: str = "CaliPreviene2026"` por defecto en código — credencial conocida en el repo. Proporcional para piloto con datos simulados (D-09 básico) y el manual exige el cambio; T-5-07 (fuerza bruta) está aceptado explícitamente. | Aceptado. Recordar en el despliegue real: cambiarla y valorar rate-limit al pasar a datos reales. |
| F-10 | INFO | 05-01 | CSRF: auth por cookie sin token CSRF. `SameSite=Lax` + mutaciones solo en POST/PUT/DELETE cubre el piloto same-origin. | Aceptado; revisar con HTTPS/datos reales. |

## Fortalezas detectadas (mantener)

- **Matriz server-side verificada en profundidad:** tests parametrizados rol × familia de endpoint (Pitfall 9) + guard de propiedad `CasoNoPropio` — el control real vive en el backend y el front se asume cosmético (T-5-15). Coherencia total entre la matriz de 05-01 Task 2 y las condicionales de UI de 05-03.
- **Anti-enumeración bien hecho:** `DUMMY_HASH` + mensaje único 401, token opaco rotado por login (`secrets.token_urlsafe(32)`), sesiones revocables en BD, expiración deslizante server-side con el front como mera cortesía (05-06 prohíbe que el cliente decida).
- **Decisiones del planner bien justificadas y documentadas:** el filtro de `mis-casos` sobre `Decision.responsable_id` con estados pendientes (corrige a RESEARCH con razonamiento explícito), la reconciliación de la Ficha 4 contra la tabla Copywriting desactualizada, y la derogación del docstring «sin CRUD en la UI» de `recomendacion.py` (verificado: el docstring actual sí lo dice).
- **Guard de referencias en el catálogo (05-05):** 409 con mensaje operable en vez de borrado que rompe trazabilidad — consistente con la prohibición de borrar usuarios.
- **PET como float en Excel (prohibición explícita de texto con coma)** y marca «DATOS SIMULADOS · PILOTO» + nota Ley 1581 en los documentos que corresponden (comparativo SIN nota — agregado sin datos personales: correcto).
- **Cobertura de requisitos completa:** ROLE-01 (05-01/02/03), ROLE-02 (05-01 guard + 05-03 Mis casos), ROLE-03 (05-01/02/04), EXPORT-01..04 (05-04). Los 6 campos REC-02 exigidos a la recomendación nueva ya existen en el modelo — sin migración.
- **Proxies y contratos verificados contra el código real:** el mount `/media` a reemplazar existe (`main.py:90`), el proxy de Vite ya cubre `/media` (dev same-origin, cookie automática), `conftest.py` tiene las fixtures que los planes reutilizan.

## Cobertura por plan

| Plan | Wave | Veredicto | Observaciones |
|------|------|-----------|---------------|
| 05-01 | 1 | Con cambios | F-1 (HIGH): verdad de `/media` no entregable por sus tasks. F-4 (solapamiento RutaProtegida). Resto sólido; Task 1 es grande (18 archivos) — el estimate `confidence: low` es honesto. |
| 05-02 | 2 | Con cambios menores | F-5 (frase autocorregida), F-6 (placeholder /exportar). Bitácora D-10 bien acotada (solo evidencias/, nunca clips ni visualización). |
| 05-03 | 3 | Aprobado | F-4 y F-7. Tabla SECCIONES_POR_ROL fiel a UI-SPEC 186; aterrizajes correctos; 403 jamás redirige (solo 401). |
| 05-04 | 4 | Con cambios | F-3 (comparativo «Todas»), F-8 (ADR-0002). Escalonado D-02 parametrizado y bitácora en cada exportación: correcto. |
| 05-05 | 5 | Con cambios | F-2 (depends_on). Guard de referencias y causa no reasignable: bien razonado. |
| 05-06 | 2 | Aprobado | Aislado de 05-02 sin solape de archivos; el reloj autoritativo server-side está protegido por prohibición explícita. |

## Recomendación de siguiente paso

Aplicar F-1..F-6 como ediciones puntuales a los PLAN.md (puede ser vía `/gsd-plan-phase 5 --reviews` o edición directa) y ejecutar. F-7..F-10 no bloquean.
