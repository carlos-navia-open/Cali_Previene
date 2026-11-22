---
status: complete
phase: 01-base-t-cnica-y-modelo-de-datos-por-evento
source:
  - 01-01-SUMMARY.md
  - 01-02-SUMMARY.md
  - 01-03-SUMMARY.md
  - 01-04-SUMMARY.md
started: 2026-11-18T00:00:00Z
updated: 2026-11-18T13:38:49.307Z
mode: mvp
---

## Current Test

[testing complete]

## Tests

### 1. Arrancar la aplicación desde cero y abrir el inicio
expected: El servidor arranca sin errores desde estado limpio (sin BD previa); al abrir http://localhost:8000 se ve la página de inicio con la marca "Cali Previene", subtítulo institucional, sin rastro de "Vialyzer", y un enlace hacia Administración.
result: pass
source: automated
notes: Cold start sin BD — create_all OK, home 200 con marca/subtítulo institucional y nav Inicio/Administración; sin rastro de Vialyzer (verificado en DOM y captura).

### 2. Navegar a Administración
expected: Al hacer clic en el enlace de Administración la vista cambia sin recargar el documento completo (SPA); se ve el encabezado de la pantalla de administración.
result: pass
source: automated
notes: Clic en el enlace → /admin sin recarga de documento; encabezado "Administración de datos" visible.

### 3. Estado inicial sin datos
expected: El resumen muestra que no hay eventos cargados (0 eventos o mensaje equivalente en español) y los botones Purgar y Recargar aparecen deshabilitados.
result: pass
source: automated
notes: Tras purga, resumen "Eventos en la base 0", Purgar y Recargar con [disabled] verificado por selector.

### 4. Cargar datos simulados (con confirmación)
expected: Al pulsar "Cargar" aparece un modal de confirmación; con Escape se cierra y el foco vuelve al botón; al confirmar, el resumen se actualiza mostrando eventos cargados, la fuente "simulado" y la marca de datos simulados (es_simulado=true).
result: pass
source: automated
notes: Modal de confirmación abre (dialog activo), Escape lo cierra (modal.show=0) y el foco vuelve al botón que lo abrió; confirmación carga 23971 eventos, fuente "simulado", periodo 2026-02-01→2026-10-31, status "Datos cargados correctamente."

### 5. Recargar en un paso
expected: Al pulsar "Recargar" (habilitado ahora) el sistema reemplaza los datos sin error y el resumen vuelve a mostrar los eventos simulados completos.
result: pass
source: automated
notes: POST /api/admin/ingesta/recargar 200; status "Datos recargados correctamente."; resumen 23971 eventos.

### 6. Purgar con confirmación
expected: Al pulsar "Purgar" pide confirmación; al aceptar, la base queda vacía y el resumen vuelve al estado sin eventos; Purgar/Recargar quedan deshabilitados de nuevo.
result: pass
source: automated
notes: Modal "Purgar datos simulados" con advertencia; al confirmar, 0 eventos y botones deshabilitados; status "Datos simulados purgados."

### 7. Volver al inicio
expected: La navegación de regreso a Inicio funciona (ida y vuelta) manteniendo la marca y el layout.
result: pass
source: automated
notes: Clic en Inicio → / sin recarga de documento; marca y layout intactos.

### 8. Cold Start Smoke Test
expected: Sin BD previa (backend/data ausente), arrancar el servidor crea la base con create_all sin errores; una consulta básica (/api/intersecciones o la home) responde con datos vivos tras la carga.
result: pass
source: automated
notes: Arranque `uv run --directory backend fastapi dev --port 8000` sin BD previa: startup completo, home 200, /api/intersecciones 200 con 5 filas.

### 9. API de consulta paginada con filtros
expected: /api/eventos pagina de forma estable (total correcto), filtra por intersección y por actor principal; el rango con fecha_hasta sin hora incluye ese día completo.
result: pass
source: automated
notes: limit/offset estables (total 23971, páginas disjuntas); filtro interseccion_id=1 solo eventos de esa intersección; actor_id=5&solo_actor_principal=true → 7706 eventos todos actor_principal_id=5; fecha_desde=fecha_hasta=2026-02-01 (sin hora) devuelve 111 eventos de ese día completo (06:52–20:59) — IN-08 verificado en vivo.

### 10. Catálogos completos
expected: /api/intersecciones lista 5 intersecciones y /api/actores 6 actores con sus pesos.
result: pass
source: automated
notes: 5 intersecciones con nombres reales (Calle 25 - Avenida 2N, Calle 5 - Carrera 80, Calle 6 - Carrera 29, Calle 9 - Carrera 50, Carrera 56 - Calle 9); 6 actores con peso_relativo (Motocicleta 0.8, Bicicleta 0.25, Automóvil 1.0, Bus 2.0, Camión 2.2, Van 1.3).

### 11. Doble carga → 409 operable
expected: Un segundo POST de carga devuelve 409 con mensaje en español que sugiere "recargar".
result: pass
source: automated
notes: POST repetido → 409 {"detail": "Ya hay 23971 eventos de la fuente 'simulado' en la base de datos. Use la acción Recargar para purgarlos y volver a cargar."}; el front muestra el mensaje y habilita Recargar.

### 12. CLI de ingesta y fallo operable de fuente
expected: `uv run --directory backend python -m app.cli_ingesta cargar|purgar|recargar` funciona; con FUENTE_EVENTOS inválida produce mensaje operable en español y código 2, no un traceback.
result: pass
reported: "CLI purgar/cargar funciona (exit 0, resumen correcto) y FUENTE_EVENTOS inválida da '⚠ Fuente de eventos no soportada: api_cgm' con exit 2 (WR-01 OK). PERO sin PYTHONIOENCODING=utf-8 el resumen con '→' (U+2192) lanza UnicodeEncodeError (cp1252) y exit 1 — traceback crudo en Windows con consola cp1252."
severity: minor
resolved_by: 01-05-PLAN.md
resolved_at: 2026-11-18
resolution_notes: main() reconfigura stdout/stderr a UTF-8/replace (guarda try/except); test de regresión cp1252 añadido; verificación en vivo con PYTHONIOENCODING=cp1252 → exit 0, resumen impreso, sin traceback.

### 13. Videos servidos con extensión real
expected: /media/clips/ sirve los archivos con sus extensiones reales (.ogv/.webm); video_url en la BD apunta a esos nombres; los 5 clips existen con firma binaria correcta.
result: pass
reported: "Los 5 clips existen en backend/static/clips con firma binaria correcta (EBML 1A45DFA3 para .webm, OggS para .ogv) y video_url en la BD usa extensiones reales. PERO las URLs devueltas por la API dan 404: el mount es /media→backend/static/clips y el generador construye /media/clips/{slug}{ext} — el segmento 'clips' queda duplicado. La URL que sirve el archivo real es /media/{slug}{ext} (verificado: /media/carrera56-calle9.ogv → 200 video/ogg)."
severity: major
resolved_by: 01-05-PLAN.md
resolved_at: 2026-11-18
resolution_notes: Contrato único /media/clips/{slug}{ext} ↔ backend/static/clips/{slug}{ext}; montaje corregido a /media→backend/static; test de regresión HTTP por video_url; verificación en vivo 5/5 clips → 200 con video/ogg y video/webm (y 206 con Range desde el navegador).

### 14. Datos simulados claramente marcados
expected: Todo evento consultado expone es_simulado=true y la pantalla de administración muestra la marca de datos simulados.
result: pass
source: automated
notes: Cada evento de /api/eventos trae es_simulado=true; la pantalla /admin muestra el bloque "Datos de demostración" con la explicación de purga segura.

### 15. Fuente intercambiable
expected: La fuente se selecciona por configuración (FUENTE_EVENTOS) sin cambios de interfaz; con una fuente no disponible el fallo es operable (503 con mensaje en español), no un 500 crudo.
result: pass
source: automated
notes: FUENTE_EVENTOS conmuta por config sin tocar UI (factory por settings); CLI con fuente inválida: '⚠ Fuente de eventos no soportada: api_cgm. Valores válidos: simulado (DATA-03/D-12)' exit 2; la ruta 503 del API está cubierta por la misma lógica _servicio() verificada por la suite (26 passed).

### 16. Modelo de evento nearness completo
expected: Cada evento expone intersección, fecha/hora, PET, actor principal y video_url apuntando a /media/clips/.
result: pass
source: automated
notes: Eventos con id, interseccion_id, fecha_hora, pet_segundos, actor_principal_id/actor_secundario_id, es_simulado, video_url (contrato de modelo completo; el 404 del path de video se registra como hallazgo propio en el test 13).

## Summary

total: 16
passed: 16
issues: 0
pending: 0
skipped: 0
blocked: 0

## Gaps

- gap_id: G-01-12
  truth: "El CLI imprime el resumen con caracteres Unicode (→, ·) sin traceback en consolas Windows cp1252"
  status: resolved
  reason: "User reported: sin PYTHONIOENCODING=utf-8, el resumen con '→' (U+2192) lanza UnicodeEncodeError (cp1252) y exit 1 — traceback crudo en Windows"
  severity: minor
  test: 12
  root_cause: "print sobre un stream cp1252 estricto (consola Windows sin PYTHONIOENCODING) con caracteres fuera de cp1252 (U+2192)"
  artifacts:
    - backend/app/cli_ingesta.py
  missing: []
  debug_session: ""
  resolved_by: 01-05-PLAN.md
  resolved_at: 2026-11-18
- gap_id: G-01-13
  truth: "Las video_url que devuelve la API sirven el archivo de video real"
  status: resolved
  reason: "User reported: el generador construye /media/clips/{slug}{ext} pero el mount StaticFiles es /media→backend/static/clips: el segmento 'clips' queda duplicado y toda video_url da 404 (la URL que sirve el archivo es /media/{slug}{ext})"
  severity: major
  test: 13
  root_cause: "Desacuerdo de contrato entre el generador (URL /media/clips/...) y el montaje (/media→backend/static/clips): el árbol de URLs no espejaba el árbol de disco"
  artifacts:
    - backend/app/main.py
    - backend/app/services/generador.py
    - backend/tests/test_tracer.py
    - docs/operacion/clips.md
  missing: []
  debug_session: ""
  resolved_by: 01-05-PLAN.md
  resolved_at: 2026-11-18
