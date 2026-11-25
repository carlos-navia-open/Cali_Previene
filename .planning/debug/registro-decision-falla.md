---
status: complete
trigger: "Bloqueante del Test 1 de la UAT de Fase 3: al pulsar 'Registrar decisión' el formulario muestra 'No se pudo registrar la decisión. Compruebe su conexión e inténtelo de nuevo.' y la decisión nunca se registra. root_cause vacío en 03-UAT.md — único gap sin diagnosticar."
created: 2026-11-24T21:00:00-05:00
updated: 2026-11-24T21:10:00-05:00
---

## Current Focus

bug_class: "Híbrida — (a) Bohrbug determinista en el front: el catch de registrar()/anular() enmascaraba el detail operable del backend detrás del mensaje genérico de conexión (por eso el gap quedó sin diagnosticar); (b) el fallo puntual de la UAT NO fue reproducible: el POST con el payload exacto del formulario responde 201 en vivo — el disparador más probable fue ambiental (backend saturado/reiniciándose durante el arranque en frío del test 13, con la consulta lenta de 11,6 s)."
hypothesis: "CONFIRMADA la parte diagnosable: Evento.tsx tragaba ErrorApi (estado + detail) en el catch; cualquier 4xx/5xx se mostraba como 'Compruebe su conexión'. El contrato front↔backend es correcto (201 verificado en vivo; 422 con detail operable verificado)."
test: "Reproducción en vivo contra el backend corriendo (fetch desde la página abierta de la app): POST válido → 201; POST con responsable inexistente → 422 con detail 'El responsable de ejecución no existe en el catálogo de personas.'; suite frontend completa 90/90."
expecting: "hecho — ver Evidence"
next_action: "Sesión cerrada: fix aplicado (observabilidad del error) y verificado. Re-verificación humana del test 1 queda para la usuaria (el evento 9387 quedó SIN decisión, igual que antes del debug)."

reasoning_checkpoint:
  hypothesis: "El POST del formulario falla por un desajuste de contrato front↔backend (payload inválido → 422 enmascarado)"
  confirming_evidence:
    - "POST /api/eventos/9387/decisiones con el payload EXACTO que construye el formulario (estado en_curso, causa_id 5, recomendacion_id 11, responsables del catálogo) → 201 con DecisionDTO completo (en vivo, desde la página de la app vía el proxy de Vite)"
    - "POST inválido (responsable_id 999) → 422 con detail operable en español — el backend SÍ explica el motivo; el front lo ocultaba"
    - "FormularioDecision.tsx ya valida en cliente los nombres que no matchean el catálogo (WR-05) y exige responsable/contenido antes de enviar"
    - "Evento.tsx registrar()/anular(): catch sin captura del error → setErrorRegistro con mensaje fijo de conexión para TODOS los fallos"
  falsification_test: "Si el contrato estuviera roto, el POST en vivo habría respondido 4xx/500 con el payload válido — respondió 201"
  fix_rationale: "No se puede arreglar un fallo que ya no ocurre, pero sí el defecto que lo hizo indiagnosticable: mostrar el detail del backend (mensajes operables ya servidos en español) y reservar el mensaje de conexión para fallos de red reales (ErrorApi.estado === 0)"
  blind_spots: "El disparador ambiental del fallo en la UAT (backend caído/saturado en el arranque en frío del test 13) es una hipótesis plausible, no verificable retroactivamente; si vuelve a ocurrir, ahora el mensaje dirá la causa real"
  candidate_causes:
    - "code: catch-all en Evento.tsx que reemplaza ErrorApi.detail por el mensaje de conexión (defecto confirmado y corregido)"
    - "environment: backend saturado/reiniciándose durante la UAT (test 13: servicio de 11,6 s tras la carga demo) — causa probable del fallo puntual, no reproducible"
  and_gate: "El fallo reportado requería (a) que el POST fallara por cualquier motivo y (b) que el front ocultara la causa — (b) era un defecto de código permanente; (a) fue puntual"

## Symptoms

expected: Pulsar 'Registrar decisión' muestra 'Decisión registrada ✓', regresa automáticamente al tablero y la fila del evento muestra el chip con resumen · v1.
actual: "Error 'No se pudo registrar la decisión. Compruebe su conexión e inténtelo de nuevo.' — el registro no se completa y el usuario no puede seguir."
errors: "Mensaje genérico del front (catch-all de fetch); sin diagnóstico del backend. root_cause vacío en 03-UAT.md (test 1)."
reproduction: "Abrir la pantalla dedicada /evento/:id de un evento sin decisión (p. ej. EV-2026-9387, Calle 25 - Avenida 2N), completar el formulario de decisión (causa, recomendación o texto libre, responsables) y pulsar 'Registrar decisión'."
started: "Detectado en la UAT humana de la Fase 3 (2026-11-24). Primera vez que la usuaria intenta registrar una decisión desde su entorno."

## Context

- Frontend React/Vite sirviéndose en http://localhost:5173 (sesión abierta); backend FastAPI corriendo en terminal (uv). Reproducible en vivo.
- Sospechosos habituales: frontend/src/components/FormularioDecision.tsx (payload), frontend/src/api/cliente.ts (POST /api/eventos/{id}/decisiones), frontend/src/pages/Evento.tsx (manejo de error), backend/app/routers/decisiones.py, backend/app/services/decisiones.py, backend/app/schemas/decisiones.py (422 de validación de personas/regla exclusiva recomendacion_id|texto_final).
- Posible causa candidata a verificar primero: el DTO del backend exige responsables existentes y regla exclusiva; si el payload del front no calza (p. ej. ids como string vs int, o campos de más/menos), el backend responde 422 y el front lo enmascara como error de conexión.
- Referencia: .planning/phases/03-flujo-del-usuario-video-recomendaciones-y-decisi-n/03-UAT.md (test 1, gaps blocker).

## Resolution

root_cause: "Doble: (1) DEFECTO DE CÓDIGO CONFIRMADO — Evento.tsx (registrar y anular) reemplazaba cualquier error por 'No se pudo registrar la decisión. Compruebe su conexión…', ocultando el detail operable del backend (422/409/500 ya llegan en español): por eso el gap de UAT quedó sin causa raíz. (2) EL FALLO PUNTUAL NO ES REPRODUCIBLE — el POST con el payload exacto del formulario responde 201 en vivo hoy; el disparador más probable fue el backend saturado/reiniciándose durante el arranque en frío de la UAT (test 13, servicio de 11,6 s)."
fix: "frontend/src/pages/Evento.tsx: los catch de registrar() y anular() ahora muestran error.message cuando el error es ErrorApi con estado != 0 (detail operable del backend); el mensaje de conexión queda reservado para fallos de red (estado 0). Pruebas nuevas 11b (422 → muestra el detail) y 11c (red → mensaje de conexión) en Evento.test.tsx con el arnés extendido (falloPost)."
verification: "Suite frontend completa: 90/90 (9 archivos). Backend sin cambios (no tocado). Reproducción en vivo documentada en Evidence: 201 válido y 422 con detail operable."
files_changed: ["frontend/src/pages/Evento.tsx", "frontend/src/pages/Evento.test.tsx"]

## Evidence

- timestamp: 2026-11-24T20:50
  checked: frontend/src/components/FormularioDecision.tsx (completo) + frontend/src/api/cliente.ts (registrarDecision, pedir, procesar)
  found: "El formulario valida en cliente (WR-05: nombre fuera del catálogo → error de campo visible; exige recomendación/texto y responsable). registrarDecision hace POST JSON a /api/eventos/{id}/decisiones; pedir() envuelve fallos de red como ErrorApi('No se pudo conectar con el servidor.', 0); procesar() convierte respuestas 4xx/5xx en ErrorApi(detail_del_backend, status)."
  implication: "El payload del formulario es contractualmente correcto; el detalle real del error VIAJABA en ErrorApi y se descartaba en Evento.tsx."

- timestamp: 2026-11-24T20:52
  checked: backend/app/routers/decisiones.py + backend/app/services/decisiones.py + backend/app/schemas/decisiones.py (completos)
  found: "POST con traducción de errores de dominio a HTTP operable en español (404/409/422); validador del DTO exige recomendacion_id O texto_final y rechaza estados que no son en_curso/anulada; el servicio valida personas y coherencia recomendación↔causa bajo la cerradura compartida con la ingesta."
  implication: "Sin defectos de contrato en el backend; los mensajes 4xx son operables — el problema era que el front no los mostraba."

- timestamp: 2026-11-24T20:55
  checked: "Reproducción EN VIVO (fetch desde la página abierta de la app, mismo origen/proxy que la usuaria): POST /api/eventos/9387/decisiones con {estado:'en_curso', causa_id:5, recomendacion_id:11, responsable_id:3, registrado_por_id:3}"
  found: "201 → {id:3, evento_id:9387, version:1, estado_etiqueta:'En curso', recomendacion_titulo:'Instalar señales de PARE o ceda el paso'}. POST de control con responsable_id 999 → 422 {detail:'El responsable de ejecución no existe en el catálogo de personas.'}"
  implication: "El flujo completo funciona en el entorno real: el fallo de la UAT fue puntual (hipótesis principal: backend saturado/reiniciándose durante el arranque en frío del test 13). La decisión de prueba (id 3) se ELIMINÓ de la BD demo tras la reproducción para dejar el estado como estaba — el evento 9387 quedó sin decisión, listo para que la usuaria repita el test 1."

- timestamp: 2026-11-24T20:58
  checked: "Fix aplicado + suite frontend completa (npx vitest run)"
  found: "Evento.tsx: catch de registrar()/anular() muestran el detail del backend (ErrorApi, estado != 0) y solo usan el mensaje de conexión para fallos de red (estado 0). Suite: 9 archivos, 90/90 (incluye 11b y 11c nuevas)."
  implication: "Si el fallo vuelve a ocurrir, la usuaria verá la causa real (p. ej. 'La decisión ya fue registrada…', el detail 422, o un 500 con su motivo) en lugar de un falso 'compruebe su conexión'."

## Eliminated

- hypothesis: "Desajuste de contrato front↔backend (ids como string, campos de más/menos, datalist con nombres libres vs ids)"
  why_eliminated: "El POST en vivo con el payload exacto del formulario respondió 201; el formulario resuelve nombres a ids del catálogo en cliente (WR-05) y bloquea el envío con mensajes de campo si no matchean."
- hypothesis: "Validación del backend demasiado estricta para el flujo de la usuaria (causa cambiada, texto libre, fecha objetivo, apoyo externo largo)"
  why_eliminated: "Las rutas de validación (422) devuelven detalles operables y la verificación puntual (responsable inexistente) respondió 422 con mensaje claro; texto libre/recomendación/causa cambiada están cubiertos por _validar_recomendacion y el validador del DTO."
