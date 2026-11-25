---
status: complete
task: "Tablero lento (UAT fase 03 test 13): recurrencia crítica por JOIN a subconsulta agrupada en vez de subconsulta correlacionada en ORDER BY"
completed: 2026-11-24
files_changed: ["backend/app/services/priorizacion.py"]
tests: "backend/tests/test_priorizacion.py 32/32; verificación en vivo 39-52 ms (antes 11,6 s)"
---

# Summary: Tablero lento — recurrencia crítica

## Qué se hizo

Se reemplazó la subconsulta correlacionada de recurrencia crítica (evaluada por fila en el ORDER BY, 3.082 evaluaciones por página) por un LEFT JOIN a una subconsulta agrupada por intersección en `ServicioPriorizacion.prioridades()` (`backend/app/services/priorizacion.py`). La cascada de orden y los valores servidos no cambian; `_recurrencia_critica` se conserva para el detalle del evento (una sola evaluación).

## Resultado

- Antes: 11,6 s por página del tablero (medido en UAT); el tablero se colgaba >15 s tras la carga demo.
- Después: 66 ms in-proceso; 39-52 ms en vivo (397 ms primera petición en frío).
- Mismo resultado: primera fila id 9387 rec 100, total 3082, filtro solo_sin_decision 3081.

## Verificación

- `uv run --directory backend pytest tests/test_priorizacion.py` → 32/32.
- Medición en vivo contra uvicorn temporal en :8001 (detenido tras la prueba).

## Nota

El servidor en :8000 corre sin `--reload` — reiniciarlo para cargar el fix.
