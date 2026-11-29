import { Alert, Button, Container, Spinner, Table } from "react-bootstrap";
import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  SeguimientoFila,
  SeguimientoLista,
  EstadoDecision,
  listarSeguimiento,
} from "../api/cliente";
import { formatoFechaHora, formatoPet } from "../utils/formato";
import { guardarSoloVencidos, leerSoloVencidos } from "../utils/preferencias";
import { useSesion } from "../contexto/SesionContexto";

/** Tamaño de página del seguimiento (patrón Decisiones). */
const CASOS_POR_PAGINA = 25;

/** Pestañas del sketch 007 con su filtro: valor backend o "" para Todas. */
const PESTANAS: Array<{ etiqueta: string; estado: "" | EstadoDecision; esVencida?: boolean }> = [
  { etiqueta: "Todas", estado: "" },
  { etiqueta: "● Vencida", estado: "", esVencida: true },
  { etiqueta: "Decidida", estado: "decidida" },
  { etiqueta: "En curso", estado: "en_curso" },
  { etiqueta: "Seguimiento", estado: "seguimiento" },
  { etiqueta: "Cerrada", estado: "cerrada" },
  { etiqueta: "Anulada", estado: "anulada" },
];

/**
 * Pantalla 6 — Seguimiento /seguimiento (sketch 007, D-09/D-10; EXEC-03).
 * Urgencia primero: KPIs servidos, pestaña "● Vencida" segunda con contador
 * naranja, fila vencida con banda lateral y tag de días. TODO el dato llega
 * COMPUTADO por el backend (C-2) — el cliente jamás deriva estados, vencidos
 * ni conteos. El filtro rápido "Solo vencidos" persiste en localStorage
 * (cp:solo-vencidos) y viaja como solo_vencidos.
 */
export default function Seguimiento() {
  const navigate = useNavigate();
  // Fase 5 (D-01): «Registrar ejecución» solo para operación/administración
  // (el guard de propiedad del backend es el control real).
  const { sesion } = useSesion();
  const puedeEjecutar = sesion?.rol === "operacion" || sesion?.rol === "administracion";
  const [pagina, setPagina] = useState<SeguimientoLista | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [pestaña, setPestaña] = useState<string>("Todas");
  const [soloVencidos, setSoloVencidos] = useState(() => leerSoloVencidos());
  const solicitudVigente = useRef(0);

  const cargar = useCallback(async () => {
    const idSolicitud = ++solicitudVigente.current;
    setError(null);
    setPagina(null);
    try {
      const respuesta = await listarSeguimiento({
        solo_vencidos: soloVencidos || undefined,
        offset: 0,
        limit: CASOS_POR_PAGINA,
      });
      if (idSolicitud !== solicitudVigente.current) return;
      setPagina(respuesta);
    } catch {
      if (idSolicitud !== solicitudVigente.current) return;
      setError("No se pudo cargar el seguimiento. Compruebe su conexión e inténtelo de nuevo.");
    }
  }, [soloVencidos]);

  useEffect(() => {
    void cargar();
  }, [cargar]);

  function alternarSoloVencidos() {
    setSoloVencidos((v) => {
      guardarSoloVencidos(!v);
      return !v;
    });
  }

  const definicion = PESTANAS.find((p) => p.etiqueta === pestaña) ?? PESTANAS[0];

  // Filtrado de pestaña SOLO por los datos servidos: la pestaña "● Vencida"
  // filtra por es_vencida (computado backend); las demás por el estado servido.
  const filas = (pagina?.filas ?? []).filter((f) =>
    definicion.esVencida ? f.es_vencida : definicion.estado === "" ? true : f.estado === definicion.estado,
  );

  // Vista "Todas": agrupada por URGENCIA (sketch 007) — vencidos primero.
  const grupos: Array<{ titulo: string; filas: SeguimientoFila[]; vencidos?: boolean }> =
    definicion.etiqueta === "Todas" && !soloVencidos
      ? [
          { titulo: "● Vencida — exige atención hoy", filas: filas.filter((f) => f.es_vencida), vencidos: true },
          { titulo: "● En curso", filas: filas.filter((f) => f.estado === "en_curso" && !f.es_vencida) },
          { titulo: "● Seguimiento", filas: filas.filter((f) => f.estado === "seguimiento") },
          { titulo: "● Decidida", filas: filas.filter((f) => f.estado === "decidida" && !f.es_vencida) },
          { titulo: "● Cerrada", filas: filas.filter((f) => f.estado === "cerrada") },
          { titulo: "● Anulada", filas: filas.filter((f) => f.estado === "anulada") },
        ].filter((g) => g.filas.length > 0)
      : [];

  const hayFiltro = pestaña !== "Todas" || soloVencidos;

  return (
    <Container fluid="lg">
      <div className="d-flex flex-wrap align-items-baseline gap-2 mb-1">
        <h1 className="h4 mb-0">Seguimiento</h1>
        {pagina !== null && <span className="cp-pill cp-pill-simulado">DATOS SIMULADOS</span>}
      </div>
      <p className="text-body-secondary small">
        Casos encargados, en seguimiento, vencidos y cerrados. Vencida = fecha
        objetivo pasada sin registrar ejecución.
      </p>

      {/* KPIs SERVIDOS por el backend (D-10) — naranja solo cuando > 0. */}
      {pagina !== null && (
        <div className="cp-kpis mb-3" data-testid="seguimiento-kpis">
          <div className="cp-kpi">
            <div className="text-muted small">En curso</div>
            <div className="fs-4 fw-bold">{pagina.conteos.en_curso}</div>
          </div>
          <div className="cp-kpi">
            <div className="text-muted small">En seguimiento</div>
            <div className="fs-4 fw-bold">{pagina.conteos.seguimiento}</div>
          </div>
          <div className="cp-kpi">
            <div className="text-muted small">Vencidos</div>
            <div className={`fs-4 fw-bold ${pagina.conteos.vencidos > 0 ? "cp-kpi-alerta" : ""}`}>
              {pagina.conteos.vencidos}
            </div>
          </div>
          <div className="cp-kpi">
            <div className="text-muted small">Cerrados</div>
            <div className="fs-4 fw-bold">{pagina.conteos.cerrados}</div>
          </div>
        </div>
      )}

      {/* Pestañas con contador (sketch 007): "● Vencida" SEGUNDA y naranja. */}
      <div className="cp-tabs d-flex flex-wrap gap-1 mb-2" role="tablist">
        {PESTANAS.map((p) => {
          const activa = pestaña === p.etiqueta;
          const contador = conteoPestaña(pagina, p);
          return (
            <button
              key={p.etiqueta}
              type="button"
              role="tab"
              aria-pressed={activa}
              aria-selected={activa}
              className={`tab-est ${activa ? "on" : ""} ${p.esVencida && (contador ?? 0) > 0 ? "tab-venc" : ""}`}
              onClick={() => setPestaña(p.etiqueta)}
            >
              {p.etiqueta} {contador !== null && <span className="cnt">{contador}</span>}
            </button>
          );
        })}
        {/* Filtro rápido persistente (D-10 — patrón "Solo sin decisión"). */}
        <button
          type="button"
          className={`cp-filtro-rapido ms-auto ${soloVencidos ? "on" : ""}`}
          aria-pressed={soloVencidos}
          onClick={alternarSoloVencidos}
        >
          Solo vencidos
        </button>
      </div>

      {error && (
        <Alert variant="danger">
          {error}
          <div className="d-flex gap-2 mt-2">
            <button type="button" className="btn btn-outline-secondary btn-sm" onClick={() => void cargar()}>
              Reintentar
            </button>
            <button type="button" className="btn btn-outline-secondary btn-sm" onClick={() => navigate("/")}>
              Volver al tablero
            </button>
          </div>
        </Alert>
      )}

      {!error && pagina === null && (
        <div>
          <Spinner animation="border" size="sm" aria-hidden="true" /> Cargando seguimiento…
        </div>
      )}

      {!error && pagina !== null && filas.length === 0 && (
        hayFiltro ? (
          <Alert variant="info">
            Ningún caso coincide con este filtro
            <div className="mt-2">
              <Button
                variant="outline-secondary"
                size="sm"
                onClick={() => {
                  setPestaña("Todas");
                  if (soloVencidos) alternarSoloVencidos();
                }}
              >
                Ver todos los casos
              </Button>
            </div>
          </Alert>
        ) : (
          <Alert variant="info">
            <strong>Todavía no hay casos en seguimiento.</strong> Cuando registre
            una decisión y su ejecución, los casos aparecerán aquí.
          </Alert>
        )
      )}

      {!error && pagina !== null && filas.length > 0 && (
        <div className="table-responsive">
          <Table hover className="cp-tabla align-middle mb-2">
            <thead>
              <tr>
                <th scope="col">Intersección</th>
                <th scope="col">PET</th>
                <th scope="col">Responsable</th>
                <th scope="col">Fecha objetivo</th>
                <th scope="col">Próxima revisión</th>
                <th scope="col">Estado</th>
                <th scope="col">Acción</th>
              </tr>
            </thead>
            <tbody>
              {grupos.length > 0 ? (
                grupos.map((grupo) => (
                  <FilaGrupo key={grupo.titulo} grupo={grupo} navigate={navigate} puedeEjecutar={puedeEjecutar} />
                ))
              ) : (
                filas.map((f) => <FilaCaso key={f.decision_id} fila={f} navigate={navigate} puedeEjecutar={puedeEjecutar} />)
              )}
            </tbody>
          </Table>
        </div>
      )}
    </Container>
  );
}

/**
 * Contador de una pestaña (WR-05): los estados SERVIDOS en `conteos`
 * (en_curso / seguimiento / cerrados) muestran el total del CONJUNTO
 * COMPLETO — igual que los KPI; "● Vencida" usa conteos.vencidos y "Todas"
 * el total servido. "Decidida" y "Anulada" NO tienen conteo servido por el
 * backend: se muestran solo cuando la página trae TODAS las filas
 * (total <= CASOS_POR_PAGINA — el conteo de página ES entonces el total);
 * con más de una página se OMITE el número en vez de mostrar el conteo de
 * una sola página como si fuera el total (C-2: el cliente no inventa
 * conteos que el backend no sirve).
 */
function conteoPestaña(
  pagina: SeguimientoLista | null,
  pestaña: { etiqueta: string; estado: "" | EstadoDecision; esVencida?: boolean },
): number | null {
  if (pagina === null) return null;
  if (pestaña.esVencida) return pagina.conteos.vencidos;
  if (pestaña.estado === "") return pagina.total;
  if (pestaña.estado === "en_curso") return pagina.conteos.en_curso;
  if (pestaña.estado === "seguimiento") return pagina.conteos.seguimiento;
  if (pestaña.estado === "cerrada") return pagina.conteos.cerrados;
  if (pagina.total <= CASOS_POR_PAGINA) {
    return pagina.filas.filter((f) => f.estado === pestaña.estado).length;
  }
  return null;
}

/** Encabezado de grupo de la vista "Todas" (sketch 007) + sus filas. */
function FilaGrupo({
  grupo,
  navigate,
  puedeEjecutar,
}: {
  grupo: { titulo: string; filas: SeguimientoFila[]; vencidos?: boolean };
  navigate: (ruta: string) => void;
  puedeEjecutar: boolean;
}) {
  return (
    <>
      <tr className="grupo-estado">
        <td colSpan={7} className={grupo.vencidos ? "grupo-venc" : ""}>
          {grupo.titulo}
        </td>
      </tr>
      {grupo.filas.map((f) => (
        <FilaCaso key={f.decision_id} fila={f} navigate={navigate} puedeEjecutar={puedeEjecutar} />
      ))}
    </>
  );
}

/** Fila densa del sketch 007: vencida con banda naranja + tag de días.
 * Fase 5 (D-01): «Registrar ejecución» SOLO para operación/administración
 * (el backend aplica el guard de propiedad — el botón es UX). */
function FilaCaso({
  fila,
  navigate,
  puedeEjecutar,
}: {
  fila: SeguimientoFila;
  navigate: (ruta: string) => void;
  puedeEjecutar: boolean;
}) {
  const irAlEvento = () => navigate(`/evento/${fila.evento_id}`);
  return (
    <tr
      className={`cp-fila ${fila.es_vencida ? "fila-venc" : ""}`}
      data-testid={`seguimiento-fila-${fila.decision_id}`}
      onClick={irAlEvento}
    >
      <td>
        <div className="fw-semibold">{fila.interseccion_nombre}</div>
        <div className="text-muted small cp-sublinea" title={fila.recomendacion_titulo ?? undefined}>
          {fila.recomendacion_titulo ?? "—"} · v{fila.version}
        </div>
        {fila.es_vencida && fila.dias_vencido !== null && (
          <span className="tag-venc">▲ {fila.dias_vencido} días vencido</span>
        )}
      </td>
      <td>{formatoPet(fila.pet_segundos)}</td>
      {/* WR-04: el responsable viaja opcional (join isouter) — fallback "—"
          igual que la recomendación. */}
      <td className="cp-texto-truncado" title={fila.responsable_nombre ?? undefined}>
        {fila.responsable_nombre ?? "—"}
      </td>
      <td className={fila.es_vencida ? "fecha-venc" : ""}>
        {fila.fecha_objetivo ? formatoFechaHora(`${fila.fecha_objetivo}T00:00:00`) : "—"}
      </td>
      <td>
        {fila.proxima_revision
          ? formatoFechaHora(`${fila.proxima_revision}T00:00:00`)
          : "—"}
      </td>
      <td>
        <span className={`cp-pill cp-punto pill-${fila.estado}`}>{fila.estado_etiqueta}</span>
      </td>
      <td onClick={(e) => e.stopPropagation()}>
        {puedeEjecutar && (fila.estado === "en_curso" || fila.estado === "decidida") ? (
          <button
            type="button"
            className="btn btn-link btn-sm p-0 cp-ver"
            data-testid={`seguimiento-accion-${fila.decision_id}`}
            onClick={() => navigate(`/ejecucion/${fila.decision_id}`)}
            aria-label={`Registrar la ejecución del caso de ${fila.interseccion_nombre}`}
          >
            Registrar ejecución ›
          </button>
        ) : (
          <div className="d-flex flex-column gap-1">
            <button
              type="button"
              className="btn btn-link btn-sm p-0 cp-ver"
              data-testid={`seguimiento-accion-${fila.decision_id}`}
              onClick={irAlEvento}
              aria-label={`Ver el caso de ${fila.interseccion_nombre}`}
            >
              Ver ›
            </button>
            {/* S-09 (ambos): entrada contextual al comparativo de la
                intersección — la ventana después vive aquí. */}
            {fila.estado === "seguimiento" || fila.estado === "cerrada" ? (
              <button
                type="button"
                className="btn btn-link btn-sm p-0 cp-ver"
                data-testid={`seguimiento-comparativo-${fila.decision_id}`}
                onClick={() => navigate(`/comparativos?interseccion_id=${fila.interseccion_id}`)}
                aria-label={`Ver el comparativo de ${fila.interseccion_nombre}`}
              >
                Ver comparativo ›
              </button>
            ) : null}
          </div>
        )}
      </td>
    </tr>
  );
}
