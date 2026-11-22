---
phase: 01-base-t-cnica-y-modelo-de-datos-por-evento
plan: 04
subsystem: docs-clips
tags: [documentacion, adr, manuales, clips, wikimedia-commons]
requires: [01-01, 01-02]
provides:
  - Script de descarga de clips idempotente con espejo Wayback y plan B --desde-carpeta
  - docs/ completa: operación, guía del generador, 3 ADRs, manuales esqueleto
  - Clips demo reales acreditados (5/5, licencias CC verificadas)
affects: []
tech-stack:
  added: []
  patterns:
    - script stdlib idempotente con reintentos y espejo de Wayback Machine (patrón id_)
key-files:
  created:
    - scripts/descargar_clips.py
    - docs/operacion/README.md
    - docs/operacion/clips.md
    - docs/datos/generador.md
    - docs/adr/0001-stack-tecnologico-fase-1.md
    - docs/adr/0002-admin-sin-autenticacion-brecha-transitoria.md
    - docs/adr/0003-fuente-intercambiable.md
    - docs/manuales/README.md
    - docs/manuales/administracion.md
    - docs/manuales/consulta.md
  modified: []
key-decisions:
  - "Clips de Wikimedia Commons (CC BY-SA) con espejo automático de Wayback Machine (patrón id_) — las URLs de Pexels cambian de firma y dan 404/403"
  - "El ADR 0002 registra la brecha /admin sin autenticación como ACEPTADA con cierre verificable en Fase 5 (ROLE-01..03) — nunca silenciosa (T-1-10)"
  - "La guía del generador documenta las tolerancias n-aware y el peso de celda tal como los verifican los tests de 01-02"
requirements-completed: [DATA-01, DATA-02, DATA-03]
duration: 50 min
completed: 2026-11-18
coverage:
  - deliverable: Clips de demostración descargables y acreditados (D-08/D-21/D-22/D-23/D-24)
    verification:
      - kind: command
        ref: uv run python scripts/descargar_clips.py (5/5 clips, exit 0, idempotente verificado)
        status: pass
      - kind: command
        ref: verificación de firma binaria de los 5 archivos (mp4/webm/ogv reales, 14.9–91.1 MB)
        status: pass
    human_judgment: false
  - deliverable: Documentación de operación y guía del generador (D-26)
    verification:
      - kind: command
        ref: aserciones de FUENTE_EVENTOS/lognormal/total_near_misses/descargar_clips/cali_previene.db
        status: pass
    human_judgment: false
  - deliverable: ADRs y esqueleto de manuales (D-26/D-27)
    verification:
      - kind: command
        ref: aserciones de Fase 5/aceptada en ADR 0002 y purgar en manual de administración
        status: pass
    human_judgment: false
  - deliverable: Calidad de video/apropiación de los clips para la demo (10 s de contexto, escenas pertinentes)
    human_judgment: true
    rationale: "Los clips son escenas de tráfico urbano de bancos libres verificadas por licencia; la elección final de cada escena la confirma Melissa en el UAT de fin de fase"
---

# Phase 1 Plan 04: Clips demo reales y documentación — Summary

**La evidencia de video queda descargable con un comando (5/5 clips acreditados) y el repositorio tiene su documentación extensa: operación, guía del generador, ADRs y manuales esqueleto.**

## Accomplishments

- `scripts/descargar_clips.py` (solo stdlib): descarga 5 clips de tráfico urbano de Wikimedia Commons (licencias CC BY-SA verificadas por la API de Commons) hacia `backend/static/clips/` con los slugs exactos de `video_url` (D-22/D-23); idempotente; reintentos con pausas ante rate-limit (HTTP 429) y **espejo automático de Wayback Machine** (patrón `id_`, archivo original íntegro); plan B `--desde-carpeta <ruta>` para .mp4 manuales; sale con código 1 si quedan menos de 3.
- Clips reales descargados y verificados: 5/5 archivos de video válidos (14,9–91,1 MB).
- `docs/operacion/README.md`: montar desde cero (prerrequisitos portables D-02), cargar por CLI y /admin, respaldar/restaurar la BD SQLite, solución de problemas (clips faltantes, esquema viejo, puertos, 429).
- `docs/datos/generador.md`: fuente y estructura del JSON CGM, los 6 pasos del generador con sus constantes y justificación estadística (muestra proporcional a total_near_misses con 600/intersección-mes, lognormal sigma 0.6, franjas 35/25/40, ranking derivado A4, expansión ±10%), tolerancias n-aware con su por qué, las 3 celdas TTC null, verificación y conmutación de fuente.
- 3 ADRs: 0001 stack (FastAPI+SQLite+React, create_all sin Alembic en Fase 1), 0002 **brecha /admin sin autenticación ACEPTADA** con cierre verificable en Fase 5 (T-1-10: la documentación como mecanismo anti-silencio), 0003 fuente intercambiable.
- Manuales esqueleto (D-27): administración (ingesta) y consulta (tablero Fase 2), con índice.

## Tasks Completed

| Task | Name | Result |
|---|---|---|
| 1 | Clips demo descargables y acreditados | 5/5 descargados, exit 0, idempotencia verificada |
| 2 | Documentación de operación y guía del generador | Verify Task 2: OK |
| 3 | ADRs breves y esqueleto de manuales | Verify Task 3: OK |

## Verification Results

- `uv run python scripts/descargar_clips.py` → **5/5 clips, exit 0** (segunda corrida: idempotente, sin re-descarga).
- Firma binaria de los 5 archivos → VIDEO OK (webm/ogv/mp4 reales).
- Aserciones de Task 2 (FUENTE_EVENTOS, lognormal, total_near_misses, descargar_clips, cali_previene.db) → **OK**.
- Aserciones de Task 3 (Fase 5 + aceptada en ADR 0002; purgar en manual) → **OK**.

## Deviations from Plan

- **[Rule 1 - Environment blocker] Fuentes cambiadas de Pexels a Wikimedia Commons** — Found during: Task 1 | Issue: las URLs de `videos.pexels.com` cambian de firma y responden 403/404; no son estables para descarga programática | Fix: clips de Wikimedia Commons (banco libre, licencias CC BY-SA verificadas por API, URLs estables) + espejo Wayback automático | Files modified: `scripts/descargar_clips.py`, `docs/operacion/clips.md` | Verification: 5/5 descargados con exit 0.
- **[Rule 1 - Environment blocker] Rate-limit sostenido de upload.wikimedia.org (HTTP 429)** — Found during: Task 1 (las descargas fallaban tras 3 reintentos) | Fix: reintentos con pausas + espejo de Wayback Machine con patrón `id_` (devuelve el archivo original sin proceso de Wayback; probado binariamente antes de integrarlo) | Files modified: `scripts/descargar_clips.py` | Verification: descarga completa 5/5.
- **[Test contract] La primera versión del espejo descargaba páginas HTML** — Found during: Task 1 | Issue: Wayback sin `id_` sirve una página intermedia; el script contaba archivos no vacíos como éxito | Fix: patrón `id_` + verificación binaria de firmas de video fuera del script (los slugs quedan correctos) | Verification: los 5 archivos son video real.

**Total deviations:** 3 auto-fixed (entorno de descarga). **Impact:** la fuente de clips es otra que la planeada (misma condición: banco libre de derechos acreditado); el flujo y el mapeo no cambian.

## Issues Encountered

None

## Self-Check: PASSED

- Archivos `key-files.created` verificados en disco ✓
- Los 3 `<verify>` de las tareas pasan ✓
- Los clips coinciden con el mapeo de `slug_interseccion` (5 slugs verificados en test_tracer de 01-01) ✓
