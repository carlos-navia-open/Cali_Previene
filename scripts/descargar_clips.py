# -*- coding: utf-8 -*-
"""Descarga los clips de demostración para las intersecciones SAST (D-08, D-21, D-22).

Los clips NO se versionan (D-24): este script los descarga una única vez
hacia `backend/static/clips/` con nombres fijos que coinciden con el mapeo de
`video_url` del generador ({slug}.mp4, slug determinista de 01-01 — D-22/D-23).

Uso:
    uv run python scripts/descargar_clips.py
    uv run python scripts/descargar_clips.py --desde-carpeta C:\\ruta\\con\\mp4

- Idempotente: no re-descarga si el archivo ya existe y es no vacío.
- Solo librería estándar (urllib.request, pathlib) — estilo `_extraer_cgm.py`.
- Si una URL pública falla, lo reporta y continúa con las demás; sale con
  código distinto de 0 si quedan menos de 3 clips.
- Plan B automatizable: `--desde-carpeta <ruta>` acepta .mp4 descargados a
  mano y los copia/renombra según el mismo mapeo (hallazgo de revisión).

Los clips provienen de bancos libres de derechos (Pexels/Pixabay) — la
acreditación de cada uno (banco, autor, licencia, URL) se pega en
`docs/operacion/clips.md` con lo que este script imprime al descargar (D-21).

Criterio de elección (D-08): escenas de vía con al menos ~10 segundos de
contexto previo al conflicto.
"""
from __future__ import annotations

import argparse
import shutil
import sys
import urllib.request
from pathlib import Path

# Raíz del repo (scripts/ → raíz). Nunca depender del CWD.
RAIZ_REPO = Path(__file__).resolve().parent.parent
DESTINO = RAIZ_REPO / "backend" / "static" / "clips"

# Mapeo fijo por intersección (D-22): slug determinista de slug_interseccion
# (backend/app/services/generador.py) → clip asignado.
# Bancos libres de derechos (Pexels — licencia Pexels, uso libre sin atribución
# exigida; se acredita de todos modos, D-21). Si una URL deja de funcionar,
# usar --desde-carpeta o reemplazarla por otro clip de vía urbana.
CLIPS = [
    {
        "slug": "carrera56-calle9",
        "url": "https://videos.pexels.com/video-files/2693489/2693489-hd_1920_1080_25fps.mp4",
        "banco": "Pexels",
        "autor": "Cátia Matos",
        "licencia": "Pexels License (uso libre)",
        "descripcion": "Tráfico urbano en intersección",
    },
    {
        "slug": "calle5-carrera80",
        "url": "https://videos.pexels.com/video-files/2945381/2945381-hd_1920_1080_24fps.mp4",
        "banco": "Pexels",
        "autor": "Eduardo Dutra",
        "licencia": "Pexels License (uso libre)",
        "descripcion": "Vehículos en vía urbana",
    },
    {
        "slug": "calle9-carrera50",
        "url": "https://videos.pexels.com/video-files/854753/854753-hd_1920_1080_30fps.mp4",
        "banco": "Pexels",
        "autor": "Davide De Giovanni",
        "licencia": "Pexels License (uso libre)",
        "descripcion": "Intersección con flujo de vehículos",
    },
    {
        "slug": "calle25-avenida2n",
        "url": "https://videos.pexels.com/video-files/2674949/2674949-hd_1920_1080_30fps.mp4",
        "banco": "Pexels",
        "autor": "John Coleman",
        "licencia": "Pexels License (uso libre)",
        "descripcion": "Tráfico en avenida urbana",
    },
    {
        "slug": "calle6-carrera29",
        "url": "https://videos.pexels.com/video-files/3310964/3310964-hd_1920_1080_30fps.mp4",
        "banco": "Pexels",
        "autor": "Adnan Cem",
        "licencia": "Pexels License (uso libre)",
        "descripcion": "Circulación vehicular en ciudad",
    },
]

MINIMO_CLIPS = 3


def _nombre_archivo(slug: str) -> str:
    return f"{slug}.mp4"


def _descargar(url: str, destino: Path) -> bool:
    """Descarga `url` a `destino`. True si la descarga quedó completa."""
    try:
        peticion = urllib.request.Request(
            url, headers={"User-Agent": "cali-previene/0.1 (clips de demostración)"}
        )
        with urllib.request.urlopen(peticion, timeout=60) as respuesta, destino.open("wb") as salida:
            shutil.copyfileobj(respuesta, salida)
        return destino.exists() and destino.stat().st_size > 0
    except Exception as error:  # urllib lanza URLError/HTTPError/socket.*: reportar y continuar
        if destino.exists():
            destino.unlink(missing_ok=True)
        print(f"  ✗ Falló la descarga: {error}")
        return False


def _copiar_desde_carpeta(carpeta: Path, clip: dict) -> bool:
    """Plan B: copia el primer .mp4 disponible de `carpeta` con el nombre del slug."""
    for candidato in sorted(carpeta.glob("*.mp4")):
        if candidato.stat().st_size > 0:
            destino = DESTINO / _nombre_archivo(clip["slug"])
            shutil.copyfile(candidato, destino)
            print(f"  ✓ Copiado desde carpeta local: {candidato.name} → {destino.name}")
            return True
    print(f"  ✗ No hay .mp4 disponibles en {carpeta}")
    return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Descarga los clips de demostración (D-21/D-24) hacia backend/static/clips/."
    )
    parser.add_argument(
        "--desde-carpeta",
        type=Path,
        default=None,
        help="Plan B: usar .mp4 ya descargados manualmente desde esta carpeta.",
    )
    argumentos = parser.parse_args(argv)

    DESTINO.mkdir(parents=True, exist_ok=True)
    print(f"Destino de los clips: {DESTINO}")

    exitosos = 0
    for clip in CLIPS:
        slug = clip["slug"]
        destino = DESTINO / _nombre_archivo(slug)

        if destino.exists() and destino.stat().st_size > 0:
            print(f"✓ {destino.name} ya existe (idempotente — no re-descarga)")
            exitosos += 1
            continue

        print(f"↓ Descargando clip para {slug} — {clip['descripcion']}")
        if argumentos.desde_carpeta is not None:
            ok = _copiar_desde_carpeta(argumentos.desde_carpeta, clip)
        else:
            ok = _descargar(clip["url"], destino)

        if ok:
            exitosos += 1
            # Acreditación para pegar en docs/operacion/clips.md (D-21).
            print(
                f"  ✓ Listo. Acreditación: {clip['banco']} · {clip['autor']} · "
                f"{clip['licencia']} · {clip['url']}"
            )

    print(f"\nClips disponibles: {exitosos}/{len(CLIPS)} (mínimo requerido: {MINIMO_CLIPS})")
    if exitosos < MINIMO_CLIPS:
        print(
            "⚠ Quedan menos de 3 clips: la evidencia de video queda incompleta. "
            "Use --desde-carpeta <ruta> con .mp4 descargados a mano (ver docs/operacion/clips.md)."
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
