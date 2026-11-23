import { Alert, Container, Spinner } from "react-bootstrap";
import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import {
  CausaProbable,
  DetalleEvento,
  ErrorApi,
  Persona,
  Recomendacion,
  obtenerCausas,
  obtenerDetalleEvento,
  obtenerPersonas,
  registrarDecision,
} from "../api/cliente";
import ConfirmacionAccion from "../components/ConfirmacionAccion";
import FormularioDecision from "../components/FormularioDecision";
import ReproductorEvidencia from "../components/ReproductorEvidencia";
import SelectorCausa from "../components/SelectorCausa";
import TarjetaRecomendacion from "../components/TarjetaRecomendacion";
import { claseBanda, etiquetaFranja, formatoFechaHora, formatoPet, textoBanda } from "../utils/formato";

/**
 * Pantalla dedicada del evento /evento/:id (D-02, sketch 004): página
 * completa con scroll, max-width 980px. Orden vertical BLOQUEADO: migas →
 * encabezado → paso 1 (video + explicación completa D-04) → paso 2 (causa +
 * recomendaciones D-11) → paso 3 (registro D-09/D-10) → historial/anulación
 * (D-07, contrato C-1). Confirmación VISIBLE + temporizador antes de
 * navigate (D-05, hallazgo de revisión). La carga trae detalle + catálogo de
 * causas (ELECCIÓN DOCUMENTADA, iteración 2 del checker): el DTO trae
 * interseccion_nombre, franja y nombres de actores ya resueltos por el
 * backend (patrón C-2) — el front nunca resuelve nombres ni deriva franjas.
 */
export default function Evento() {
  const { id } = useParams();
  const navigate = useNavigate();
  const valido = id !== undefined && /^\d+$/.test(id);

  const [detalle, setDetalle] = useState<DetalleEvento | null>(null);
  const [causas, setCausas] = useState<CausaProbable[]>([]);
  const [ejecutores, setEjecutores] = useState<Persona[]>([]);
  const [decisores, setDecisores] = useState<Persona[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [noEncontrado, setNoEncontrado] = useState(false);
  const [causaActivaId, setCausaActivaId] = useState<number | null>(null);
  const [cargandoCausa, setCargandoCausa] = useState(false);
  const [recomendacionElegida, setRecomendacionElegida] = useState<Recomendacion | null>(null);
  const [enviando, setEnviando] = useState(false);
  const [exito, setExito] = useState(false);
  const [anularAbierto, setAnularAbierto] = useState(false);
  // WR-03: el fallo del POST de decisión NO es un fallo de carga — se muestra
  // dentro del paso 3 y el formulario permanece montado (sin perder datos).
  const [errorRegistro, setErrorRegistro] = useState<string | null>(null);
  const encabezadoRef = useRef<HTMLHeadingElement>(null);
  // WR-01: el foco va al encabezado SOLO en el primer montaje con datos —
  // cambiar de causa re-consulta el detalle y no debe robar el foco.
  const yaEnfocado = useRef(false);
  // WR-02: identificador de solicitud para descartar respuestas obsoletas de
  // `cambiarCausa` (patrón solicitudVigente de Tablero/Decisiones).
  const solicitudVigente = useRef(0);
  // IN-02: el temporizador de la confirmación se limpia al desmontar.
  const temporizadorNavegacion = useRef<ReturnType<typeof setTimeout> | null>(null);

  const cargar = useCallback(async () => {
    if (!valido) return;
    const eventoId = Number(id);
    setError(null);
    setErrorRegistro(null); // WR-03: una recarga limpia también el fallo de registro
    setNoEncontrado(false);
    setDetalle(null);
    try {
      const detalleCargado = await obtenerDetalleEvento(eventoId);
      try {
        const [catalogo, personasTodas] = await Promise.all([obtenerCausas(), obtenerPersonas()]);
        setDetalle(detalleCargado);
        setCausas(catalogo);
        setEjecutores(personasTodas.filter((p) => p.rol === "ejecucion"));
        setDecisores(personasTodas.filter((p) => p.rol === "decision"));
        // La causa sugerida llega marcada (D-11).
        setCausaActivaId(detalleCargado.causa_sugerida?.id ?? null);
      } catch {
        setError(
          "No se pudo cargar el catálogo de recomendaciones. Compruebe su conexión e inténtelo de nuevo.",
        );
      }
    } catch (e) {
      if (e instanceof ErrorApi && e.estado === 404) {
        setNoEncontrado(true);
      } else {
        setError("No se pudo cargar el evento. Compruebe su conexión e inténtelo de nuevo.");
      }
    }
  }, [id, valido]);

  useEffect(() => {
    void cargar();
    // IN-02: si el usuario navega por su cuenta antes de que venza el
    // temporizador de la confirmación, este se cancela — nunca un navigate()
    // desde un componente desmontado.
    return () => {
      if (temporizadorNavegacion.current !== null) {
        clearTimeout(temporizadorNavegacion.current);
      }
    };
  }, [cargar]);

  // El foco va al encabezado de la página SOLO en el primer montaje con
  // datos (UI-SPEC accesibilidad, WR-01): los cambios de causa actualizan
  // `detalle` y ya no transportan el foco al encabezado.
  useEffect(() => {
    if (detalle && !yaEnfocado.current) {
      yaEnfocado.current = true;
      encabezadoRef.current?.focus();
    }
  }, [detalle]);

  if (!valido || noEncontrado) {
    return <NoEncontrado />;
  }

  // Cambio de causa (D-11): el resaltado se mueve de inmediato; las tarjetas
  // llegan re-consultando el detalle con ?causa_id (el backend sirve ya
  // filtrado — 03-02). La elección de recomendación se limpia.
  async function cambiarCausa(causaId: number) {
    if (causaId === causaActivaId || !detalle) return;
    // WR-02: dos clics rápidos no pueden competir — la respuesta de una
    // solicitud vieja se descarta y solo el último clic apaga el spinner.
    const idSolicitud = ++solicitudVigente.current;
    setCausaActivaId(causaId);
    setRecomendacionElegida(null);
    setCargandoCausa(true);
    try {
      const actualizado = await obtenerDetalleEvento(detalle.id, causaId);
      if (idSolicitud !== solicitudVigente.current) return;
      setDetalle(actualizado);
    } catch {
      // La causa activa sigue marcada; la nota de referencia no cambia.
    } finally {
      if (idSolicitud === solicitudVigente.current) setCargandoCausa(false);
    }
  }

  async function registrar(datos: { responsableId: number; registradoPorId: number; textoFinal: string; apoyoExterno: string; fechaObjetivo: string | null }) {
    if (!detalle) return;
    setEnviando(true);
    try {
      await registrarDecision(detalle.id, {
        estado: "decidida",
        // WR-02: la causa marcada viaja con el POST — el backend valida que
        // la recomendación pertenezca a ella (o a la sugerida si no se cambió).
        causa_id: causaActivaId,
        recomendacion_id: recomendacionElegida?.id ?? null,
        texto_final: datos.textoFinal || null,
        responsable_id: datos.responsableId,
        registrado_por_id: datos.registradoPorId,
        apoyo_externo: datos.apoyoExterno || null,
        fecha_objetivo: datos.fechaObjetivo,
      });
      // D-05 (mecánica corregida): confirmación visible DE INMEDIATO; el
      // regreso al tablero ocurre tras el breve temporizador (limpio al
      // desmontar) — la Alert no puede desmontarse antes de verse.
      setExito(true);
      temporizadorNavegacion.current = setTimeout(() => navigate("/"), 1500);
    } catch {
      // WR-03: el fallo del registro se muestra DENTRO del paso 3 — el
      // formulario (con lo ya tecleado) permanece montado.
      setErrorRegistro(
        "No se pudo registrar la decisión. Compruebe su conexión e inténtelo de nuevo.",
      );
    } finally {
      setEnviando(false);
    }
  }

  async function anular() {
    if (!detalle) return;
    setAnularAbierto(false);
    setEnviando(true);
    try {
      // Contrato C-1 (03-01): la anulación es el MISMO POST con cuerpo
      // {estado:"anulada"} SOLO — el servidor hereda contenido y responsables
      // de la vigente. Jamás una llamada de borrado.
      await registrarDecision(detalle.id, { estado: "anulada" });
      setExito(true);
      temporizadorNavegacion.current = setTimeout(() => navigate("/"), 1500);
    } catch {
      // WR-03: igual que el registro — la Alert vive dentro del paso 3.
      setErrorRegistro("No se pudo registrar la decisión. Compruebe su conexión e inténtelo de nuevo.");
    } finally {
      setEnviando(false);
    }
  }

  if (error && !exito) {
    return (
      <Container className="evento-page">
        <Alert variant="danger">
          {error}
          <div className="d-flex gap-2 mt-2">
            <button type="button" className="btn btn-outline-secondary" onClick={() => void cargar()}>
              Reintentar
            </button>
            <button type="button" className="btn btn-outline-secondary" onClick={() => navigate("/")}>
              Volver al tablero
            </button>
          </div>
        </Alert>
      </Container>
    );
  }

  if (!detalle) {
    return (
      <Container className="evento-page">
        <Spinner animation="border" aria-hidden="true" size="sm" /> Cargando evento…
      </Container>
    );
  }

  // Defensa ante respuestas sin el arreglo de decisiones (p. ej. un stub que
  // devuelve {} en pruebas de navegación): tratarlo como historial vacío.
  const decisiones = detalle.decisiones ?? [];
  const vigente = decisiones.length > 0 ? decisiones[decisiones.length - 1] : null;
  // IN-06: la franja se muestra con su etiqueta es-CO centralizada — jamás
  // el valor crudo del backend ("manana", sin acento).
  const patronTexto = `según patrón: ${detalle.actor_principal_nombre} · ${etiquetaFranja(detalle.franja)} · ${detalle.interseccion_nombre}`;

  return (
    <Container className="evento-page">
      {/* Migas de regreso (copy bloqueado). */}
      <nav className="cp-crumb" aria-label="Migas de regreso">
        <Link to="/" className="cp-btn-volver">
          ← Volver al tablero
        </Link>
        <span className="cp-crumb-ruta">Tablero / Detalle del evento</span>
      </nav>

      {/* Encabezado del evento (tarjeta): ID mono, intersección, metadatos,
          pill simulados y PET titular con banda. */}
      <header className="cp-tarjeta ev-head" ref={encabezadoRef} tabIndex={-1}>
        <div>
          <span className="ev-id">EV-2026-{String(detalle.id).padStart(4, "0")}</span>
          <h1 className="ev-inter">{detalle.interseccion_nombre}</h1>
          <p className="ev-meta">
            {/* Fecha/hora del DETALLE: si la respuesta no trae el campo (p.
                ej. stub vacío en pruebas de navegación), no formatear — la
                pantalla real siempre lo trae servido por el backend (C-2). */}
            {(detalle.fecha_hora ? formatoFechaHora(detalle.fecha_hora) : "—")} · {etiquetaFranja(detalle.franja)} ·{" "}
            {detalle.actor_principal_nombre}
            {detalle.actor_secundario_nombre ? ` ↔ ${detalle.actor_secundario_nombre}` : ""}
          </p>
          {detalle.es_simulado && (
            <span className="cp-pill cp-pill-simulado">DATOS SIMULADOS</span>
          )}
        </div>
        <div className="ev-pet">
          <span className={`pet-num p-${detalle.banda}`}>{formatoPet(detalle.pet_segundos)}</span>
          <span className={claseBanda(detalle.banda)}>{textoBanda(detalle.banda)}</span>
        </div>
      </header>

      {/* Paso 1: evidencia en video + explicación completa repetida (D-04). */}
      <section className="cp-tarjeta">
        <h2 className="cp-seccion-titulo">
          <span className="cp-num-paso" aria-hidden="true">1</span> Evidencia en video
        </h2>
        <div className="ev-grid">
          <ReproductorEvidencia videoUrl={detalle.video_url} />
          <dl className="cp-explicacion">
            <dt>Fuente</dt>
            <dd>{detalle.fuente}</dd>
            <dt>Periodo</dt>
            <dd>{detalle.periodo || "—"}</dd>
            <dt>Casi-accidentes críticos en el periodo</dt>
            <dd>{detalle.recurrencia_critica} eventos críticos en el periodo</dd>
            <dt>Criterio aplicado</dt>
            <dd>{detalle.criterio}</dd>
            <dt>Limitación</dt>
            <dd>{detalle.limitaciones || "—"}</dd>
          </dl>
        </div>
      </section>

      {/* Paso 2: causa probable + recomendaciones (D-11, sketch 006). */}
      <section className="cp-tarjeta">
        <SelectorCausa
          causas={causas}
          causaActivaId={causaActivaId}
          causaSugerida={detalle.causa_sugerida}
          patronTexto={patronTexto}
          enSeleccionar={(causaId) => void cambiarCausa(causaId)}
        />
        {cargandoCausa ? (
          <p>
            <Spinner animation="border" size="sm" aria-hidden="true" /> Cargando catálogo de recomendaciones…
          </p>
        ) : (detalle.recomendaciones ?? []).length === 0 ? (
          <div>
            <p>No hay recomendaciones para esta causa en el catálogo.</p>
            <p className="cp-hint">Escriba una recomendación libre en el campo de abajo.</p>
          </div>
        ) : (
          <div className="cp-sugerencias">
            {(detalle.recomendaciones ?? []).map((rec) => (
              <TarjetaRecomendacion
                key={rec.id}
                recomendacion={rec}
                elegida={recomendacionElegida?.id === rec.id}
                enElegir={setRecomendacionElegida}
              />
            ))}
          </div>
        )}
      </section>

      {/* Vigente + historial (D-07): 0 decisiones → registro directo; 1+ →
          vigente + historial compacto. */}
      {vigente && (
        <section className="cp-tarjeta">
          <h2 className="cp-seccion-titulo">Decisión vigente</h2>
          <p>
            <span className="cp-pill cp-estado-inicial">{vigente.estado_etiqueta}</span>{" "}
            {vigente.texto_final} · v{vigente.version}
          </p>
          {vigente.estado === "decidida" && (
            <button
              type="button"
              className="btn btn-outline-danger"
              disabled={enviando}
              onClick={() => setAnularAbierto(true)}
            >
              Anular decisión
            </button>
          )}
          <h3 className="cp-historial-titulo">Historial de decisiones de este evento</h3>
          <ul className="cp-historial">
            {decisiones.map((d) => (
              <li key={d.id}>
                v{d.version} — {d.texto_final ?? d.recomendacion_titulo ?? "Decisión del catálogo"} —{" "}
                {formatoFechaHora(d.fecha_registro)} — {d.estado_etiqueta}
              </li>
            ))}
          </ul>
          <p className="cp-hint">La decisión vigente es la última versión.</p>
        </section>
      )}

      {/* Paso 3: registro de la decisión (D-06/D-09/D-10). */}
      <section className="cp-tarjeta">
        <h2 className="cp-seccion-titulo">
          <span className="cp-num-paso" aria-hidden="true">3</span> Registrar decisión
        </h2>
        {exito ? (
          <Alert variant="success">Decisión registrada ✓</Alert>
        ) : (
          <>
            {/* WR-03: la Alert del fallo de registro vive AQUÍ — el formulario
                no se desmonta y el trabajo ya tecleado se conserva. */}
            {errorRegistro && <Alert variant="danger">{errorRegistro}</Alert>}
            <FormularioDecision
              ejecutores={ejecutores}
              decisores={decisores}
              recomendacionElegida={recomendacionElegida}
              enviando={enviando}
              enRegistrar={(datos) => void registrar(datos)}
              enVolverSinGuardar={() => navigate("/")}
            />
          </>
        )}
      </section>

      <ConfirmacionAccion
        titulo="Anular decisión"
        mensaje="¿Anular la decisión de este caso? La decisión vigente quedará en el historial y el caso se marcará como anulado."
        etiquetaConfirmar="Anular"
        variante="danger"
        abierto={anularAbierto}
        enConfirmar={() => void anular()}
        enCancelar={() => setAnularAbierto(false)}
      />
    </Container>
  );
}

/** Pantalla de id inválido/inexistente (Pitfall 6) con enlace al tablero. */
function NoEncontrado() {
  return (
    <Container className="evento-page">
      <Alert variant="warning">
        <strong>Evento no encontrado.</strong> El caso que buscó no existe o fue
        retirado. Vuelva al <Link to="/">tablero</Link>.
      </Alert>
    </Container>
  );
}
