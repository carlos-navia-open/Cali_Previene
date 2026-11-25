# Clips de demostración

Los clips que se muestran en el reproductor de video son **material de
demostración** de bancos libres de derechos: NO son grabaciones de las
intersecciones SAST y NO se versionan en el repositorio (D-21/D-24).

> ⚠ Ley 1581 de 2012 (habeas data): todos los clips provienen de bancos con
> licencia libre y muestran tráfico urbano en espacio público. El rótulo
> "CLIP DE DEMOSTRACIÓN" dentro del reproductor se implementa en Fase 3
> (D-10); esta página acredita la fuente de cada archivo.

## Descarga

```powershell
uv run python scripts/descargar_clips.py
```

El script es **idempotente** (no re-descarga lo que ya existe) y descarga los
videos hacia `backend/static/clips/` con nombres fijos que coinciden con el
mapeo de `video_url` de los eventos (`{slug}{extensión}`, donde la extensión
es la REAL del recurso — `.ogv`/`.webm` de Wikimedia; `.mp4` solo en el plan
B — D-22/D-23).

Al descargar, el script imprime por pantalla la acreditación de cada clip
(banco, autor, licencia, URL) para pegarla en la tabla de abajo.

## Plan B: `--desde-carpeta`

Si una URL pública falla (rate-limit HTTP 429, cambio de firma del CDN, etc.):

1. Descargue a mano 3–5 videos cortos de tráfico urbano desde los bancos
   indicados abajo (o cualquier banco libre de derechos).
2. Ejecute:

```powershell
uv run python scripts/descargar_clips.py --desde-carpeta C:\ruta\de\los\mp4
```

El script copia los `.mp4` disponibles y los renombra según el mismo mapeo
fijo por intersección. Sale con código distinto de 0 si quedan menos de 3
clips (el mínimo para la demo).

## Acreditación por clip (D-21)

> **Hallazgo UAT fase 03 (tests 1–2, 2026-11-24):** los contenedores originales
d e Wikimedia (`.ogv` Theora, `.webm` VP8/VP9) NO abren en el demuxer del
navegador de la usuaria (`DEMUXER_ERROR_COULD_NOT_OPEN`; los `.ogv` abren sin
pistas de video, 0×0). Los 5 clips se **transcodificaron a
`.mp4` H.264/AAC** (`ffmpeg -c:v libx264 -crf 23 -vf scale=-2:480
-movflags +faststart -c:a aac -b:a 96k`), formato que reproduce cualquier
navegador. La tabla acredita la **obra original** de Wikimedia: el mp4 servido
es una obra derivada y comparte la misma licencia CC BY-SA.

| Archivo servido (slug + .mp4) | Original (Wikimedia) | Intersección | Banco | Autor | Licencia | URL |
|---|---|---|---|---|---|---|
| `carrera56-calle9.mp4` | `A_intersection_with_traffic_in_Chiang_Mai,_Thailand.ogv` | Carrera 56 - Calle 9 | Wikimedia Commons | Amada44 | CC BY-SA 4.0 | [Original](https://commons.wikimedia.org/wiki/File:A_intersection_with_traffic_in_Chiang_Mai,_Thailand.ogv) |
| `calle5-carrera80.mp4` | `Intersection_Pie-IX-Sherbrooke.webm` | Calle 5 - Carrera 80 | Wikimedia Commons | Thomas1313 | CC BY-SA 4.0 | [Original](https://commons.wikimedia.org/wiki/File:Intersection_Pie-IX-Sherbrooke.webm) |
| `calle9-carrera50.mp4` | `Oefeningen_van_de_Rotterdamse_motorpolitie.ogv` | Calle 9 - Carrera 50 | Wikimedia Commons | Polygoon Hollands Nieuws (archivo) | CC BY-SA 3.0 | [Original](https://commons.wikimedia.org/wiki/File:Oefeningen_van_de_Rotterdamse_motorpolitie.ogv) |
| `calle25-avenida2n.mp4` | `Saigon_traffic-oVbn3HeLDA0.webm` | Calle 25 - Avenida 2N | Wikimedia Commons | Karel Bilek | CC BY-SA 4.0 | [Original](https://commons.wikimedia.org/wiki/File:Saigon_traffic-oVbn3HeLDA0.webm) |
| `calle6-carrera29.mp4` | `Intersection_Pie-IX-Sherbrooke.webm` | Calle 6 - Carrera 29 | Wikimedia Commons | Thomas1313 | CC BY-SA 4.0 | [Original](https://commons.wikimedia.org/wiki/File:Intersection_Pie-IX-Sherbrooke.webm) (clip alterno mientras llega el dedicado) |

> ⚠ Licencias CC BY-SA: la atribución de esta tabla es obligatoria y la
> obra derivada (el clip servido por la app) comparte la misma licencia.
> Si la tesis exige licencias más permisivas, reemplazar por clips CC0/Pexels
> y actualizar esta tabla (el script y el mapeo no cambian).

## URL de servicio (contrato único, G-01-13)

La `video_url` de cada evento es **`/media/clips/{slug}{extensión}`** y el
montaje `/media` de FastAPI sirve la carpeta `backend/static/` — el árbol de
URLs espeja el árbol de disco:

```
URL     /media/clips/{slug}{extensión}
Disco   backend/static/clips/{slug}{extensión}
```

La ruta de disco `backend/static/clips/` **NO forma parte de la URL**: el
segmento `clips` de la URL corresponde con la carpeta real y no se duplica.
Existe UNA sola ruta por clip (no debe añadirse un montaje anidado que
sirva el mismo archivo en otra forma, p. ej. `/media/{archivo}`).

Comprobación en vivo de cada clip (con el servidor levantado, p. ej.
`uv run --directory backend fastapi dev --port 8000`):

```powershell
# Con curl.exe (Windows trae uno nativo):
curl.exe -s -o NUL -w "%{http_code} %{content_type}" "http://localhost:8000/media/clips/carrera56-calle9.ogv"
# Esperado por cada archivo de backend/static/clips: 200 video/...

# O con Invoke-WebRequest:
Invoke-WebRequest "http://localhost:8000/media/clips/carrera56-calle9.ogv" -Method Head
# Esperado: StatusCode 200 y Content-Type que empieza por "video/"
```

Si una URL responde 404 o sirve `text/html` (el catch-all del SPA), el
montaje quedó apuntando a la carpeta equivocada — regresión del hallazgo
G-01-13.

> ℹ **Espejos de descarga:** cuando `upload.wikimedia.org` aplica rate-limit
> (HTTP 429), el script usa automáticamente el espejo de Wayback Machine del
> mismo archivo (patrón `id_`, archivo original íntegro). La acreditación
> sigue siendo la del banco original de la tabla.

## Criterio de elección de los clips (D-08)

Escenas de vía con **al menos ~10 segundos de contexto previo** al conflicto:
el reproductor de la Fase 3 necesita mostrar la aproximación completa del
actor vulnerable antes del casi-accidente para que la decisión esté
informada.

## Verificación

```powershell
# Al menos 3 archivos .mp4/.ogv/.webm en backend/static/clips/
Get-ChildItem backend\static\clips
```

Los formatos `.mp4` (H.264/AAC) funcionan en cualquier navegador moderno (el
`<video>` de Fase 3 los reproduce sin plugins). Los originales `.ogv`/`.webm`
de Wikimedia NO son confiables en todos los Chromium (hallazgo UAT fase 03):
si se reemplaza un clip, transcodifíquelo a mp4 H.264 con faststart.
