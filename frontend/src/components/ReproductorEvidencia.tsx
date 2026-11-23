import { useEffect, useRef, useState } from "react";

interface ReproductorEvidenciaProps {
  videoUrl: string | null;
}

const VELOCIDADES = [
  { valor: 1, etiqueta: "1×" },
  { valor: 0.5, etiqueta: "0,5×" },
  { valor: 0.25, etiqueta: "0,25×" },
] as const;

/**
 * Reproductor de evidencia embebido (VIDEO-01..03, D-03): `<video>` nativo
 * con `controls` + botones de velocidad 1× / 0,5× / 0,25× (coma decimal) que
 * asignan `playbackRate` por ref — NUNCA `play()` programático (Pitfall 3:
 * controles nativos bastan y jsdom no implementa el pipeline de medios).
 * SIN cuadro a cuadro (D-03). El rótulo largo de demostración acompaña
 * SIEMPRE al video (VIDEO-02); sin clip → aviso en el marco (D-07) y el
 * resto del flujo sigue operativo. La fuente es SIEMPRE la video_url
 * recibida por referencia (VIDEO-03) — cero literales de fuente aquí.
 */
export default function ReproductorEvidencia({ videoUrl }: ReproductorEvidenciaProps) {
  const videoRef = useRef<HTMLVideoElement>(null);
  // El botón activo (invertido + aria-pressed) vive en estado: la asignación
  // del ref sola no re-renderiza.
  const [velocidad, setVelocidad] = useState(1);

  useEffect(() => {
    // Cambio de evento/clip o de velocidad: aplicar al elemento real.
    if (videoRef.current) videoRef.current.playbackRate = velocidad;
  }, [videoUrl, velocidad]);

  return (
    <div>
      {videoUrl ? (
        <div className="cp-video-marco cp-video-grande" data-testid="video-evidencia">
          <video ref={videoRef} src={videoUrl} controls preload="metadata" />
          <span className="cp-video-marca-larga">
            CLIP DE DEMOSTRACIÓN — no corresponde al evento real
          </span>
        </div>
      ) : (
        <div className="cp-video-ausente cp-video-grande" data-testid="video-ausente">
          Video no disponible para este evento
        </div>
      )}
      {videoUrl && (
        <>
          <div className="cp-velocidades" role="group" aria-label="Velocidad de reproducción">
            <span className="cp-velocidades-etiqueta">Velocidad:</span>
            {VELOCIDADES.map(({ valor, etiqueta }) => (
              <button
                key={etiqueta}
                type="button"
                className="cp-velocidad"
                aria-pressed={velocidad === valor}
                onClick={() => setVelocidad(valor)}
                title="Reproduzca el video más lento para observar el detalle del casi-accidente."
              >
                {etiqueta}
              </button>
            ))}
          </div>
          <p className="cp-nota-video">
            El clip muestra los ~10 segundos anteriores al casi-accidente para evidenciar la posible causa.
          </p>
        </>
      )}
    </div>
  );
}
