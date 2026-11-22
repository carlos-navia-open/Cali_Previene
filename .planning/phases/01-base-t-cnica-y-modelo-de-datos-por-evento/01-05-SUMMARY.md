---
phase: 01-base-t-cnica-y-modelo-de-datos-por-evento
plan: 05
status: complete
gap_closure: true
gap_ids_closed: [G-01-12, G-01-13]
requirements_completed: [DATA-01, DATA-02, DATA-03]
completed: 2026-11-18
duration: ~25 min (una sesión del ejecutor)
commits: "ninguno — regla del usuario: PROHIBIDO git add/git commit; los cambios quedan en el árbol de trabajo"
---

# Phase 01 Plan 05: Cierre de brechas UAT (G-01-12, G-01-13) Summary

Contrato único de clips `/media/clips/{slug}{ext}` ↔ `backend/static/clips/` (5/5 clips: 200 con Content-Type `video/*` en vivo) y CLI de ingesta a prueba de consolas cp1252 (UTF-8/replace en stdout/stderr, exit 0 sin traceback).

## Key Files

**Modified:**
- `backend/app/main.py` — montaje ÚNICO `/media` → `BACKEND_ROOT / "static"` (el árbol de URLs espeja el árbol de disco); `mkdir` garantizado para `static/clips`; guard del catch-all del SPA intacto.
- `backend/app/cli_ingesta.py` — `main()` reconfigura stdout y stderr a UTF-8 con `errors="replace"` (guarda `try/except (ValueError, OSError, AttributeError)`) antes del primer print; aplicado SIEMPRE, no solo en Windows.
- `backend/tests/test_tracer.py` — nuevo `test_toda_video_url_de_la_api_sirve_el_clip_real` (skip con motivo en español si `backend/static/clips` está vacío, D-24); las aserciones existentes sobre `/media/clips/` pasan sin edición.
- `backend/tests/test_ingesta.py` — nuevo `test_cli_resumen_unicode_en_stream_cp1252` (`io.TextIOWrapper` sobre `io.BytesIO` con `encoding="cp1252"`); pruebas CLI existentes pasan sin edición.
- `docs/operacion/clips.md` — nueva sección "URL de servicio (contrato único, G-01-13)" con el contrato y la comprobación en vivo (`curl.exe` / `Invoke-WebRequest`); tabla de acreditación e instrucciones de descarga sin cambios.

**Created:** ninguno (el plan no crea archivos nuevos).

## Key Decisions

1. **Un solo montaje, corregido del lado del servidor:** se arregla el montaje (no el generador) — `app.mount("/media", StaticFiles(directory=BACKEND_ROOT / "static"), name="media")`. Así `/media/clips/{slug}{ext}` resuelve a `backend/static/clips/{slug}{ext}`; NO se añadió un montaje anidado en `/media/clips` (dos rutas para el mismo archivo era la ambigüedad que produjo el 404).
2. **Limpieza mínima en `main.py`:** al dejar de usar `settings.clips_dir` en el montaje, se retiraron la variable `settings = get_settings()` y los imports que quedaron muertos (`Path`, `get_settings`); `BACKEND_ROOT` se conserva.
3. **Reconfiguración incondicional en el CLI:** stdout/stderr se reconfiguran SIEMPRE (no condicionado a Windows) a UTF-8 con `errors="replace"`, con guarda `try/except (ValueError, OSError, AttributeError)` para streams de prueba o redirecciones sin `reconfigure`.
4. **El resumen conserva sus caracteres Unicode:** no se empobrecieron los literales — la flecha (→) y el punto medio (·) permanecen; el contrato es que la salida se imprime reconfigurando el stream.

## Requirements Completed

- **DATA-01 / DATA-02:** cada `video_url` que devuelve la API sirve el clip real — la evidencia en video del casi-accidente es operable (200 con `video/*`).
- **DATA-03 / D-13:** el CLI `cargar/purgar/recargar` es la vía operable de ingesta sin interfaz, inclusive en consolas y pipes cp1252 de Windows.

## Coverage (verificación)

| Verificación | Referencia | Resultado |
|---|---|---|
| `uv run --directory backend pytest -q tests/test_tracer.py` | Task 1 `<verify>` | PASS — 9 passed, exit 0 |
| `uv run --directory backend pytest -q tests/test_ingesta.py` | Task 2 `<verify>` | PASS — 7 passed, exit 0 |
| `uv run --directory backend pytest -q` (suite completa) | `<verification>` | PASS — 28 passed (26 previas + 2 nuevas), exit 0 |
| HTTP en vivo por cada clip: `Invoke-WebRequest "http://127.0.0.1:8000/media/clips/{archivo}" -Method Head` contra el servidor dev en marcha | Task 1 `<verify>` en vivo | PASS — 5/5 clips: 200 con Content-Type `video/ogg` (.ogv) / `video/webm` (.webm) |
| CLI en vivo con `$env:PYTHONIOENCODING="cp1252"`: `purgar` y luego `cargar` | Task 2 `<verify>` en vivo | PASS — exit 0 en ambas, resumen con `·` y `→` impreso ("Eventos en la base: 23971 · Periodo: 2026-02-01 → 2026-10-31 · Fuente: simulado"), sin traceback |
| `backend/app/services/generador.py` sin cambios; brecha `/admin` intacta (ADR 0002) | Restricción del plan | CUMPLE — sin ediciones |

## Deviations from Plan

**[Regla 1 — limpieza] `main.py`: eliminación de imports/variables que quedaron muertos**
- **Found during:** Task 1
- **Issue:** al reemplazar el montaje, `settings = get_settings()`, `from pathlib import Path` y `get_settings` quedaron sin uso (código muerto).
- **Fix:** se retiraron; `from app.config import BACKEND_ROOT` se conserva.
- **Files modified:** `backend/app/main.py`

Ninguna otra desviación: el plan se ejecutó tal como está escrito. Sin gates de autenticación.

## Known Stubs

Ninguno — no hay valores codificados, textos de relleno ni componentes sin fuente de datos en los archivos de este plan.

## Self-Check: PASSED

- `backend/app/main.py`, `backend/app/cli_ingesta.py`, `backend/tests/test_tracer.py`, `backend/tests/test_ingesta.py`, `docs/operacion/clips.md`: existen en el árbol de trabajo con los cambios descritos.
- Suite completa en verde: 28 passed (exit 0).
- Verificaciones en vivo (HTTP y CLI) ejecutadas contra el servidor/proceso real: PASS.
- Sin commits por regla explícita del usuario (los cambios permanecen en el árbol de trabajo).
