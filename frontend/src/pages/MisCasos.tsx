/**
 * Vista "Mis casos" del rol operación (Fase 5, D-01, ROLE-02; sketch 011).
 *
 * Patrón EXACTO de Decisiones.tsx/Seguimiento.tsx: tabla densa con datos
 * RESUELTOS por el backend (C-2), guard de carreras solicitudVigente, y
 * estados vacío/carga/error con los copies bloqueados del UI-SPEC. El filtro
 * de casos NO se elige en pantalla: lo impone el backend (require_rol +
 * responsable_id == usuario.persona_id) — el cliente nunca envía el filtro.
 * Móvil: contenedor desplazable horizontal — NUNCA tarjetas.
 */
import { Alert, Container, Spinner, Table } from "react-bootstrap";
import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { SeguimientoFila, SeguimientoLista, listarMisCasos } from "../api/cliente";
import { formatoFechaHora, formatoPet } from "../utils/formato";

/**
 * Mis casos /mis-casos (ROLE-02, D-01): los casos de ejecución asignados a
 * la persona del usuario (decisiones vigentes en decidida/en_curso/
 * seguimiento), ordenados por fecha objetivo ascendente — vencida primero
 * (hereda la regla del sketch 007). Acciones de fila: "Registrar ejecución"
 * (pendiente) / "Ver" (con ejecución o estado no ejecutable).
 */
export default function MisCasos() {
  const navigate = useNavigate();
  const [pagina, setPagina] = useState<SeguimientoLista | null>(null);
  const [error, setError] = useState<string | null>(null);
  const solicitudVigente = useRef(0);

  const cargar = useCallback(async () => {
    const idSolicitud = ++solicitudVigente.current;
    setError(null);
    setPagina(null);
    try {
      const respuesta = await listarMisCasos();
      if (idSolicitud !== solicitudVigente.current) return;
      setPagina(respuesta);
    } catch {
      if (idSolicitud !== solicitudVigente.current) return;
      setError("No se pudo cargar sus casos. Compruebe su conexión e inténtelo de nuevo.");
    }
  }, []);

  useEffect(() => {
    void cargar();
  }, [cargar]);

  const filas: SeguimientoFila[] = pagina?.filas ?? [];

  return (
    <Container fluid="lg" data-testid="pagina-mis-casos">
      <div className="d-flex flex-wrap align-items-baseline gap-2 mb-1">
        <h1 className="h4 mb-0">Mis casos</h1>
        {pagina !== null && <span className="cp-pill cp-pill-simulado">DATOS SIMULADOS</span>}
      </div>
      <p className="text-body-secondary small">
        Ves solo los casos de ejecución asignados a tu usuario. Otros
        funcionarios pueden consultarlos en el seguimiento, pero solo tú
        puedes registrar la evidencia.
      </p>

      {error && (
        <Alert variant="danger" role="alert" data-testid="error-mis-casos">
          {error}
        </Alert>
      )}

      {pagina === null && !error && (
        <div className="text-center py-4" data-testid="cargando-mis-casos">
          <Spinner animation="border" role="status" aria-label="Cargando" />
          <p className="text-body-secondary mt-3 mb-0">Cargando casos…</p>
        </div>
      )}

      {pagina !== null && filas.length === 0 && !error && (
        <Alert variant="secondary" data-testid="vacio-mis-casos">
          <p className="mb-1 fw-semibold">No tienes casos asignados.</p>
          <p className="mb-0">Cuando administración te asigne un caso de ejecución, aparecerá aquí.</p>
        </Alert>
      )}

      {pagina !== null && filas.length > 0 && (
        <div className="table-responsive">
          <Table hover className="cp-tabla align-middle mb-2" data-testid="tabla-mis-casos">
            <thead>
              <tr>
                <th scope="col">Intersección</th>
                <th scope="col">PET</th>
                <th scope="col">Fecha objetivo</th>
                <th scope="col">Estado</th>
                <th scope="col">Acción</th>
              </tr>
            </thead>
            <tbody>
              {filas.map((fila) => (
                <tr
                  key={fila.decision_id}
                  className={`cp-fila ${fila.es_vencida ? "fila-venc" : ""}`}
                  data-testid={`mis-casos-fila-${fila.decision_id}`}
                  onClick={() => navigate(`/evento/${fila.evento_id}`)}
                >
                  <td>
                    <div className="fw-semibold">{fila.interseccion_nombre}</div>
                    <div
                      className="text-muted small cp-sublinea"
                      title={fila.recomendacion_titulo ?? undefined}
                    >
                      {fila.recomendacion_titulo ?? "—"} · v{fila.version}
                    </div>
                    {fila.es_vencida && fila.dias_vencido !== null && (
                      <span className="tag-venc">▲ {fila.dias_vencido} días vencido</span>
                    )}
                  </td>
                  <td>{formatoPet(fila.pet_segundos)}</td>
                  <td className={fila.es_vencida ? "fecha-venc" : ""}>
                    {fila.fecha_objetivo
                      ? formatoFechaHora(`${fila.fecha_objetivo}T00:00:00`)
                      : "—"}
                  </td>
                  <td>
                    <span className={`cp-pill cp-punto pill-${fila.estado}`}>
                      {fila.estado_etiqueta}
                    </span>
                  </td>
                  <td onClick={(e) => e.stopPropagation()}>
                    {fila.estado === "en_curso" || fila.estado === "decidida" ? (
                      <button
                        type="button"
                        className="btn btn-link btn-sm p-0 cp-ver"
                        data-testid={`mis-casos-accion-${fila.decision_id}`}
                        onClick={() => navigate(`/ejecucion/${fila.decision_id}`)}
                        aria-label={`Registrar la ejecución del caso de ${fila.interseccion_nombre}`}
                      >
                        Registrar ejecución ›
                      </button>
                    ) : (
                      <button
                        type="button"
                        className="btn btn-link btn-sm p-0 cp-ver"
                        data-testid={`mis-casos-accion-${fila.decision_id}`}
                        onClick={() => navigate(`/evento/${fila.evento_id}`)}
                        aria-label={`Ver el caso de ${fila.interseccion_nombre}`}
                      >
                        Ver evidencia ›
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        </div>
      )}
    </Container>
  );
}
