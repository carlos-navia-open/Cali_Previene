import type { Recomendacion } from "../api/cliente";

interface TarjetaRecomendacionProps {
  recomendacion: Recomendacion;
  elegida: boolean;
  enElegir: (recomendacion: Recomendacion) => void;
}

/**
 * Tarjeta de recomendación (REC-02 + D-14, sketch 006): título, tipo de
 * intervención, descripción clara (lenguaje no técnico), responsable típico,
 * plazo típico, prerrequisitos y marca de apoyo externo cuando aplica
 * (D-09). "Elegir esta recomendación" marca la tarjeta (borde teal) y NUNCA
 * prellena el formulario (D-10) — los valores típicos son solo referencia.
 */
export default function TarjetaRecomendacion({
  recomendacion,
  elegida,
  enElegir,
}: TarjetaRecomendacionProps) {
  return (
    <article className={`cp-sugcard${elegida ? " sel" : ""}`}>
      <div className="cp-sugcard-top">
        <h3>{recomendacion.titulo}</h3>
        <span className="cp-tipo-intervencion">{recomendacion.tipo_intervencion}</span>
      </div>
      <p className="cp-sugcard-descripcion">{recomendacion.descripcion}</p>
      <dl className="cp-sugcard-datos">
        <div>
          <dt>Riesgo que ataca</dt>
          <dd>{recomendacion.riesgo_que_ataca}</dd>
        </div>
        <div>
          <dt>Responsable típico</dt>
          <dd>{recomendacion.responsable_tipico}</dd>
        </div>
        <div>
          <dt>Plazo típico</dt>
          <dd>{recomendacion.plazo_tipico}</dd>
        </div>
        <div>
          <dt>Prerrequisitos</dt>
          <dd>{recomendacion.prerrequisitos}</dd>
        </div>
      </dl>
      {recomendacion.requiere_apoyo_externo && (
        <p className="cp-apoyo-externo">
          Requiere apoyo externo — se registra nombre/cargo/institución al decidir
        </p>
      )}
      <button
        type="button"
        className="cp-btn-elegir"
        aria-pressed={elegida}
        onClick={() => enElegir(recomendacion)}
      >
        Elegir esta recomendación
      </button>
    </article>
  );
}
