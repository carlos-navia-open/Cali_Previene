import { Col, Form, Row } from "react-bootstrap";
import type { ActorVialCatalogo, FranjaValor, InterseccionCatalogo } from "../api/cliente";

// IN-04: la unión de franjas vive en la frontera API (cliente.ts) y se
// reexporta aquí para los consumidores existentes.
export type { FranjaValor };

/** Franjas del contrato visual (D-10): mañana 6–12, tarde 12–18, noche 18–6. */
const FRANJAS_UI: ReadonlyArray<{ valor: FranjaValor; etiqueta: string }> = [
  { valor: "manana", etiqueta: "Mañana (6–12 h)" },
  { valor: "tarde", etiqueta: "Tarde (12–18 h)" },
  { valor: "noche", etiqueta: "Noche (18–6 h)" },
];

export interface FiltrosTableroProps {
  intersecciones: InterseccionCatalogo[];
  actores: ActorVialCatalogo[];
  interseccionId: number | null;
  actorId: number | null;
  franja: FranjaValor | null;
  /** D-17: filtro rápido de pendientes (chip funcional, copy bloqueado). */
  soloSinDecision: boolean;
  onInterseccion: (id: number | null) => void;
  onActor: (id: number | null) => void;
  onFranja: (franja: FranjaValor | null) => void;
  onSoloSinDecision: (activo: boolean) => void;
}

/**
 * Filtros grandes y simples del tablero (PRIOR-03, D-10; UI-SPEC paso 5):
 * intersección, actor vial y franja horaria, más el filtro rápido "Solo sin
 * decisión" (D-17). Al filtrar, el orden interno es SIEMPRE la cascada
 * (D-02). El selector de mes vive en el ENCABEZADO del tablero (UI-SPEC
 * paso 2), no en esta fila.
 */
export default function FiltrosTablero({
  intersecciones,
  actores,
  interseccionId,
  actorId,
  franja,
  soloSinDecision,
  onInterseccion,
  onActor,
  onFranja,
  onSoloSinDecision,
}: FiltrosTableroProps) {
  return (
    <Row className="g-3 mb-3" data-testid="filtros-tablero">
      <Col md={3}>
        <Form.Label className="small fw-semibold" htmlFor="filtro-interseccion">
          Intersección
        </Form.Label>
        <Form.Select
          id="filtro-interseccion"
          value={interseccionId ?? ""}
          onChange={(e) => onInterseccion(e.target.value === "" ? null : Number(e.target.value))}
        >
          <option value="">Todas las intersecciones</option>
          {intersecciones.map((i) => (
            <option key={i.id} value={i.id}>
              {i.nombre}
            </option>
          ))}
        </Form.Select>
      </Col>
      <Col md={3}>
        <Form.Label className="small fw-semibold" htmlFor="filtro-actor">
          Actor vial
        </Form.Label>
        <Form.Select
          id="filtro-actor"
          value={actorId ?? ""}
          onChange={(e) => onActor(e.target.value === "" ? null : Number(e.target.value))}
        >
          <option value="">Todos los actores</option>
          {actores.map((a) => (
            <option key={a.id} value={a.id}>
              {a.nombre}
            </option>
          ))}
        </Form.Select>
      </Col>
      <Col md={3}>
        <Form.Label className="small fw-semibold" htmlFor="filtro-franja">
          Franja horaria
        </Form.Label>
        <Form.Select
          id="filtro-franja"
          value={franja ?? ""}
          onChange={(e) => onFranja(e.target.value === "" ? null : (e.target.value as FranjaValor))}
        >
          <option value="">Todo el día</option>
          {FRANJAS_UI.map((f) => (
            <option key={f.valor} value={f.valor}>
              {f.etiqueta}
            </option>
          ))}
        </Form.Select>
      </Col>
      <Col md={3} className="d-flex align-items-end">
        <button
          type="button"
          className={`cp-filtro-rapido${soloSinDecision ? " on" : ""}`}
          aria-pressed={soloSinDecision}
          onClick={() => onSoloSinDecision(!soloSinDecision)}
        >
          Solo sin decisión
        </button>
      </Col>
    </Row>
  );
}
