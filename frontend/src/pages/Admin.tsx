import { Alert, Button, Card, Col, Container, Row, Spinner } from "react-bootstrap";
import { useEffect, useState } from "react";
import {
  EstadoIngesta,
  cargarDatosDemostracion,
  obtenerEstadoIngesta,
  purgarDatosSimulados,
  recargarDatosSimulados,
} from "../api/cliente";
import ConfirmacionAccion from "../components/ConfirmacionAccion";

type EstadoCarga = "inactivo" | "cargando" | "exito" | "error";

function formatearFecha(valor: string | null): string {
  if (!valor) return "—";
  return valor.slice(0, 10);
}

/**
 * Página de administración (D-13/D-14/D-20): el ciclo completo de ingesta
 * (cargar, purgar, recargar) operable desde el navegador sin terminal, con
 * confirmación para la purga (operación destructiva) y resumen de estado.
 * La interfaz consume la misma API sin saber qué fuente opera (DATA-03):
 * sin banner global ni etiqueta por evento — la marcación vive en BD y API (D-09).
 */
export default function Admin() {
  const [estado, setEstado] = useState<EstadoIngesta | null>(null);
  const [carga, setCarga] = useState<EstadoCarga>("inactivo");
  const [mensajeExito, setMensajeExito] = useState<string | null>(null);
  const [mensajeError, setMensajeError] = useState<string | null>(null);
  const [confirmarPurga, setConfirmarPurga] = useState(false);

  useEffect(() => {
    obtenerEstadoIngesta()
      .then(setEstado)
      .catch((error: Error) => setMensajeError(error.message));
  }, []);

  async function ejecutar(accion: () => Promise<EstadoIngesta>, exito: string): Promise<void> {
    setCarga("cargando");
    setMensajeError(null);
    setMensajeExito(null);
    try {
      setEstado(await accion());
      setMensajeExito(exito);
      setCarga("exito");
    } catch (error) {
      setMensajeError((error as Error).message);
      setCarga("error");
      // El resumen conserva el último estado válido (no se borra `estado`).
    }
  }

  const yaCargada = (estado?.total_eventos ?? 0) > 0;
  const ocupada = carga === "cargando";

  return (
    <Container>
      <Row className="justify-content-center">
        <Col lg={8}>
          <h1 className="h3 mb-1">Administración de datos</h1>
          <p className="text-body-secondary">
            Carga los casi-accidentes de la Plataforma central CGM Cali y
            analítica de tráfico para usar la aplicación.
          </p>

          {mensajeError && (
            <Alert variant="danger" role="alert" data-testid="mensaje-error">
              {mensajeError}
            </Alert>
          )}
          {mensajeExito && (
            <Alert variant="success" role="status" data-testid="mensaje-exito">
              {mensajeExito}
            </Alert>
          )}

          <Card className="shadow-sm mb-3">
            <Card.Body>
              <Card.Title>Datos de demostración</Card.Title>
              <Card.Text>
                Eventos nearness simulados calibrados con los datos de ejemplo
                de la plataforma. La purga borra únicamente los datos
                simulados; los datos reales (cuando existan) no se tocan.
              </Card.Text>
              <div className="d-flex gap-2 flex-wrap">
                <Button
                  variant="primary"
                  onClick={() =>
                    ejecutar(cargarDatosDemostracion, "Datos cargados correctamente.")
                  }
                  disabled={ocupada}
                >
                  {ocupada ? (
                    <>
                      <Spinner as="span" size="sm" className="me-2" aria-hidden="true" />
                      Cargando…
                    </>
                  ) : (
                    "Cargar datos de demostración"
                  )}
                </Button>
                <Button
                  variant="outline-danger"
                  onClick={() => setConfirmarPurga(true)}
                  disabled={ocupada || !yaCargada}
                >
                  Purgar datos simulados
                </Button>
                <Button
                  variant="outline-primary"
                  onClick={() =>
                    ejecutar(recargarDatosSimulados, "Datos recargados correctamente.")
                  }
                  disabled={ocupada || !yaCargada}
                >
                  Recargar
                </Button>
              </div>
            </Card.Body>
          </Card>

          <Card className="shadow-sm">
            <Card.Body>
              <Card.Title>Estado de los datos</Card.Title>
              {estado ? (
                <dl className="row mb-0">
                  <dt className="col-6">Eventos en la base</dt>
                  <dd className="col-6" data-testid="total-eventos">
                    {estado.total_eventos}
                  </dd>
                  <dt className="col-6">Periodo cubierto</dt>
                  <dd className="col-6">
                    {formatearFecha(estado.periodo_inicio)} →{" "}
                    {formatearFecha(estado.periodo_fin)}
                  </dd>
                  <dt className="col-6">Fuente</dt>
                  <dd className="col-6">{estado.fuente ?? "—"}</dd>
                  <dt className="col-6">Última ingesta</dt>
                  <dd className="col-6">
                    {estado.ultima_ingesta
                      ? `${formatearFecha(estado.ultima_ingesta.fecha_ingesta)} · ${estado.ultima_ingesta.total_eventos} eventos`
                      : "—"}
                  </dd>
                </dl>
              ) : (
                <p className="text-body-secondary mb-0">Consultando estado…</p>
              )}
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <ConfirmacionAccion
        titulo="Purgar datos simulados"
        mensaje="Se eliminarán de la base todos los eventos simulados y los agregados cargados. Esta acción no se puede deshacer. ¿Desea continuar?"
        etiquetaConfirmar="Sí, purgar"
        variante="danger"
        abierto={confirmarPurga}
        enConfirmar={() => {
          setConfirmarPurga(false);
          void ejecutar(purgarDatosSimulados, "Datos simulados purgados.");
        }}
        enCancelar={() => setConfirmarPurga(false)}
      />
    </Container>
  );
}
