---
phase: 05-roles-seguridad-y-exportaci-n
plan: 05
subsystem: admin
tags: [crud, catalogo, sketch-012, trazabilidad, d-04]

# Dependency graph
requires:
  - phase: 05-01
    provides: require_rol a nivel de router (patrón admin_usuarios.py), matriz D-04
  - phase: 05-02
    provides: patrón tabla densa + modal del sketch 012 (ModalUsuario, ConfirmacionAccion), clases CSS cp-rol-tag/cp-accion-peligro
  - phase: 05-04
    provides: solapa resuelta de main.py/cliente.ts/index.css (F-2 de REVIEWS.md)
provides:
  - Router /api/admin/catalogo (causas + recomendaciones) con require_rol("administracion") a nivel de router — 403 para los otros 3 roles (T-5-21)
  - Guard de referencias: causa con recomendaciones → 409; recomendación referenciada por Decision → 409 con mensaje en español (T-5-22) — la trazabilidad de las decisiones queda intacta
  - GET /api/admin/catalogo/recomendaciones[?causa_probable_id=] — listado plano para la tabla de /admin
  - Sección "Catálogo de recomendaciones" en /admin: la tarjeta 📋 tiene destino (sketch 012 — tabla densa + filtro por causa + chips de causas + modales)
  - ModalCatalogo.tsx (patrón ModalUsuario: aria-labelledby, foco WR-03, causa deshabilitada en edición — no se reasigna)
  - cliente.ts: listarRecomendacionesAdmin/crearCausa/editarCausa/eliminarCausa/crearRecomendacion/editarRecomendacion/eliminarRecomendacion + DatosRecomendacion/RecomendacionAdmin
affects: [verify-work-5]

# Actuals (#2632)
actuals:
  tokens: 90000
  tasks: 2
  commits: 0

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Guard de referencias con EXISTS sobre decision.recomendacion_id: el borrado rompe-trazabilidad se rechaza con 409 y mensaje operable — mismo espíritu que usuarios sin borrado (D-05)"
    - "Edición sin reasignación de FK: RecomendacionEditaDTO SIN causa_probable_id — la causa de una recomendación existente no cambia (se crea una nueva); el modal llega deshabilitado en edición"
    - "Modal con datos controlados: ModalCatalogo recibe datos (no lee BD) y el envío arma DatosRecomendacion desde FormData — en edición la causa no viaja"
    - "Navegación de secciones en /admin: tarjeta → sección con botón '← Volver al panel' (mismo patrón de usuarios del sketch 012)"
    - "Field(max_length) espeja String(n) del modelo: 422 operable antes de tocar BD (T-5-23)"

key-files:
  created:
    - backend/app/routers/admin_catalogos.py
    - backend/app/schemas/catalogos.py
    - backend/tests/test_catalogos_crud.py
    - frontend/src/components/ModalCatalogo.tsx
    - frontend/src/components/ModalCatalogo.test.tsx
  modified:
    - backend/app/main.py
    - backend/app/models/recomendacion.py (docstring: CRUD de Fase 5 — decisión derogada D-13)
    - frontend/src/pages/Admin.tsx
    - frontend/src/pages/Admin.test.tsx
    - frontend/src/api/cliente.ts

# Verification
verification:
  backend: "uv run --directory backend pytest tests -q → 212 passed (10 nuevos de test_catalogos_crud.py)"
  frontend: "npx vitest run → 131 passed (5 de ModalCatalogo + 4 de catálogo en Admin); npx tsc --noEmit limpio; npm run build verde"

# Deviations
deviations:
  - "Se añadió GET /api/admin/catalogo/recomendaciones (no estaba en el artefacto listado del plan): la tabla densa necesita un listado plano con el nombre de la causa (C-2) — el catálogo vivo por detalle de evento no alcanza para la tabla"
  - "La excepción de dominio CatalogoEnUso(LookupError) del plan se materializó como HTTPException directa (409) en el router: el patrón vigente de ejecucion.py es try/except directo y una excepción con exception_handler de router no se registra en FastAPI"

## Resumen

Plan 05 (último de la Fase 5): **CRUD del catálogo de recomendaciones/causas**
que completa D-04 a alcance completo (D-13 de Fase 3).

**Task 1 — Backend:** router `/api/admin/catalogo` con
`require_rol("administracion")` a nivel de router: causas (POST/PUT/DELETE,
duplicada → 409) y recomendaciones (GET listado plano/POST/PUT/DELETE, causa
inexistente → 404). Guard de referencias con EXISTS: causa con recomendaciones
y recomendación usada por una Decision → 409 con mensaje en español — la
memoria de decisión no se rompe. Field(max_length) espeja String(n) → 422.
Los GET públicos de catalogos.py no cambian: una recomendación creada aparece
en el detalle del evento con su causa (REC-01). 10 tests nuevos; suite
completa **212 passed**.

**Task 2 — Frontend:** la tarjeta 📋 "Catálogo de recomendaciones" del panel
abre la sección con el patrón sketch 012: filtro por causa ("Todas las
causas"), tabla densa (Recomendación con descripción de una línea · Causa como
tag · Tipo · Responsable · Plazo · acciones), empty state operable, bloque
compacto de causas como chips con editar/eliminar, eliminación con
ConfirmacionAccion cuyo copy advierte el 409, y ModalCatalogo (patrón
ModalUsuario: foco WR-03, causa deshabilitada en edición, título y descripción
obligatorios, checkbox de apoyo externo). 9 tests nuevos; suite completa
**131 passed**, tsc limpio, build verde.
