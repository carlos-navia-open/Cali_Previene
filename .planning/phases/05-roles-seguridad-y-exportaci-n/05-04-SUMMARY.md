---
phase: 05-roles-seguridad-y-exportaci-n
plan: 04
subsystem: export
tags: [reportlab, openpyxl, exportaciones, bitacora, sketch-013, ley-1581]

# Dependency graph
requires:
  - phase: 05-01
    provides: require_rol, ROLES_USUARIO, matriz de permisos (D-02), usuario_actual
  - phase: 05-02
    provides: patrón de bitácora (BitacoraService + /api/admin/bitacora) y media con sesión
  - phase: 05-03
    provides: Layout con menú por rol (enlace "Exportar" ya visible por rol)
provides:
  - Router backend /api/exportaciones (ficha PDF, informe Excel, comparativo PDF, crudo Excel) con require_rol por documento (D-02) y bitácora en cada descarga
  - Servicios exportacion_pdf.py (reportlab platypus, marca DATOS SIMULADOS, pageCompression=0) y exportacion_xlsx.py (3 hojas fijas Eventos/Decisiones/Catalogos)
  - Página /exportar real (sketch 013): 4 fichas con visibilidad por rol, estado por ficha, banner D-15, bitácora al pie solo administración
  - cliente.ts: descargarDocumento (fetch+blob+Content-Disposition) + descargarFicha/Informe/Comparativo/Crudo + listarEventos/EventoLista
  - Manuales actualizados (administracion.md, consulta.md, README.md) + ADR-0002 CERRADO
affects: [05-05, verify-work-5]

# Actuals (#2632)
actuals:
  tokens: 120000
  tasks: 3
  commits: 0

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Descarga de documentos: descargarDocumento(url, nombreDefecto) centraliza fetch+blob+<a download> con parseo de Content-Disposition — cada exportación es una línea"
    - "PDF con reportlab platypus: pageCompression=0 para que los tests afirmen texto extraíble; None → '—' en tabla clave-valor; marca de simulados como párrafo de encabezado"
    - "Excel crudo con 3 hojas fijas (Eventos/Decisiones/Catalogos): PET como float crudo (no texto formateado) para que el crudo sea cruzable"
    - "Estado por ficha (EstadoFicha por documento, no global): Generando… solo bloquea su tarjeta; toasts compartidos con data-testid=toast-exportar"
    - "Nombre de intersección resuelto en cliente: el listado de eventos trae interseccion_id (C-2 solo cubre el detalle) — mapa id→nombre desde obtenerIntersecciones()"

key-files:
  created:
    - backend/app/routers/exportaciones.py
    - backend/app/services/exportacion_pdf.py
    - backend/app/services/exportacion_xlsx.py
    - backend/tests/test_exportacion.py
    - frontend/src/pages/Exportar.tsx
    - frontend/src/pages/Exportar.test.tsx
  modified:
    - frontend/src/api/cliente.ts
    - frontend/src/App.tsx
    - frontend/src/index.css
    - docs/manuales/administracion.md
    - docs/manuales/consulta.md
    - docs/manuales/README.md
    - docs/adr/0002-admin-sin-autenticacion-brecha-transitoria.md

# Verification
verification:
  backend: "uv run --directory backend pytest tests -q → 202 passed (12 nuevos de test_exportacion.py)"
  frontend: "npx vitest run → 122 passed (7 nuevos de Exportar.test.tsx); npx tsc --noEmit limpio; npm run build verde"
  docs: "asserts de contenido: ADMIN_CONTRASENA_INICIAL/Ley 1581/nunca se borran en administracion.md; 28/30 minutos y contraseña temporal en consulta.md; Fase 5 en README; CERRADA en ADR-0002"

# Deviations
deviations:
  - "El comparativo con 'Todas' pasa datos_agregados con clave 'secciones' que comparativo_pdf no renderiza (produce '—' silencioso): no cubierto por tests, se documenta para verify-work"
  - "El placeholder ExportarPlaceholder (hallazgo F-6 del plan 05-03) se reemplazó por la página real dentro de este plan, como estaba previsto"
---

## Resumen

Plan 04 de la Fase 5: **exportación de documentos escalonada por rol** (D-02)
con bitácora de descargas (D-10) y marca de simulados (D-15).

**Task 1 — Backend:** router `/api/exportaciones` con 4 endpoints, cada uno
con `require_rol` según la matriz (ficha: consulta+; informe y comparativo:
decisión+; crudo: administración) y registro en bitácora. PDFs con reportlab
(marca «DATOS SIMULADOS · PILOTO» + nota Ley 1581), Excel con openpyxl
(informe filtrable por fechas + crudo de 3 hojas). 12 tests nuevos; suite
completa 202 passed.

**Task 2 — Frontend:** página `/exportar` real (sketch 013) reemplaza el
placeholder: cuadrícula de 4 fichas con icono/formato/descripción, visibilidad
por rol (lo prohibido ni aparece), estado independiente por ficha
(Generando… → éxito/error con toasts), selector de ficha con
`EV-{id} · {intersección}` (nombre resuelto del catálogo), banner D-15 y
bitácora al pie solo administración. `descargarDocumento` en cliente.ts
centraliza blob+descarga. 7 tests nuevos; suite completa 122 passed, tsc
limpio, build verde. Estilos cp-fichas-grid/cp-ficha/d-icono/d-formato/
cp-banner-simulados añadidos a index.css.

**Task 3 — Manuales:** administracion.md gana primer ingreso
(ADMIN_CONTRASENA_INICIAL + cambio obligatorio), gestión de usuarios
(crear/editar/desactivar — nunca borrar —, contraseña temporal entregada en
mano, D-05/D-06), matriz de permisos en lenguaje llano, bitácora (Ley 1581 de
2012) y tabla de los 4 documentos. consulta.md gana «Ingresar al sistema»
(usuario institucional, contraseña olvidada → temporal del admin), cierre de
sesión y expiración 28/30 minutos (D-07) y exportación por rol. README.md
indexa las novedades. **ADR-0002 marcado CERRADO** con nota de cierre
(hallazgo F-8): la brecha sin autenticación quedó cerrada por la Fase 5.
