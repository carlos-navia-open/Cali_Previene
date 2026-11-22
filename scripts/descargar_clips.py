# -*- coding: utf-8 -*-
"""Descarga los clips de demostración para las intersecciones SAST (D-08, D-21, D-22).

Los clips NO se versionan (D-24): este script los descarga una única vez
hacia `backend/static/clips/` con nombres fijos que coinciden con el mapeo de
`video_url` del generador ({slug}{extensión}, slug determinista de 01-01 —
D-22/D-23). WR-01: la extensión es la REAL del recurso (.ogv/.webm de
Wikimedia, .mp4 solo del plan B) — renombrar el contenido sin transcodificar
y servirlo con MIME falso rompe la reproducción en el navegador.

Uso:
    uv run python scripts/descargar_clips.py
    uv run python scripts/descargar_clips.py --desde-carpeta C:\ruta\con\mp4

- Idempotente: no re-descarga si el archivo ya existe, es no vacío y tiene la
  firma binaria del contenedor esperado (WR-02).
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
import time
import urllib.request
from pathlib import Path

# Raíz del repo (scripts/ → raíz). Nunca depender del CWD.
RAIZ_REPO = Path(__file__).resolve().parent.parent
DESTINO = RAIZ_REPO / "backend" / "static" / "clips"

# Mapeo fijo por intersección (D-22): slug determinista de slug_interseccion
# (backend/app/services/generador.py) → clip asignado.
# Banco: Wikimedia Commons (licencias Creative Commons — verificación de
# licencia/autor hecha por la API de Commons el 2026-11-17). Las URLs son las
# originales de upload.wikimedia.org (estables). upload.wikimedia.org aplica
# rate-limits agresivos (HTTP 429) tras descargas repetidas: el script reintenta
# con pausas; si persiste, esperar unos minutos y re-ejecutar (es idempotente)
# o usar --desde-carpeta (D-21: acreditación abajo y en docs/operacion/clips.md).
CLIPS = [
    {
        "slug": "carrera56-calle9",
        "url": "https://upload.wikimedia.org/wikipedia/commons/2/21/A_intersection_with_traffic_in_Chiang_Mai%2C_Thailand.ogv",
        "url_respaldo": "https://web.archive.org/web/20241211160621id_/https://upload.wikimedia.org/wikipedia/commons/2/21/A_intersection_with_traffic_in_Chiang_Mai%2C_Thailand.ogv",
        "banco": "Wikimedia Commons",
        "autor": "Amada44",
        "licencia": "CC BY-SA 4.0",
        "descripcion": "Intersección con tráfico urbano",
    },
    {
        "slug": "calle5-carrera80",
        "url": "https://upload.wikimedia.org/wikipedia/commons/1/18/Intersection_Pie-IX-Sherbrooke.webm",
        "url_respaldo": "https://web.archive.org/web/20250804212007id_/https://upload.wikimedia.org/wikipedia/commons/1/18/Intersection_Pie-IX-Sherbrooke.webm",
        "banco": "Wikimedia Commons",
        "autor": "Thomas1313",
        "licencia": "CC BY-SA 4.0",
        "descripcion": "Intersección con flujo de vehículos",
    },
    {
        "slug": "calle9-carrera50",
        "url": "https://upload.wikimedia.org/wikipedia/commons/9/97/Oefeningen_van_de_Rotterdamse_motorpolitie.ogv",
        "url_respaldo": "https://web.archive.org/web/20260623005929id_/https://upload.wikimedia.org/wikipedia/commons/9/97/Oefeningen_van_de_Rotterdamse_motorpolitie.ogv",
        "banco": "Wikimedia Commons",
        "autor": "Polygoon Hollands Nieuws (archivo)",
        "licencia": "CC BY-SA 3.0",
        "descripcion": "Motociclistas en vía urbana",
    },
    {
        "slug": "calle25-avenida2n",
        "url": "https://upload.wikimedia.org/wikipedia/commons/c/c6/Saigon_traffic-oVbn3HeLDA0.webm",
        "url_respaldo": "https://web.archive.org/web/20251126062808id_/https://upload.wikimedia.org/wikipedia/commons/c/c6/Saigon_traffic-oVbn3HeLDA0.webm",
        "banco": "Wikimedia Commons",
        "autor": "Karel Bilek",
        "licencia": "CC BY-SA 4.0",
        "descripcion": "Tráfico denso en avenida urbana",
    },
    {
        "slug": "calle6-carrera29",
        "url": "https://upload.wikimedia.org/wikipedia/commons/1/18/Intersection_Pie-IX-Sherbrooke.webm",
        "url_respaldo": "https://web.archive.org/web/20250804212007id_/https://upload.wikimedia.org/wikipedia/commons/1/18/Intersection_Pie-IX-Sherbrooke.webm",
        "banco": "Wikimedia Commons",
        "autor": "Thomas1313",
        "licencia": "CC BY-SA 4.0",
        "descripcion": "Intersección urbana (clip alterno mientras llega el clip dedicado)",
    },
]

MINIMO_CLIPS = 3


def _extension_de_url(url: str) -> str:
    """Extensión REAL del recurso (WR-01): .ogv/.webm de Wikimedia, .mp4 del plan B."""
    ruta = url.split("?", 1)[0].lower()
    for extension in (".ogv", ".webm", ".mp4"):
        if ruta.endswith(extension):
            return extension
    return ".mp4"


def _nombre_archivo(slug: str) -> str:
    """Nombre histórico {slug}.mp4: solo aplica al plan B --desde-carpeta (MP4
    legítimos) y a clips antiguos por migrar (WR-01)."""
    return f"{slug}.mp4"


def _firma_valida(archivo: Path, extension: str) -> bool:
    """WR-02: valida los primeros bytes contra la firma del contenedor esperado.

    - WebM/Matroska (EBML): 1A 45 DF A3
    - Ogg (.ogv/Theora):    "OggS"
    - MP4 (ISO BMFF):       "ftyp" en el offset 4
    Una página HTML de error del espejo no pasa ninguna firma.
    """
    try:
        with archivo.open("rb") as contenido:
            cabecera = contenido.read(12)
    except OSError:
        return False
    if len(cabecera) < 4:
        return False
    if extension == ".webm":
        return cabecera[:4] == b"\x1a\x45\xdf\xa3"
    if extension == ".ogv":
        return cabecera[:4] == b"OggS"
    if extension == ".mp4":
        return cabecera[4:8] == b"ftyp"
    return False


def _descargar(url: str, destino: Path, reintentos: int = 3) -> bool:
    """Descarga `url` a `destino` con reintentos espaciados (rate-limit 429).

    WR-02: solo cuenta como éxito un archivo no vacío con la firma binaria del
    contenedor esperado; cualquier otra cosa se borra y se reintenta (igual que
    una excepción) para que una página de error nunca quede "descargada".
    """
    extension = _extension_de_url(url)
    for intento in range(1, reintentos + 1):
        valido = False
        try:
            peticion = urllib.request.Request(
                url,
                headers={"User-Agent": "cali-previene/0.1 (clips de demostración; descarga única)"},
            )
            with urllib.request.urlopen(peticion, timeout=300) as respuesta, destino.open("wb") as salida:
                shutil.copyfileobj(respuesta, salida)
            valido = destino.stat().st_size > 0 and _firma_valida(destino, extension)
            if not valido:
                print("  ✗ El contenido descargado no es un video válido (firma binaria); se descarta")
        except Exception as error:  # urllib lanza URLError/HTTPError/socket.*: reportar y continuar
            print(f"  … intento {intento} falló ({error})")
        if destino.exists() and not valido:
            destino.unlink(missing_ok=True)
        if valido:
            return True
        if intento < reintentos:
            pausa = 30 * intento
            print(f"  … reintentando en {pausa}s")
            time.sleep(pausa)
        else:
            print(f"  ✗ Falló la descarga tras {reintentos} intentos")
    return False


def _copiar_desde_carpeta(carpeta: Path, clip: dict) -> bool:
    """Plan B: copia el primer .mp4 VÁLIDO de `carpeta` con el nombre del slug (WR-02)."""
    for candidato in sorted(carpeta.glob("*.mp4")):
        if candidato.stat().st_size > 0 and _firma_valida(candidato, ".mp4"):
            destino = DESTINO / _nombre_archivo(clip["slug"])
            shutil.copyfile(candidato, destino)
            print(f"  ✓ Copiado desde carpeta local: {candidato.name} → {destino.name}")
            return True
    print(f"  ✗ No hay .mp4 válidos disponibles en {carpeta}")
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
        extension = _extension_de_url(clip["url"])
        destino = DESTINO / f"{slug}{extension}"
        heredado = DESTINO / _nombre_archivo(slug)  # {slug}.mp4: nombre histórico

        if destino.exists() and destino.stat().st_size > 0:
            if _firma_valida(destino, extension):
                print(f"✓ {destino.name} ya existe (idempotente — no re-descarga)")
                exitosos += 1
                continue
            destino.unlink()
            print(f"✗ {destino.name} tenía contenido inválido; se borra y re-descarga")

        # WR-01: clips guardados antes como {slug}.mp4 — migrarlos (renombrar)
        # si el contenido corresponde a la extensión real; conservarlos si son
        # .mp4 legítimos del plan B; borrarlos solo si el contenido es inválido.
        if heredado.exists() and heredado != destino and heredado.stat().st_size > 0:
            if _firma_valida(heredado, extension):
                heredado.replace(destino)
                print(f"✓ {heredado.name} → {destino.name} (extensión real del contenido)")
                exitosos += 1
                continue
            if _firma_valida(heredado, ".mp4"):
                print(f"✓ {heredado.name} ya existe (.mp4 legítimo del plan B --desde-carpeta)")
                exitosos += 1
                continue
            heredado.unlink()
            print(f"✗ {heredado.name} tenía contenido inválido; se borra y re-descarga")

        print(f"↓ Descargando clip para {slug} — {clip['descripcion']}")
        if argumentos.desde_carpeta is not None:
            ok = _copiar_desde_carpeta(argumentos.desde_carpeta, clip)
        else:
            ok = _descargar(clip["url"], destino)
            if not ok and clip.get("url_respaldo"):
                # Espejo de Wayback Machine: mismo archivo, otro host — evita
                # el rate-limit de upload.wikimedia.org (HTTP 429).
                print("  … probando espejo de Wayback Machine")
                ok = _descargar(clip["url_respaldo"], destino, reintentos=2)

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
