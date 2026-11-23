import type { CausaProbable } from "../api/cliente";

interface SelectorCausaProps {
  causas: CausaProbable[];
  causaActivaId: number | null;
  causaSugerida: CausaProbable | null;
  patronTexto: string;
  enSeleccionar: (causaId: number) => void;
}

/**
 * Selector de causa probable (D-11, sketch 006): chips del catálogo con la
 * causa sugerida resaltada y la palabra "Sugerida" SOLO sobre ese chip.
 * REGLA DE ORO validada con la usuaria: UN solo elemento marcado a la vez —
 * al marcar otra causa el resaltado y la palabra se mueven juntos. Bajo los
 * chips, la nota de referencia conserva la traza de la sugerencia (dos
 * variantes del copy bloqueado). Sin conteos en los chips. Los chips son
 * botones reales con aria-pressed (accesibilidad).
 */
export default function SelectorCausa({
  causas,
  causaActivaId,
  causaSugerida,
  patronTexto,
  enSeleccionar,
}: SelectorCausaProps) {
  const activa = causas.find((c) => c.id === causaActivaId) ?? null;

  return (
    <div>
      <span className="cp-pill cp-patron-mono">{patronTexto}</span>
      <h2 className="cp-seccion-titulo">
        <span className="cp-num-paso" aria-hidden="true">
          2
        </span>
        ¿Qué provocó el casi-accidente?
      </h2>
      <div className="cp-causas" role="group" aria-label="Causa probable">
        {causas.map((causa) => {
          const activaEsta = causa.id === causaActivaId;
          return (
            <button
              key={causa.id}
              type="button"
              className={`cp-cchip${activaEsta ? " on" : ""}`}
              aria-pressed={activaEsta}
              onClick={() => enSeleccionar(causa.id)}
            >
              {causa.nombre}
              {activaEsta && causaSugerida && causa.id === causaSugerida.id && (
                <span className="cp-tag-sug">Sugerida</span>
              )}
            </button>
          );
        })}
      </div>
      {activa && (
        <p className="cp-nota-sug">
          {causaSugerida && activa.id === causaSugerida.id ? (
            <>El sistema sugiere {activa.nombre} según el patrón del evento — ya está marcada.</>
          ) : (
            <>
              Marcaste {activa.nombre}. El sistema había sugerido {causaSugerida?.nombre} — queda
              como referencia en el registro de la decisión.
            </>
          )}
        </p>
      )}
    </div>
  );
}
