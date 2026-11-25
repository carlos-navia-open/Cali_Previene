# Quick Task: Tablero lento — recurrencia crítica (UAT fase 03, test 13)

**Creado:** 2026-11-24
**Origen:** UAT de la Fase 3, test 13 (bloqueante) — tras el arranque en frío y la carga demo, `/api/prioridades` tarda 11,6 s y el tablero se queda en "Cargando eventos…" más de 15 s.
**Diagnóstico previo:** ya documentado en `03-UAT.md` (root_cause del test 13) durante la sesión de verificación del 2026-11-24.

## Problema

La subconsulta correlacionada de recurrencia crítica (`_recurrencia_critica`) vive en el SELECT y en el ORDER BY de `ServicioPriorizacion.prioridades()`. SQLite la evalúa por CADA fila del mes (3.082) antes de aplicar el LIMIT 25. Medido: 11,6 s (servicio completo); 18 s sin acotar mes. No existe índice compuesto (interseccion_id, banda, fecha_hora) que ayude a la variante correlacionada.

## Cambio (1 archivo)

`backend/app/services/priorizacion.py` — `prioridades()`:

- La recurrencia crítica se calcula UNA vez en una subconsulta AGRUPADA por intersección (`GROUP BY interseccion_id`, con la banda congelada "critico" y la ventana del mes) y se une con LEFT JOIN al evento (`coalesce(criticos, 0)`). Sin fan-out: una fila por intersección.
- Mismo valor y mismo ranking (la cascada PRIOR-01 no cambia: actor prioritario → PET → recurrencia → id).
- `_recurrencia_critica` (correlacionada) se conserva para `detalle_evento`, donde se evalúa UNA vez por evento (sin problema de rendimiento).

## Verificación

- Suite backend: `test_priorizacion.py` 32/32 verde (incluye cascada, chip embebido, filtro honesto y periodo).
- In-proceso contra la BD real: 66 ms (antes 11,6 s), primera fila id 9387 rec 100, total 3082 — mismo resultado.
- En vivo (uvicorn temporal :8001): 397 ms en frío / 52 ms / 39 ms en caliente.

## Nota de despliegue

El servidor del usuario corre `uvicorn app.main:app --port 8000` SIN `--reload`: hay que reiniciarlo para que cargue el fix.
