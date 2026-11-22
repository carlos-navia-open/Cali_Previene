# Operación — Cali Previene

Guías de operación del sistema (restricción institucional: la documentación
permite que el sistema sobreviva a cambios de personas y administraciones, D-26).

| Guía | Contenido |
|---|---|
| [README.md](README.md) | Esta página: montar, cargar, respaldar y diagnosticar |
| [clips.md](clips.md) | Clips de demostración: descarga, acreditación y plan B |

## Montar desde cero

Prerrequisitos **portables** (sin instalaciones de sistema — D-02):

| Herramienta | Verificación |
|---|---|
| [uv](https://docs.astral.sh/uv/) | `uv --version` |
| [npm](https://nodejs.org) (Node 22 LTS) | `npm --version` |

```powershell
uv sync --directory backend        # dependencias del backend
npm --prefix frontend install      # dependencias del frontend
uv run python scripts/descargar_clips.py   # clips de demostración (una vez)
```

> ⚠ Si `descargar_clips.py` falla por rate-limit del banco de videos
> (HTTP 429), espere unos minutos y re-ejecute: es idempotente. También puede
> usar `--desde-carpeta <ruta>` con .mp4 descargados a mano (ver
> [clips.md](clips.md)).

## Cargar datos

**Desde la interfaz (recomendado, D-14):** abra la aplicación, vaya a
**Administración** y pulse **Cargar datos de demostración**. El resumen de
estado muestra cuántos eventos quedaron, de qué periodo y con qué fuente (D-20).

**Desde la CLI (D-13):**

```powershell
uv run --directory backend python -m app.cli_ingesta cargar
uv run --directory backend python -m app.cli_ingesta purgar    # borra solo simulados
uv run --directory backend python -m app.cli_ingesta recargar  # purga + carga
```

Ambos caminos llaman al mismo servicio de ingesta (todo-o-nada, D-11).

## Correr la aplicación

```powershell
npm run dev:backend    # FastAPI en http://localhost:8000 (dos terminales)
npm run dev:frontend   # Vite en http://localhost:5173
```

O en un solo proceso tras `npm --prefix frontend run build`: el backend sirve
el frontend compilado en <http://localhost:8000>.

## Respaldar y restaurar la base de datos

La base es un solo archivo SQLite: `backend/data/cali_previene.db`.

| Operación | Cómo |
|---|---|
| Respaldar | Copie el archivo con la aplicación detenida: `Copy-Item backend\data\cali_previene.db C:\respaldos\` |
| Restaurar | Detenga la aplicación y copie el respaldo de vuelta a `backend\data\` |
| Verificar integridad | `uv run --directory backend python -c "import sqlite3; print(sqlite3.connect('data/cali_previene.db').execute('PRAGMA integrity_check').fetchone())"` |

> ⚠ La carpeta `backend/data/` NO se versiona (git) — el respaldo es
> responsabilidad del operador.

## Solución de problemas

| Síntoma | Causa | Solución |
|---|---|---|
| 404 en `/media/clips/...` tras clonar | Los clips no se versionan (D-24) | Ejecute `uv run python scripts/descargar_clips.py` |
| Error "unable to open database file" | Falta la carpeta `backend/data/` | Se auto-crea al arrancar; si persiste, revise permisos de escritura |
| La BD tiene un esquema viejo tras actualizar el código | Cambió el modelo sin migraciones (Fase 1 usa `create_all`) | Borre el `.db` y vuelva a cargar: `uv run --directory backend python -m app.cli_ingesta recargar` |
| "Puerto 8000 ocupado" | Otro proceso usa el puerto | `Get-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess` y deténgalo |
| La descarga de clips falla con 429 | Rate-limit del banco de videos | Espere unos minutos y re-ejecute, o use `--desde-carpeta` |
| La página admin dice "Ya hay eventos... use Recargar" | La fuente ya está cargada | Use el botón **Recargar** (o `python -m app.cli_ingesta recargar`) |
