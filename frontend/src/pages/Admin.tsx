import { Alert, Button, Card, Col, Container, Form, Row, Spinner } from "react-bootstrap";
import { useEffect, useState } from "react";
import {
  EstadoIngesta,
  ParametrosBandas,
  cargarDatosDemostracion,
  guardarParametrosBandas,
  obtenerEstadoIngesta,
  obtenerParametrosBandas,
  purgarDatosSimulados,
  recargarDatosSimulados,
} from "../api/cliente";
import ConfirmacionAccion from "../components/ConfirmacionAccion";

type EstadoCarga = "inactivo" | "cargando" | "exito" | "error";

/**
 * WR-03: borrador de los umbrales como TEXTO tal como se escribe — un campo
 * vacío o con valor no numérico NO viaja al PUT como 0/NaN (Number("") === 0
 * y Number("1,5") === NaN → JSON null → 422 con mensaje confuso). El
 * guardado parsea y valida en el cliente antes de enviar.
 */
type BorradorUmbrales = { critico_max: string; alto_max: string };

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
  // COMP-03 (Fase 4): umbrales de bandas editables sin tocar código.
  const [umbrales, setUmbrales] = useState<ParametrosBandas | null>(null);
  const [borradorUmbrales, setBorradorUmbrales] = useState<BorradorUmbrales | null>(null);
  const [cargaUmbrales, setCargaUmbrales] = useState<EstadoCarga>("inactivo");
  const [exitoUmbrales, setExitoUmbrales] = useState<string | null>(null);
  const [errorUmbrales, setErrorUmbrales] = useState<string | null>(null);

  useEffect(() => {
    obtenerEstadoIngesta()
      .then(setEstado)
      .catch((error: Error) => setMensajeError(error.message));
    // COMP-03: lectura inicial de los umbrales vigentes (fila única de BD).
    obtenerParametrosBandas()
      .then(setUmbrales)
      .catch((error: Error) => setErrorUmbrales(error.message));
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

  /**
   * WR-03: el cambio de un umbral queda en el BORRADOR de texto — los
   * valores no numéricos (campo vacío, coma decimal es-CO) no se mandan
   * jamás al PUT; se avisa en el cliente.
   */
  function cambiarUmbral(campo: "critico_max" | "alto_max", valor: string): void {
    setBorradorUmbrales((b) => ({
      critico_max: b?.critico_max ?? String(umbrales?.critico_max ?? ""),
      alto_max: b?.alto_max ?? String(umbrales?.alto_max ?? ""),
      [campo]: valor,
    }));
  }

  /** Guarda los umbrales (PUT) — la validación 0 < X < Y vive server-side. */
  async function guardarUmbrales(): Promise<void> {
    if (umbrales === null) return;
    // WR-03: campo vacío o no numérico → mensaje propio del cliente SIN
    // hacer el PUT (el 422 del backend no explica lo que el usuario ve).
    const critico =
      borradorUmbrales === null ? umbrales.critico_max : Number(borradorUmbrales.critico_max);
    const alto =
      borradorUmbrales === null ? umbrales.alto_max : Number(borradorUmbrales.alto_max);
    if (!Number.isFinite(critico) || !Number.isFinite(alto)) {
      setErrorUmbrales(
        "Escriba los dos umbrales en segundos, con punto decimal (p. ej. 1.5): ningún campo puede quedar vacío.",
      );
      setCargaUmbrales("error");
      return;
    }
    setCargaUmbrales("cargando");
    setErrorUmbrales(null);
    setExitoUmbrales(null);
    try {
      setUmbrales(
        await guardarParametrosBandas({ ...umbrales, critico_max: critico, alto_max: alto }),
      );
      setExitoUmbrales("Umbrales guardados ✓");
      setCargaUmbrales("exito");
      setBorradorUmbrales(null);
    } catch (error) {
      // 422 del validador (0 < crítico < alto) u otro: mensaje operable SIN
      // desmontar la sección ni perder los valores escritos.
      setErrorUmbrales((error as Error).message);
      setCargaUmbrales("error");
    }
  }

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

          {/* COMP-03 (Fase 4): umbrales de bandas — operable por ENRUTA sin
              tocar código (D-16/D-17, alcance global). */}
          <Card className="shadow-sm mb-3" data-testid="card-umbrales">
            <Card.Body>
              <Card.Title>Bandas de severidad (PET)</Card.Title>
              <Card.Text>
                Estos umbrales aplican a todo el tablero y al comparativo.
              </Card.Text>
              {errorUmbrales && (
                <Alert variant="danger" role="alert" data-testid="error-umbrales">
                  {errorUmbrales}
                </Alert>
              )}
              {exitoUmbrales && (
                <Alert variant="success" role="status" data-testid="exito-umbrales">
                  {exitoUmbrales}
                </Alert>
              )}
              {umbrales === null && cargaUmbrales !== "exito" ? (
                <p className="text-body-secondary mb-0">
                  {errorUmbrales ? "" : "Consultando umbrales…"}
                </p>
              ) : (
                <>
                  <Row className="g-3">
                    <Col md={4}>
                      <Form.Label className="small fw-semibold" htmlFor="umbral-critico">
                        {/* Etiquetas con coma decimal es-CO (formatoPet). */}
                        Crítico: menos de {umbrales?.critico_max.toFixed(2).replace(".", ",")} s
                      </Form.Label>
                      <Form.Control
                        id="umbral-critico"
                        type="number"
                        step="0.1"
                        min="0.1"
                        value={borradorUmbrales?.critico_max ?? umbrales?.critico_max ?? ""}
                        onChange={(e) => cambiarUmbral("critico_max", e.target.value)}
                      />
                    </Col>
                    <Col md={4}>
                      <Form.Label className="small fw-semibold" htmlFor="umbral-alto">
                        Alto: de {umbrales?.critico_max.toFixed(2).replace(".", ",")} a{" "}
                        {umbrales?.alto_max.toFixed(2).replace(".", ",")} s
                      </Form.Label>
                      <Form.Control
                        id="umbral-alto"
                        type="number"
                        step="0.1"
                        min="0.1"
                        value={borradorUmbrales?.alto_max ?? umbrales?.alto_max ?? ""}
                        onChange={(e) => cambiarUmbral("alto_max", e.target.value)}
                      />
                    </Col>
                    <Col md={4}>
                      <Form.Label className="small fw-semibold">
                        Moderado: {umbrales?.alto_max.toFixed(2).replace(".", ",")} s o más
                      </Form.Label>
                      <p className="cp-hint mb-0">Sin tope superior.</p>
                    </Col>
                  </Row>
                  <p className="cp-hint mt-2 mb-0" data-testid="nota-congelacion">
                    Los umbrales nuevos aplican a los eventos que lleguen después:
                    los eventos ya clasificados conservan su banda original. El
                    comparativo recalcula ambas ventanas con los umbrales vigentes
                    para comparar con la misma vara.
                  </p>
                  <p className="cp-hint" data-testid="nota-tope">
                    El tope de 5 s del moderado queda por validar con el
                    Observatorio/ENRUTA.
                  </p>
                  <Button
                    variant="primary"
                    className="cp-btn-registrar"
                    onClick={() => void guardarUmbrales()}
                    disabled={cargaUmbrales === "cargando"}
                  >
                    {cargaUmbrales === "cargando" ? (
                      <>
                        <Spinner as="span" size="sm" className="me-2" aria-hidden="true" />
                        Guardando…
                      </>
                    ) : (
                      "Guardar umbrales"
                    )}
                  </Button>
                </>
              )}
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
