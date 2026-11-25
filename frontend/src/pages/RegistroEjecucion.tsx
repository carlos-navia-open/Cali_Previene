import { Alert, Container, Spinner } from "react-bootstrap";
import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import {
  DetalleEvento,
  ErrorApi,
  Persona,
  listarSeguimiento,
  obtenerDetalleEvento,
  obtenerPersonas,
  registrarEjecucion,
} from "../api/cliente";
import DropzoneEvidencia from "../components/DropzoneEvidencia";
import { formatoFechaHora } from "../utils/formato";

/** D-11: la próxima revisión se SUGIERE a +28 días de la fecha real. */
function sugerirRevision(fechaReal: string): string {
  if (!fechaReal) return "";
  const fecha = new Date(`${fechaReal}T00:00:00`);
  fecha.setDate(fecha.getDate() + 28);
  return fecha.toISOString().slice(0, 10);
}

/** Validación cliente de archivo (SOLO UX — la real es server-side, 04-01). */
const TIPOS_VALIDOS = ["image/jpeg", "image/png", "image/webp", "application/pdf"];
const TAMANO_MAXIMO = 10 * 1024 * 1024;

function validarArchivo(archivo: File): boolean {
  return TIPOS_VALIDOS.includes(archivo.type) && archivo.size <= TAMANO_MAXIMO;
}

/**
 * Tarjeta enfocada de registro de ejecución /ejecucion/:decisionId
 * (sketch 008, D-01..D-04, D-11; EXEC-01).
 *
 * WR-03 (crítico en campo — Pitfall 8): el fallo del POST se muestra DENTRO
 * de la tarjeta y el formulario permanece MONTADO — la nota y los chips de
 * fotos sobreviven al reintento (los File objects viven en estado del
 * componente). El éxito muestra el bloque ✓ PERSISTENTE (G-04-1, sketch
 * 008 + 04-UI-SPEC): permanece visible hasta que el usuario pulsa
 * "Volver al seguimiento" — la navegación vive SOLO en el onClick.
 */
export default function RegistroEjecucion() {
  const { decisionId } = useParams();
  const navigate = useNavigate();
  const valido = decisionId !== undefined && /^\d+$/.test(decisionId);

  const [detalle, setDetalle] = useState<DetalleEvento | null>(null);
  const [decisionVigente, setDecisionVigente] = useState<
    DetalleEvento["decisiones"][number] | null
  >(null);
  const [ejecutores, setEjecutores] = useState<Persona[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [noEncontrado, setNoEncontrado] = useState(false);

  const [fotos, setFotos] = useState<File[]>([]);
  const [documento, setDocumento] = useState<File | null>(null);
  const [nota, setNota] = useState("");
  const [fechaReal, setFechaReal] = useState("");
  const [proximaRevision, setProximaRevision] = useState("");
  const [responsableId, setResponsableId] = useState<number | null>(null);

  const [erroresCampo, setErroresCampo] = useState<{ fotos?: string; nota?: string; fecha?: string; archivos?: string }>({});
  const [enviando, setEnviando] = useState(false);
  const [errorRegistro, setErrorRegistro] = useState<string | null>(null);
  const [exito, setExito] = useState(false);
  const encabezadoRef = useRef<HTMLHeadingElement>(null);

  // Carga: el detalle del EVENTO de la decisión. El backend no expone GET
  // de decisión por id; la tarjeta llega desde la fila de seguimiento (que
  // trae evento_id) — se resuelve el evento consultando el seguimiento una
  // vez (contrato C-2 de 04-01) y se arma la sub-línea con su detalle.
  useEffect(() => {
    if (!valido) return;
    let cancelado = false;
    (async () => {
      setError(null);
      setNoEncontrado(false);
      setDetalle(null);
      try {
        const personasTodas = await obtenerPersonas();
        if (cancelado) return;
        setEjecutores(personasTodas.filter((p) => p.rol === "ejecucion"));
        const seguimiento = await listarSeguimiento({ limit: 1000 });
        if (cancelado) return;
        const fila = seguimiento.filas.find((f) => f.decision_id === Number(decisionId));
        if (fila === undefined) {
          setNoEncontrado(true);
          return;
        }
        const detalleCargado = await obtenerDetalleEvento(fila.evento_id);
        if (cancelado) return;
        setDetalle(detalleCargado);
        const vigente = (detalleCargado.decisiones ?? []).find((d) => d.id === Number(decisionId)) ?? null;
        setDecisionVigente(vigente);
        // D-04: responsable PRELLENADO con el de la decisión y editable.
        if (vigente) setResponsableId(vigente.responsable_id);
      } catch (e) {
        if (cancelado) return;
        if (e instanceof ErrorApi && e.estado === 404) setNoEncontrado(true);
        else setError("No se pudo cargar el caso. Compruebe su conexión e inténtelo de nuevo.");
      }
    })();
    return () => {
      cancelado = true;
    };
  }, [decisionId, valido]);

  useEffect(() => {
    encabezadoRef.current?.focus();
  }, [detalle]);

  if (!valido || noEncontrado) {
    return (
      <Container className="foco-wrap">
        <Alert variant="warning">
          <strong>Caso no encontrado.</strong> La ejecución que buscó no existe o
          ya no está encargada. Vuelva al <Link to="/seguimiento">seguimiento</Link>.
        </Alert>
      </Container>
    );
  }

  if (error) {
    return (
      <Container className="foco-wrap">
        <Alert variant="danger">
          {error}
          <div className="d-flex gap-2 mt-2">
            <button type="button" className="btn btn-outline-secondary btn-sm" onClick={() => window.location.reload()}>
              Reintentar
            </button>
            <button type="button" className="btn btn-outline-secondary btn-sm" onClick={() => navigate("/seguimiento")}>
              Volver al seguimiento
            </button>
          </div>
        </Alert>
      </Container>
    );
  }

  if (!detalle) {
    return (
      <Container className="foco-wrap">
        <Spinner animation="border" size="sm" aria-hidden="true" /> Cargando caso…
      </Container>
    );
  }

  const vigente = decisionVigente ?? detalle.decisiones?.[detalle.decisiones.length - 1] ?? null;
  const recomendacionTitulo = vigente?.recomendacion_titulo ?? null;

  function agregarArchivos(nuevos: File[]) {
    const fotosNuevas = nuevos.filter((a) => a.type !== "application/pdf");
    const documentoNuevo = nuevos.find((a) => a.type === "application/pdf") ?? null;
    const invalidos = nuevos.filter((a) => !validarArchivo(a));
    setErroresCampo((e) => ({
      ...e,
      archivos: invalidos.length > 0 ? "Ese archivo no es una foto válida (JPG, PNG o WebP) o supera el tamaño máximo." : undefined,
    }));
    if (fotosNuevas.length > 0) setFotos((prev) => [...prev, ...fotosNuevas.filter(validarArchivo)]);
    if (documentoNuevo && validarArchivo(documentoNuevo)) setDocumento(documentoNuevo);
  }

  function quitarFoto(indice: number) {
    setFotos((prev) => prev.filter((_, i) => i !== indice));
  }

  async function enviar() {
    const errores: typeof erroresCampo = {};
    if (fotos.length === 0) errores.fotos = "Adjunte al menos una fotografía de la intervención.";
    if (!nota.trim()) errores.nota = "Escriba la nota de ejecución: explique qué se hizo.";
    if (!fechaReal) errores.fecha = "Indique la fecha real de ejecución.";
    setErroresCampo(errores);
    if (Object.keys(errores).length > 0) return;

    if (!detalle || !vigente) return;
    setEnviando(true);
    setErrorRegistro(null);
    try {
      const cuerpo = new FormData();
      fotos.forEach((foto) => cuerpo.append("fotos", foto));
      if (documento) cuerpo.append("documento", documento);
      cuerpo.append("nota", nota.trim());
      cuerpo.append("fecha_real", fechaReal);
      if (proximaRevision) cuerpo.append("proxima_revision", proximaRevision);
      if (responsableId !== null) cuerpo.append("responsable_id", String(responsableId));
      await registrarEjecucion(vigente.id, cuerpo);
      // G-04-1: sin auto-navegación — el bloque de éxito permanece en
      // pantalla y el único camino a /seguimiento es el clic del botón.
      setExito(true);
    } catch {
      // WR-03: el fallo se muestra DENTRO de la tarjeta — nota y chips se
      // conservan para el reintento (el formulario NO se desmonta).
      setErrorRegistro(
        "No se pudo registrar la ejecución. Compruebe su conexión e inténtelo de nuevo. Las fotos y la nota se conservan.",
      );
    } finally {
      setEnviando(false);
    }
  }

  return (
    <Container className="foco-wrap">
      <section className="cp-tarjeta foco-tarjeta" aria-labelledby="foco-titulo">
        <header className="foco-head" ref={encabezadoRef} tabIndex={-1}>
          <h1 id="foco-titulo" className="h5 mb-1">
            Registrar ejecución
          </h1>
          <p className="text-muted small mb-1">
            {detalle.interseccion_nombre} · {recomendacionTitulo ?? "—"} · v{vigente?.version ?? 1}
          </p>
          <p className="mb-2">
            <span className={`cp-pill cp-punto pill-${vigente?.estado ?? ""}`}>
              {vigente?.estado_etiqueta ?? "—"}
            </span>
          </p>
          <p className="small mb-0">
            Objetivo: {vigente?.fecha_objetivo ? formatoFechaHora(`${vigente.fecha_objetivo}T00:00:00`) : "—"}
          </p>
        </header>

        {exito ? (
          <div className="exito text-center py-4">
            <div className="exito-ico mx-auto" aria-hidden="true">
              ✓
            </div>
            <p className="fw-semibold mt-3 mb-0">
              El caso pasó a ● Seguimiento. La ventana “después” del comparativo
              arranca desde hoy.
            </p>
            <button
              type="button"
              className="btn btn-outline-secondary mt-3"
              onClick={() => navigate("/seguimiento")}
            >
              Volver al seguimiento
            </button>
          </div>
        ) : (
          <>
            {errorRegistro && <Alert variant="danger">{errorRegistro}</Alert>}
            <div className="mb-3">
              <DropzoneEvidencia
                archivos={fotos}
                enAgregar={agregarArchivos}
                enQuitar={quitarFoto}
                error={erroresCampo.archivos ?? erroresCampo.fotos ?? null}
              />
            </div>

            <div className="campos">
              <div className="campo campo-completo">
                <label className="small fw-semibold" htmlFor="ejec-nota">
                  Nota de ejecución *
                </label>
                <textarea
                  id="ejec-nota"
                  className="form-control"
                  rows={3}
                  maxLength={2000}
                  value={nota}
                  onChange={(e) => setNota(e.target.value)}
                  aria-describedby="ejec-nota-hint"
                />
                <p id="ejec-nota-hint" className="cp-hint">
                  Explique qué se hizo y qué cambió en la situación puntual.
                </p>
                {erroresCampo.nota && (
                  <p className="cp-error-campo" role="alert">
                    {erroresCampo.nota}
                  </p>
                )}
              </div>

              <div className="campo">
                <label className="small fw-semibold" htmlFor="ejec-fecha">
                  Fecha real de ejecución *
                </label>
                <input
                  id="ejec-fecha"
                  type="date"
                  className="form-control"
                  value={fechaReal}
                  onChange={(e) => {
                    setFechaReal(e.target.value);
                    // D-11: sugerida a +4 semanas, EDITABLE.
                    setProximaRevision(sugerirRevision(e.target.value));
                  }}
                />
                {erroresCampo.fecha && (
                  <p className="cp-error-campo" role="alert">
                    {erroresCampo.fecha}
                  </p>
                )}
              </div>

              <div className="campo">
                <label className="small fw-semibold" htmlFor="ejec-revision">
                  Próxima revisión
                </label>
                <input
                  id="ejec-revision"
                  type="date"
                  className="form-control"
                  value={proximaRevision}
                  onChange={(e) => setProximaRevision(e.target.value)}
                />
                <p className="cp-hint">Sugerida a 4 semanas — puede cambiarla.</p>
              </div>

              <div className="campo campo-completo">
                <label className="small fw-semibold" htmlFor="ejec-responsable">
                  Responsable de ejecución
                </label>
                <input
                  id="ejec-responsable"
                  className="form-control"
                  list="ejec-ejecutores"
                  value={
                    responsableId !== null
                      ? (ejecutores.find((p) => p.id === responsableId)?.nombre ?? "")
                      : ""
                  }
                  onChange={(e) => {
                    const elegido = ejecutores.find((p) => p.nombre === e.target.value);
                    setResponsableId(elegido ? elegido.id : null);
                  }}
                />
                <datalist id="ejec-ejecutores">
                  {ejecutores.map((p) => (
                    <option key={p.id} value={p.nombre} />
                  ))}
                </datalist>
                <p className="cp-hint">Sugerido con el responsable de la decisión — puede cambiarlo.</p>
              </div>
            </div>

            <div className="cp-form-acciones">
              <span className="cp-pill cp-punto pill-seguimiento">● Seguimiento al registrar</span>
              <button
                type="button"
                className="cp-btn-registrar"
                disabled={enviando}
                onClick={() => void enviar()}
              >
                {enviando ? "Subiendo evidencia…" : "Registrar ejecución"}
              </button>
            </div>
          </>
        )}
      </section>
    </Container>
  );
}
