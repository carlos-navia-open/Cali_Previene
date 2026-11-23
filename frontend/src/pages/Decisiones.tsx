import { Alert, Button, Col, Container, Form, Pagination, Row, Spinner, Table } from "react-bootstrap";
import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  DecisionLista,
  ESTADOS_DECISION_FILTRO,
  InterseccionCatalogo,
  Persona,
  FiltrosDecisiones,
  listarDecisiones,
  obtenerIntersecciones,
  obtenerPersonas,
} from "../api/cliente";
import { formatoFechaHora } from "../utils/formato";

/** Tamaño de página de la memoria (patrón del tablero). */
const DECISIONES_POR_PAGINA = 25;

/**
 * Páginas visibles con elipsis — duplicado pequeño de Tablero.tsx aceptado
 * por el plan (criterio de revisión: si se extrae, ir a utils/formato.ts y
 * reexportar; no crear un tercer utilitario).
 */
function rangoPaginas(actual: number, totalPaginas: number): Array<number | "…"> {
  if (totalPaginas <= 7) {
    return Array.from({ length: totalPaginas }, (_, i) => i + 1);
  }
  const paginas: Array<number | "…"> = [1];
  const inicio = Math.max(2, actual - 1);
  const fin = Math.min(totalPaginas - 1, actual + 1);
  if (inicio > 2) paginas.push("…");
  for (let p = inicio; p <= fin; p += 1) paginas.push(p);
  if (fin < totalPaginas - 1) paginas.push("…");
  paginas.push(totalPaginas);
  return paginas;
}

interface Filtros {
  responsableId: number | null;
  estado: string;
  interseccionId: number | null;
  offset: number;
}

const FILTROS_INICIALES: Filtros = {
  responsableId: null,
  estado: "",
  interseccionId: null,
  offset: 0,
};

/**
 * Memoria de decisión /decisiones (D-15, REC-04): lista de decisiones con
 * filtros grandes y simples (responsable de ejecución, estado, intersección)
 * y paginación. C-2: TODOS los datos de la fila llegan resueltos por el
 * backend (interseccion_nombre, evento_fecha_hora, nombres de personas) —
 * el cliente no resuelve nada. Estados vacíos/carga/error con los copies
 * bloqueados del UI-SPEC. Móvil: contenedor desplazable horizontal — nunca
 * tarjetas.
 */
export default function Decisiones() {
  const [filtros, setFiltros] = useState<Filtros>(FILTROS_INICIALES);
  const [pagina, setPagina] = useState<DecisionLista | null>(null);
  const [ejecutores, setEjecutores] = useState<Persona[]>([]);
  const [intersecciones, setIntersecciones] = useState<InterseccionCatalogo[]>([]);
  const [error, setError] = useState<string | null>(null);
  const solicitudVigente = useRef(0);
  const navigate = useNavigate();

  // Catálogos de los filtros: una sola carga al montar.
  useEffect(() => {
    async function cargarCatalogos() {
      try {
        const [personas, inters] = await Promise.all([obtenerPersonas(), obtenerIntersecciones()]);
        setEjecutores(personas.filter((p) => p.rol === "ejecucion"));
        setIntersecciones(inters);
      } catch {
        // Los catálogos de filtros fallan en silencio: los selects quedan
        // vacíos y la memoria sigue consultable.
      }
    }
    void cargarCatalogos();
  }, []);

  const cargar = useCallback(async () => {
    const idSolicitud = ++solicitudVigente.current;
    setError(null);
    setPagina(null);
    const parametros: FiltrosDecisiones = {
      offset: filtros.offset,
      limit: DECISIONES_POR_PAGINA,
    };
    if (filtros.responsableId !== null) parametros.responsable_id = filtros.responsableId;
    if (filtros.estado !== "") parametros.estado = filtros.estado as FiltrosDecisiones["estado"];
    if (filtros.interseccionId !== null) parametros.interseccion_id = filtros.interseccionId;
    try {
      const respuesta = await listarDecisiones(parametros);
      if (idSolicitud !== solicitudVigente.current) return;
      setPagina(respuesta);
    } catch {
      if (idSolicitud !== solicitudVigente.current) return;
      // IN-06: las dos ramas del antiguo ternario eran idénticas — una sola
      // cadena (el mensaje operable no depende del tipo de error).
      setError(
        "No se pudo cargar las decisiones. Compruebe su conexión e inténtelo de nuevo.",
      );
    }
  }, [filtros]);

  useEffect(() => {
    void cargar();
  }, [cargar]);

  function alternar(cambios: Partial<Filtros>) {
    setFiltros((f) => ({ ...f, ...cambios, offset: 0 }));
  }

  const totalPaginas = Math.max(1, Math.ceil((pagina?.total ?? 0) / DECISIONES_POR_PAGINA));
  const paginaActual = Math.floor(filtros.offset / DECISIONES_POR_PAGINA) + 1;
  const hayFiltros =
    filtros.responsableId !== null || filtros.estado !== "" || filtros.interseccionId !== null;

  return (
    <Container fluid="lg" data-testid="pagina-decisiones">
      <h1 className="h4 mb-1">Decisiones registradas</h1>
      <p className="text-body-secondary">
        Las decisiones registradas quedan aquí como memoria — quién decidió, cuándo y en qué estado está cada caso.
      </p>

      <Row className="g-3 mb-3">
        <Col md={4}>
          <Form.Label className="small fw-semibold" htmlFor="filtro-responsable">
            Responsable de la ejecución
          </Form.Label>
          <Form.Select
            id="filtro-responsable"
            value={filtros.responsableId ?? ""}
            onChange={(e) => alternar({ responsableId: e.target.value === "" ? null : Number(e.target.value) })}
          >
            <option value="">Todos los responsables</option>
            {ejecutores.map((p) => (
              <option key={p.id} value={p.id}>
                {p.nombre}
              </option>
            ))}
          </Form.Select>
        </Col>
        <Col md={4}>
          <Form.Label className="small fw-semibold" htmlFor="filtro-estado">
            Estado
          </Form.Label>
          <Form.Select
            id="filtro-estado"
            aria-label="Estado"
            value={filtros.estado}
            onChange={(e) => alternar({ estado: e.target.value })}
          >
            <option value="">Todos los estados</option>
            {/* Opciones construidas DESDE la constante espejo (D-08: en Fase 3
                solo Decidida/Anulada; el enum completo llega en Fase 4). */}
            {ESTADOS_DECISION_FILTRO.map((e) => (
              <option key={e.valor} value={e.valor}>
                {e.etiqueta}
              </option>
            ))}
          </Form.Select>
        </Col>
        <Col md={4}>
          <Form.Label className="small fw-semibold" htmlFor="filtro-interseccion-memoria">
            Intersección
          </Form.Label>
          <Form.Select
            id="filtro-interseccion-memoria"
            value={filtros.interseccionId ?? ""}
            onChange={(e) => alternar({ interseccionId: e.target.value === "" ? null : Number(e.target.value) })}
          >
            <option value="">Todas las intersecciones</option>
            {intersecciones.map((i) => (
              <option key={i.id} value={i.id}>
                {i.nombre}
              </option>
            ))}
          </Form.Select>
        </Col>
      </Row>

      {error && (
        <Alert variant="danger">
          {error}
          <div className="mt-2">
            <Button variant="outline-secondary" size="sm" onClick={() => void cargar()}>
              Reintentar
            </Button>
          </div>
        </Alert>
      )}

      {!error && pagina === null && (
        <div>
          <Spinner animation="border" size="sm" aria-hidden="true" /> Cargando decisiones…
        </div>
      )}

      {!error && pagina !== null && pagina.decisiones.length === 0 && (
        hayFiltros ? (
          <Alert variant="info">
            Ninguna decisión coincide con los filtros
            <div className="mt-2">
              <Button variant="outline-secondary" size="sm" onClick={() => setFiltros(FILTROS_INICIALES)}>
                Limpiar filtros
              </Button>
            </div>
          </Alert>
        ) : (
          <Alert variant="info">
            <strong>Todavía no hay decisiones registradas.</strong> Las decisiones que registre
            desde el detalle de cada evento aparecerán aquí con su responsable, fecha y estado.
          </Alert>
        )
      )}

      {!error && pagina !== null && pagina.decisiones.length > 0 && (
        <>
          <div className="table-responsive">
            <Table hover className="cp-tabla align-middle mb-2">
              <thead>
                <tr>
                  <th scope="col">Evento</th>
                  <th scope="col">Decisión</th>
                  <th scope="col">Responsable</th>
                  <th scope="col">Registrada por</th>
                  <th scope="col">Fecha de registro</th>
                  <th scope="col">Estado</th>
                  <th scope="col">Ver</th>
                </tr>
              </thead>
              <tbody>
                {pagina.decisiones.map((d) => (
                  <tr key={d.id} data-testid="decision-fila">
                    <td>
                      <div className="fw-semibold">{d.interseccion_nombre}</div>
                      <div className="text-muted small">{formatoFechaHora(d.evento_fecha_hora)}</div>
                    </td>
                    <td className="cp-texto-truncado" title={d.recomendacion_titulo ?? d.texto_final ?? ""}>
                      {(d.recomendacion_titulo ?? d.texto_final ?? "—")} · v{d.version}
                    </td>
                    <td className="cp-texto-truncado" title={d.responsable_nombre}>
                      {d.responsable_nombre}
                    </td>
                    <td className="cp-texto-truncado" title={d.registrado_por_nombre}>
                      {d.registrado_por_nombre}
                    </td>
                    <td>{formatoFechaHora(d.fecha_registro)}</td>
                    <td>
                      {/* Pill con icono desde la etiqueta SERVIDA por el backend (D-08). */}
                      <span className={`cp-pill ${d.estado === "anulada" ? "cp-chip-anu-pill" : "cp-estado-inicial"}`}>
                        {d.estado === "anulada" ? "✕" : "✓"} {d.estado_etiqueta}
                      </span>
                    </td>
                    <td>
                      <button
                        type="button"
                        className="btn btn-link btn-sm p-0 cp-ver"
                        onClick={() => navigate(`/evento/${d.evento_id}`)}
                        aria-label={`Ver el detalle del evento de ${d.interseccion_nombre}`}
                      >
                        Ver ›
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </div>
          <div className="d-flex justify-content-between align-items-center">
            <span className="text-body-secondary small">
              Mostrando {filtros.offset + 1}–{Math.min(filtros.offset + pagina.decisiones.length, pagina.total)} de{" "}
              {pagina.total} decisiones
            </span>
            {totalPaginas > 1 && (
              <Pagination data-testid="paginacion-decisiones" className="mb-0">
                <Pagination.First
                  disabled={filtros.offset === 0}
                  onClick={() => setFiltros((f) => ({ ...f, offset: 0 }))}
                />
                <Pagination.Prev
                  disabled={filtros.offset === 0}
                  onClick={() => setFiltros((f) => ({ ...f, offset: Math.max(0, f.offset - DECISIONES_POR_PAGINA) }))}
                />
                {rangoPaginas(paginaActual, totalPaginas).map((p, i) =>
                  p === "…" ? (
                    <Pagination.Ellipsis key={`e-${i}`} />
                  ) : (
                    <Pagination.Item
                      key={p}
                      active={p === paginaActual}
                      onClick={() => setFiltros((f) => ({ ...f, offset: (p - 1) * DECISIONES_POR_PAGINA }))}
                    >
                      {p}
                    </Pagination.Item>
                  ),
                )}
                <Pagination.Next
                  disabled={paginaActual >= totalPaginas}
                  onClick={() => setFiltros((f) => ({ ...f, offset: f.offset + DECISIONES_POR_PAGINA }))}
                />
                <Pagination.Last
                  disabled={paginaActual >= totalPaginas}
                  onClick={() => setFiltros((f) => ({ ...f, offset: (totalPaginas - 1) * DECISIONES_POR_PAGINA }))}
                />
              </Pagination>
            )}
          </div>
        </>
      )}

      <p className="text-body-secondary small mt-3">
        ¿Quiere registrar una decisión nueva? Vaya al <Link to="/">tablero</Link>, abra un evento
        con el panel de explicación y pulse <strong>Decidir este caso</strong>.
      </p>
    </Container>
  );
}
