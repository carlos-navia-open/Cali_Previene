/**
 * Página /exportar (Fase 5, EXPORT-01..04; sketch 013 — 4 fichas).
 *
 * Visibilidad escalonada por rol (D-02 — lo prohibido ni aparece): Consulta
 * ve SOLO la Ficha 1; Decisión las Fichas 1–3; Administración las 4;
 * Operación NUNCA llega aquí (ni enlace ni ruta). Cada ficha tiene su PAR de
 * estados independiente (patrón de Admin.tsx): "Generando…" con girador
 * bloquea SOLO su botón; éxito/error con toasts (sketch 013).
 * La bitácora de descargas (D-10) va al pie SOLO para Administración.
 */
import { Alert, Button, Container, Form, Spinner, Table } from "react-bootstrap";
import Toast from "react-bootstrap/Toast";
import ToastContainer from "react-bootstrap/ToastContainer";
import { useCallback, useEffect, useState } from "react";
import {
  EventoLista,
  InterseccionCatalogo,
  listarBitacora,
  listarEventos,
  obtenerIntersecciones,
  PaginaBitacora,
  descargarComparativo,
  descargarCrudo,
  descargarFicha,
  descargarInforme,
} from "../api/cliente";
import type { RolUsuario } from "../api/cliente";
import { useSesion } from "../contexto/SesionContexto";
import { formatoFechaHora } from "../utils/formato";

/** Estados por ficha — un par independiente por documento (Admin.tsx). */
type EstadoFicha = "inactivo" | "generando" | "exito" | "error";

/** El catálogo de eventos existente lista eventos con su intersección. */
async function cargarEventosParaSelector(): Promise<{
  eventos: EventoLista[];
  total: number;
}> {
  const respuesta = await listarEventos({ limit: 1000 });
  return { eventos: respuesta.eventos, total: respuesta.total };
}

export default function Exportar() {
  const { sesion } = useSesion();
  const rol: RolUsuario | undefined = sesion?.rol;
  const puedeVerFicha = rol === "consulta" || rol === "decision" || rol === "administracion";
  const puedeVerInforme = rol === "decision" || rol === "administracion";
  const puedeVerComparativo = rol === "decision" || rol === "administracion";
  const puedeVerCrudo = rol === "administracion";
  const esAdministracion = rol === "administracion";

  // Catálogos de los selectores.
  const [eventos, setEventos] = useState<EventoLista[] | null>(null);
  const [totalEventos, setTotalEventos] = useState(0);
  const [nombresIntersecciones, setNombresIntersecciones] = useState<Record<number, string>>({});
  const [intervenciones, setIntervenciones] = useState<InterseccionCatalogo[]>([]);

  // Selección de cada ficha.
  const [eventoElegido, setEventoElegido] = useState<number | null>(null);
  // IN-12 de 05-REVIEW: fecha LOCAL (no UTC) — toISOString da el día
  // siguiente en Colombia (UTC-5) entre 19:00 y 24:00 locales. La locale
  // "en-CA" produce el formato YYYY-MM-DD que espera el input date.
  const hoyISO = new Date().toLocaleDateString("en-CA");
  const [desde, setDesde] = useState(`${new Date().getFullYear()}-01-01`);
  const [hasta, setHasta] = useState(hoyISO);
  const [interseccionElegida, setInterseccionElegida] = useState<number | null>(null);

  // Estados por ficha (independientes — las otras siguen operables).
  const [estadoFicha, setEstadoFicha] = useState<EstadoFicha>("inactivo");
  const [estadoInforme, setEstadoInforme] = useState<EstadoFicha>("inactivo");
  const [estadoComparativo, setEstadoComparativo] = useState<EstadoFicha>("inactivo");
  const [estadoCrudo, setEstadoCrudo] = useState<EstadoFicha>("inactivo");

  const [toast, setToast] = useState<{ tipo: "exito" | "error"; texto: string } | null>(null);

  // Bitácora (solo administración, D-10).
  const [bitacora, setBitacora] = useState<PaginaBitacora | null>(null);

  useEffect(() => {
    (async () => {
      try {
        const { eventos: lista, total } = await cargarEventosParaSelector();
        setEventos(lista);
        setTotalEventos(total);
        if (lista.length > 0) setEventoElegido(lista[0].id);
      } catch {
        setEventos([]);
      }
      try {
        // Nombres de intersección para el selector "EV-{id} · {nombre}" (C-2
        // solo cubre el detalle; el listado cronológico trae el id).
        const todas = await obtenerIntersecciones();
        const nombres: Record<number, string> = {};
        for (const interseccion of todas) nombres[interseccion.id] = interseccion.nombre;
        setNombresIntersecciones(nombres);
        if (puedeVerComparativo) setIntervenciones(todas);
      } catch {
        setIntervenciones([]);
      }
    })();
  }, [puedeVerComparativo]);

  const cargarBitacora = useCallback(async () => {
    if (!esAdministracion) return;
    try {
      setBitacora(await listarBitacora());
    } catch {
      setBitacora(null);
    }
  }, [esAdministracion]);

  useEffect(() => {
    void cargarBitacora();
  }, [cargarBitacora]);

  /** Envuelve la descarga: estado Generando… SOLO en su ficha + toasts. */
  async function ejecutar(
    ficha: "ficha" | "informe" | "comparativo" | "crudo",
    accion: () => Promise<void>,
  ) {
    const setters = {
      ficha: setEstadoFicha,
      informe: setEstadoInforme,
      comparativo: setEstadoComparativo,
      crudo: setEstadoCrudo,
    } as const;
    const setEstado = setters[ficha];
    setEstado("generando");
    setToast(null);
    try {
      await accion();
      setEstado("exito");
      setToast({ tipo: "exito", texto: "Documento generado." });
      // IN-02 de 05-REVIEW: la descarga acaba de crear una fila en la
      // bitácora (D-10) — se recarga para que aparezca sin reiniciar la página.
      if (esAdministracion) void cargarBitacora();
    } catch {
      setEstado("error");
      setToast({ tipo: "error", texto: "No se pudo generar el documento. Inténtelo de nuevo." });
    } finally {
      // El botón vuelve a "Descargar" tras el toast (éxito o error).
      window.setTimeout(() => setEstado("inactivo"), 1200);
    }
  }

  const ocupadaFicha = estadoFicha === "generando";
  const ocupadaInforme = estadoInforme === "generando";
  const ocupadaComparativo = estadoComparativo === "generando";
  const ocupadaCrudo = estadoCrudo === "generando";

  return (
    <Container fluid="lg" data-testid="pagina-exportar">
      <h1 className="h4 mb-1">Exportar documentos</h1>
      {/* D-15: banner de marca — copy bloqueado. */}
      <Alert variant="warning" className="cp-banner-simulados" data-testid="banner-simulados">
        Todos los documentos llevan la marca «DATOS SIMULADOS · PILOTO» en el
        encabezado.
      </Alert>

      <div className="cp-fichas-grid">
        {puedeVerFicha && (
          <div className="cp-ficha" data-testid="ficha-ficha">
            <div className="d-icono">🗂️</div>
            <h2 className="cp-ficha-titulo">Ficha PDF del caso</h2>
            <p className="cp-ficha-desc">
              Un caso completo: prioridad con evidencia, recomendación,
              decisión y estado.
            </p>
            <span className="d-formato">PDF</span>
            <Form.Group controlId="ficha-evento" className="mb-2">
              <Form.Label className="visually-hidden">Evento</Form.Label>
              <Form.Select
                value={eventoElegido ?? ""}
                onChange={(e) => setEventoElegido(Number(e.target.value))}
                disabled={eventos !== null && eventos.length === 0}
                data-testid="ficha-selector"
              >
                {eventos === null && <option>Cargando eventos…</option>}
                {eventos !== null && eventos.length === 0 && (
                  <option>No hay eventos disponibles para este documento.</option>
                )}
                {eventos !== null &&
                  eventos.map((evento) => (
                    <option key={evento.id} value={evento.id}>
                      EV-{evento.id} · {nombresIntersecciones[evento.interseccion_id] ?? `Intersección ${evento.interseccion_id}`}
                    </option>
                  ))}
              </Form.Select>
              {/* WR-3 de 05-REVIEW: aviso honesto de truncamiento — el
                  selector trae solo la primera página del listado. */}
              {eventos !== null && totalEventos > eventos.length && (
                <Form.Text className="text-body-secondary">
                  Mostrando los primeros {eventos.length} eventos de{" "}
                  {totalEventos}. Para el catálogo completo use el informe Excel.
                </Form.Text>
              )}
            </Form.Group>
            <Button
              variant="primary"
              size="sm"
              disabled={ocupadaFicha || eventoElegido === null}
              onClick={() => eventoElegido !== null && void ejecutar("ficha", () => descargarFicha(eventoElegido))}
            >
              {ocupadaFicha ? (
                <>
                  <Spinner as="span" size="sm" className="me-2" aria-hidden="true" />
                  Generando…
                </>
              ) : (
                "Descargar"
              )}
            </Button>
          </div>
        )}

        {puedeVerInforme && (
          <div className="cp-ficha" data-testid="ficha-informe">
            <div className="d-icono">📊</div>
            <h2 className="cp-ficha-titulo">Informe de decisiones del periodo</h2>
            <p className="cp-ficha-desc">Qué se decidió, quién, cuándo y en qué estado.</p>
            <span className="d-formato">Excel</span>
            <div className="d-flex gap-2 mb-2">
              <Form.Group controlId="informe-desde" className="flex-fill">
                <Form.Label className="small mb-1">Desde</Form.Label>
                <Form.Control
                  type="date"
                  value={desde}
                  onChange={(e) => setDesde(e.target.value)}
                  data-testid="informe-desde"
                />
              </Form.Group>
              <Form.Group controlId="informe-hasta" className="flex-fill">
                <Form.Label className="small mb-1">Hasta</Form.Label>
                <Form.Control
                  type="date"
                  value={hasta}
                  onChange={(e) => setHasta(e.target.value)}
                  data-testid="informe-hasta"
                />
              </Form.Group>
            </div>
            {desde > hasta && (
              <Alert variant="danger" className="py-2 small">
                La fecha inicial no puede ser posterior a la fecha final.
              </Alert>
            )}
            <Button
              variant="primary"
              size="sm"
              disabled={ocupadaInforme || desde > hasta}
              onClick={() => void ejecutar("informe", () => descargarInforme(desde, hasta))}
            >
              {ocupadaInforme ? (
                <>
                  <Spinner as="span" size="sm" className="me-2" aria-hidden="true" />
                  Generando…
                </>
              ) : (
                "Descargar"
              )}
            </Button>
          </div>
        )}

        {puedeVerComparativo && (
          <div className="cp-ficha" data-testid="ficha-comparativo">
            <div className="d-icono">📈</div>
            <h2 className="cp-ficha-titulo">Comparativo antes/después</h2>
            <p className="cp-ficha-desc">
              Bandas de severidad y PET mínimo antes y después de la
              intervención.
            </p>
            <span className="d-formato">PDF</span>
            <Form.Group controlId="comparativo-interseccion" className="mb-2">
              <Form.Label className="visually-hidden">Intersección</Form.Label>
              <Form.Select
                value={interseccionElegida ?? ""}
                onChange={(e) =>
                  setInterseccionElegida(e.target.value === "" ? null : Number(e.target.value))
                }
                data-testid="comparativo-selector"
              >
                <option value="">Todas</option>
                {intervenciones.map((interseccion) => (
                  <option key={interseccion.id} value={interseccion.id}>
                    {interseccion.nombre}
                  </option>
                ))}
              </Form.Select>
            </Form.Group>
            <Button
              variant="primary"
              size="sm"
              disabled={ocupadaComparativo}
              onClick={() =>
                void ejecutar("comparativo", () => descargarComparativo(interseccionElegida))
              }
            >
              {ocupadaComparativo ? (
                <>
                  <Spinner as="span" size="sm" className="me-2" aria-hidden="true" />
                  Generando…
                </>
              ) : (
                "Descargar"
              )}
            </Button>
          </div>
        )}

        {puedeVerCrudo && (
          <div className="cp-ficha" data-testid="ficha-crudo">
            <div className="d-icono">🗃️</div>
            <h2 className="cp-ficha-titulo">Datos crudos</h2>
            <p className="cp-ficha-desc">
              Tres hojas para cruzar libremente: eventos, decisiones con
              ejecución y catálogos.
            </p>
            <span className="d-formato">Excel</span>
            <Button
              variant="primary"
              size="sm"
              disabled={ocupadaCrudo}
              onClick={() => void ejecutar("crudo", () => descargarCrudo())}
            >
              {ocupadaCrudo ? (
                <>
                  <Spinner as="span" size="sm" className="me-2" aria-hidden="true" />
                  Generando…
                </>
              ) : (
                "Descargar"
              )}
            </Button>
          </div>
        )}
      </div>

      {/* D-10: bitácora al pie — SOLO administración (lo prohibido ni aparece). */}
      {esAdministracion && (
        <section className="cp-tarjeta mt-4" data-testid="seccion-bitacora">
          <h2 className="cp-seccion-titulo">Bitácora de descargas</h2>
          <p className="cp-hint">
            Registro de descargas de evidencia y exportación de documentos
            (Ley 1581 de 2012).
          </p>
          {bitacora === null ? (
            <p className="text-body-secondary mb-0">Cargando bitácora…</p>
          ) : (
            <div className="table-responsive">
              <Table hover className="cp-tabla align-middle mb-0" data-testid="tabla-bitacora">
                <thead>
                  <tr>
                    <th scope="col">Fecha y hora</th>
                    <th scope="col">Usuario</th>
                    <th scope="col">Acción</th>
                  </tr>
                </thead>
                <tbody>
                  {bitacora.filas.map((fila) => (
                    <tr key={fila.id}>
                      <td>{formatoFechaHora(fila.fecha_hora)}</td>
                      <td>{fila.usuario}</td>
                      <td>{fila.detalle ?? fila.accion}</td>
                    </tr>
                  ))}
                </tbody>
              </Table>
            </div>
          )}
        </section>
      )}

      {/* Éxito/error de la descarga — toasts del sketch 013. */}
      <ToastContainer position="bottom-center" className="p-3">
        <Toast
          onClose={() => setToast(null)}
          show={toast !== null}
          delay={3000}
          autohide
          bg={toast?.tipo === "exito" ? "success" : "danger"}
          data-testid="toast-exportar"
        >
          <Toast.Body className={toast?.tipo === "exito" ? "text-white" : "text-white"}>
            {toast?.texto}
          </Toast.Body>
        </Toast>
      </ToastContainer>
    </Container>
  );
}
