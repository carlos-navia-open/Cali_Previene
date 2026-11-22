import { Card, Col, Row, Spinner } from "react-bootstrap";
import type { Indicadores } from "../api/cliente";
import { etiquetaFranja, formatoPet } from "../utils/formato";

const TITULOS = {
  criticos: "Eventos críticos del mes (PET < 1 s)",
  petMinimo: "PET mínimo del mes",
  interseccion: "Intersección más crítica",
  motociclistas: "Eventos con motociclista",
} as const;

/**
 * "Resumen de indicadores del mes" (D-16, UI-SPEC paso 3): fila de 4
 * tarjetas (2×2 en móvil) + chip de franja crítica (D-11, paso 4). Los
 * valores los calcula el servidor con los MISMOS filtros de la lista —
 * sin datos, la tarjeta muestra "—" (null ≠ cero, D-12).
 */
export default function IndicadoresMes({
  indicadores,
  cargando,
  etiquetaMes,
}: {
  indicadores: Indicadores | null;
  cargando: boolean;
  /** IN-03: pill del mes junto al título (UI-SPEC paso 3). */
  etiquetaMes: string | null;
}) {
  return (
    <section className="mb-4" data-testid="indicadores-mes">
      <h2 className="h5 mb-3">
        Resumen de indicadores del mes
        {etiquetaMes !== null && (
          <span
            className="badge rounded-pill text-bg-light border ms-2 align-middle"
            data-testid="pill-mes"
          >
            {etiquetaMes}
          </span>
        )}
      </h2>
      {cargando && (
        <div role="status" className="text-muted mb-2">
          <Spinner animation="border" size="sm" /> Cargando eventos…
        </div>
      )}
      {!cargando && indicadores !== null && (
        <>
          <Row xs={2} md={4} className="g-3">
            <Col>
              <Card className="h-100">
                <Card.Body>
                  <div className="text-muted small">{TITULOS.criticos}</div>
                  <div className="fs-4 fw-bold">
                    {indicadores.eventos_criticos ?? "—"}
                  </div>
                </Card.Body>
              </Card>
            </Col>
            <Col>
              <Card className="h-100">
                <Card.Body>
                  <div className="text-muted small">{TITULOS.petMinimo}</div>
                  <div className="fs-4 fw-bold">
                    {indicadores.pet_minimo === null ? "—" : formatoPet(indicadores.pet_minimo)}
                  </div>
                </Card.Body>
              </Card>
            </Col>
            <Col>
              <Card className="h-100">
                <Card.Body>
                  <div className="text-muted small">{TITULOS.interseccion}</div>
                  <div className="fw-semibold">
                    {indicadores.interseccion_mas_critica === null
                      ? "—"
                      : indicadores.interseccion_mas_critica.nombre}
                  </div>
                </Card.Body>
              </Card>
            </Col>
            <Col>
              <Card className="h-100">
                <Card.Body>
                  <div className="text-muted small">{TITULOS.motociclistas}</div>
                  <div className="fs-4 fw-bold">
                    {indicadores.eventos_con_motociclista ?? "—"}
                  </div>
                </Card.Body>
              </Card>
            </Col>
          </Row>
          {/* D-11: un dato, texto destacado, sin gráficas ni mini-barras. */}
          {indicadores.franja_critica !== null && (
            <div
              className="mt-3 d-inline-block border rounded px-3 py-1"
              data-testid="franja-critica"
            >
              Franja más crítica:{" "}
              <strong>
                {etiquetaFranja(indicadores.franja_critica.franja)}{" "}
                ({indicadores.franja_critica.rango})
              </strong>
            </div>
          )}
        </>
      )}
    </section>
  );
}
