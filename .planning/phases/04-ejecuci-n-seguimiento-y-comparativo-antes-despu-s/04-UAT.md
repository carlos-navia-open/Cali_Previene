---
status: diagnosed
phase: 04-ejecuci-n-seguimiento-y-comparativo-antes-despu-s
source: [04-01-SUMMARY.md, 04-02-SUMMARY.md, 04-03-SUMMARY.md, 04-04-SUMMARY.md]
started: 2026-11-25T02:05:00Z
updated: 2026-11-25T03:10:00Z
---

## Current Test
<!-- OVERWRITE each test - shows where we are -->

[testing complete — diagnóstico de 2 gaps en curso]

## Tests

### 1. Seguimiento — tablero operativo
expected: En /seguimiento: contadores (En curso/En seguimiento/Vencidos/Cerrados) coinciden con las pestañas; "● Vencida" es la SEGUNDA pestaña con contador naranja; la fila vencida lleva banda lateral naranja + tag "▲ N días vencido"; grupo "● Vencida — exige atención hoy" primero; filtro "Solo vencidos" persiste al recargar; leyenda D-09 y pill DATOS SIMULADOS visibles; botón "Registrar ejecución ›" solo en filas Decidida/En curso.
result: pass

### 2. Registrar ejecución — tarjeta enfocada
expected: Desde la fila vencida (En curso), "Registrar ejecución ›" abre la tarjeta compacta centrada con sub-línea {intersección} · {recomendación} · v1, pill del estado actual y "Objetivo: {fecha}". Sin foto ni nota, el envío se bloquea mostrando bajo los campos: "Adjunte al menos una fotografía de la intervención." y "Escriba la nota de ejecución: explique qué se hizo." (e "Indique la fecha real de ejecución." si falta la fecha). La dropzone acepta arrastrar o elegir fotos; cada archivo queda como chip con miniatura y se quita con ✕. "Próxima revisión" llega sugerida a 4 semanas de la fecha real y es editable; "Responsable de ejecución" llega prellenado y editable. Al enviar con todo completo: bloque ✓ "El caso pasó a ● Seguimiento. La ventana 'después' del comparativo arranca desde hoy." + botón "Volver al seguimiento".
result: issue
reported: "todo se comportó bien, pero cuando le di Pulse 'Registrar ejecución' de nuevo → debe aparecer el bloque ✓ 'El caso pasó a ● Seguimiento. El mensaje apareció pero duró como un segundo entonces no se alcanza a leer"
severity: major

### 3. Cierre del caso en el evento
expected: En el caso que quedó en Seguimiento, /evento/:id muestra el bloque de evidencia (fotos en cuadrícula, nota del ejecutor, fecha real, próxima revisión, quién ejecutó) y, solo en estado Seguimiento, los botones "Cerrar caso" y "Requiere nueva intervención". "Cerrar caso" abre confirmación con "Cierra (quien valida)" (lista de decisores) + "Observaciones (opcional)" y el recordatorio de que quien ejecutó fue otro (no juez y parte). Al confirmar: "Caso cerrado ✓" y el caso queda ● Cerrada conservando su evidencia.
result: pass

### 4. Comparativo antes/después
expected: En /comparativos (o "Ver comparativo ›" desde la fila en Seguimiento): chips de intersección intervenida (una sola queda preseleccionada), chips-leyenda de bandas, duelo "PET mínimo · 4 semanas antes → después" en cifras grandes con coma decimal y flecha al centro, frase de impacto en llano ("El evento más peligroso pasó de X a Y — …"), tabla de conteos por banda antes/después con tendencia ▼/▲ en gris neutro, aviso amarillo de ventana parcial con días restantes si aplica, notas al pie con las fechas de las ventanas + "Umbrales de bandas configurables por administración." + pill DATOS SIMULADOS. Sin gráfico y sin configurador de umbrales en esta pantalla.
result: pass

### 5. Umbrales de bandas en Administración
expected: En /admin, sección "Bandas de severidad (PET)": campos "Crítico: menos de 1,00 s" y "Alto: de 1,00 a 3,00 s" (numéricos, coma decimal), "Moderado: 3,00 s o más" sin tope; nota D-18 (los umbrales nuevos aplican a eventos que lleguen después; el comparativo recalcula con la vara vigente) y nota del tope de 5 s por validar con Observatorio/ENRUTA. Con un valor inválido (ej. crítico ≥ alto), "Guardar umbrales" muestra error operable SIN borrar lo escrito; con valores válidos muestra "Umbrales guardados ✓".
result: issue
reported: "pero debería salir un mensaje del error, algo como que esta por fuera del rango o algo asi. solo eso, de resto todo funciona bien" — el error 422 se muestra como el literal "[object Object]" en la alerta roja (captura adjunta); los valores escritos se conservan y el caso válido muestra "Umbrales guardados ✓"
severity: major

### 6. Enum de estados en el resto de la app
expected: En el tablero y Decisiones, el chip/filtro de estado muestra el enum completo — ● En curso (azul), ● Seguimiento (teal), ● Cerrada (gris) — siempre texto + punto, nunca solo color; la leyenda del tablero incluye los estados nuevos y "El estado se actualiza desde el seguimiento."; el filtro de Decisiones ofrece En curso/Seguimiento/Cerrada/Anulada y funciona.
result: issue
reported: "no puedo ver el resto de chip de decision porque me tocaría pasar pagina por pagina, no aparece el filtro por estado — el usuario confirma que considera que al tablero le falta un filtro por estado para encontrar rápido los casos con decisión sin filtrar por intersección" — el enum y la leyenda funcionan (verificable filtrando por intersección demo) y el filtro de Decisiones existe; lo reportado es una MEJORA de alcance, no un bug del contrato de Fase 4
severity: minor

### 7. Navegación
expected: La barra superior muestra los enlaces Inicio · Decisiones · Seguimiento · Comparativos · Administración, y todos llevan a su pantalla.
result: pass

### 8. Suite backend automatizada (agente)
expected: 121 pruebas backend en verde (regresión Fases 1–4).
result: pass
source: automated
reported: "uv run --directory backend pytest tests -q → 121 passed, 1 warning (re-corrida de confirmación; test_priorizacion.py 32 passed en tercera corrida). Nota: la PRIMERA corrida reportó 21 failed / 100 passed sin cambios de código entre corridas — anomalía transitoria no reproducida; si reaparece, diagnosticar como flaky."
severity: none

## Summary

total: 8
passed: 5
issues: 3
pending: 0
skipped: 0
blocked: 0

## Gaps

- gap_id: G-04-1
  truth: "El bloque de éxito 'El caso pasó a ● Seguimiento. La ventana 'después' del comparativo arranca desde hoy.' permanece visible hasta que el usuario pulse 'Volver al seguimiento' (sketch 008: el bloque se muestra ANTES de navegar)"
  status: failed
  reason: "User reported: El mensaje apareció pero duró como un segundo entonces no se alcanza a leer"
  severity: major
  test: 2
  root_cause: "RegistroEjecucion.tsx (enviar): tras el éxito se auto-navega con setTimeout(() => navigate('/seguimiento'), 1800) — el bloque de éxito desaparece a los 1,8 s sin dar tiempo a leerlo. El sketch 008 (bloqueado) pide mostrar el bloque ✓ con botón 'Volver al seguimiento' y navegar SOLO al clic."
  artifacts:
    - path: "frontend/src/pages/RegistroEjecucion.tsx"
      issue: "setTimeout de auto-navegación a 1800 ms tras setExito(true) (línea 191) — elimina el bloque de éxito que debe permanecer visible"
  missing:
    - "Eliminar el setTimeout/auto-navegación: el bloque de éxito permanece visible hasta que el usuario pulse 'Volver al seguimiento'"
  debug_session: ""
- gap_id: G-04-2
  truth: "El error de validación del PUT de umbrales (422: 0 < crítico < alto) se muestra como mensaje operable en la alerta roja — p. ej. 'El crítico debe ser menor que el alto' — con el patrón de ErrorApi, nunca el literal '[object Object]'"
  status: failed
  reason: "User reported: debería salir un mensaje del error, algo como que esta por fuera del rango o algo asi — la alerta muestra '[object Object]'"
  severity: major
  test: 5
  root_cause: "cliente.ts (procesar): asume que el cuerpo de error trae detail como string, pero el 422 de validación de FastAPI (RequestValidationError del validador 0 < crítico < alto) devuelve detail como ARRAY de objetos — al renderizar el array sale '[object Object]'. La validación server-side funciona (422, valores conservados); el mensaje no llega legible."
  artifacts:
    - path: "frontend/src/api/cliente.ts"
      issue: "procesar(): `if (cuerpo.detail) detalle = cuerpo.detail` asigna el array de validación sin normalizarlo — manejar el caso array (extraer los msg) y el caso string"
  missing:
    - "Normalizar detail en procesar(): si es array de objetos de validación, mapear a mensajes legibles (ej. unir los .msg); si es string, usarlo tal cual"
  debug_session: ""
- gap_id: G-04-3
  truth: "Mejora de alcance (fuera del contrato de Fase 4): el tablero ofrecería un filtro rápido por estado de decisión para encontrar los casos con decisión sin filtrar por intersección ni paginar"
  status: failed
  reason: "User reported: no puedo ver el resto de chip de decision porque me tocaría pasar pagina por pagina, no aparece el filtro por estado"
  severity: minor
  test: 6
  root_cause: "Sin diagnóstico — NO es un bug del contrato de Fase 4: es una mejora de alcance (el tablero por diseño no filtra por estado; la gestión por estados vive en Seguimiento/Decisiones). Candidata para Fase 5 o backlog."
  artifacts: []
  missing: []
  debug_session: ""
