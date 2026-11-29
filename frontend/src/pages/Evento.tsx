import { Alert, Container, Spinner } from "react-bootstrap";
import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import {
  CausaProbable,
  DetalleEvento,
  ErrorApi,
  Persona,
  Recomendacion,
  cerrarCaso,
  obtenerCausas,
  obtenerDetalleEvento,
  obtenerPersonas,
  registrarDecision,
} from "../api/cliente";
import ConfirmacionAccion from "../components/ConfirmacionAccion";
import FormularioDecision from "../components/FormularioDecision";
import { useSesion } from "../contexto/SesionContexto";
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
  // Fase 5 (sketch 011, D-01..D-04): las ACCIONES se condicionan por rol —
  // la información es transversal; la frontera real es require_rol (05-01).
  // puedeEjecutarOCerrar: la ruta /ejecucion/:id ya se guarda con roles en
  // App.tsx (RutaProtegida), así que aquí solo la decisión se condiciona.
  const { sesion } = useSesion();
  const puedeDecidir = sesion?.rol === "decision" || sesion?.rol === "administracion";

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
  // Fase 4 (D-06/D-07/D-08): acciones del decisor sobre el caso en seguimiento.
  const [cerrarAbierto, setCerrarAbierto] = useState(false);
  const [reintervencionAbierta, setReintervencionAbierta] = useState(false);
  const [cerradoOk, setCerradoOk] = useState(false);
  const [quienCierraNombre, setQuienCierraNombre] = useState("");
  const [quienCierraId, setQuienCierraId] = useState<number | null>(null);
  const [observacionesCierre, setObservacionesCierre] = useState("");
  const [errorCierre, setErrorCierre] = useState<string | null>(null);
  const [errorQuienCierra, setErrorQuienCierra] = useState<string | null>(null);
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
      // Enmienda D-05 (hallazgo HIGH de revisión 04-03): las decisiones NACEN
      // "en_curso" — el backend de 04-01 RECHAZA crear filas "decidida" con
      // 422, así que el payload JAMÁS envía "decidida".
      await registrarDecision(detalle.id, {
        estado: "en_curso",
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
    } catch (error) {
      // WR-03: el fallo del registro se muestra DENTRO del paso 3 — el
      // formulario (con lo ya tecleado) permanece montado.
      // Depuración UAT fase 03 (test 1): el mensaje genérico de conexión
      // enmascaraba el detail operable del backend (422/409/500 ya llegan
      // en español) y dejaba el fallo real sin diagnosticar. Solo un fallo
      // de RED (estado 0, envuelto por pedir()) conserva el mensaje de
      // conexión.
      setErrorRegistro(
        error instanceof ErrorApi && error.estado !== 0
          ? error.message
          : "No se pudo registrar la decisión. Compruebe su conexión e inténtelo de nuevo.",
      );
    } finally {
      setEnviando(false);
    }
  }

  /** D-06/D-08: cierre del caso por una identidad del catálogo de decisores. */
  async function cerrar() {
    if (!detalle || !vigente) return;
    // Resolver el id desde el nombre escrito (el datalist autocompleta, pero
    // el usuario puede teclear el nombre completo a mano).
    let idCierre = quienCierraId;
    if (idCierre === null && quienCierraNombre.trim()) {
      const elegido = decisores.find((p) => p.nombre === quienCierraNombre.trim());
      if (elegido) idCierre = elegido.id;
    }
    if (idCierre === null) {
      setErrorQuienCierra("Indique quién valida el cierre.");
      return;
    }
    setErrorQuienCierra(null);
    setEnviando(true);
    setErrorCierre(null);
    try {
      await cerrarCaso(vigente.id, {
        cerrada_por_id: idCierre,
        observaciones: observacionesCierre.trim() || null,
      });
      setCerrarAbierto(false);
      setCerradoOk(true);
      await cargar(); // recarga el detalle: estado ● Cerrada con evidencia
    } catch {
      setErrorCierre("No se pudo cerrar el caso. Compruebe su conexión e inténtelo de nuevo.");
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
    } catch (error) {
      // WR-03: igual que el registro — la Alert vive dentro del paso 3.
      // Mismo criterio de observabilidad: el detail del backend manda;
      // el mensaje de conexión queda solo para fallos de red (estado 0).
      setErrorRegistro(
        error instanceof ErrorApi && error.estado !== 0
          ? error.message
          : "No se pudo registrar la decisión. Compruebe su conexión e inténtelo de nuevo.",
      );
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
            {/* Ajuste 2 (2026-11-26): el rótulo lleva el alcance completo
                (intersección + mes + criterio); el valor no lo repite. */}
            <dt>
              Casi-accidentes críticos de esta intersección en {detalle.periodo || "—"} (PET &lt; 1 s)
            </dt>
            <dd>{detalle.recurrencia_critica} eventos críticos</dd>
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
            {/* Enmienda D-05: las decisiones nacen "● En curso al registrar". */}
            <span className={`cp-pill cp-punto pill-${vigente.estado}`}>{vigente.estado_etiqueta}</span>{" "}
            {vigente.texto_final} · v{vigente.version}
          </p>
          {/* Hallazgo UAT fase 03 (test 11, minor): a cargo de quién está el
              caso — el backend resuelve el nombre del responsable (C-2). */}
          {vigente.responsable_nombre && <p className="cp-hint">A cargo de: {vigente.responsable_nombre}</p>}
          {/* Hallazgo UAT fase 03 (test 10, major): con la Enmienda D-05 las
              decisiones NACEN "en_curso" — condicionar el botón a "decidida"
              lo escondía SIEMPRE para decisiones nuevas. C-1 permite anular
              cualquier vigente no anulada (el backend rechaza los demás
              estados con 409 operable). */}
          {/* Fase 5 (sketch 011): anular es acción de decisión — solo
              decisión/administración la ven (el backend rechaza con 403). */}
          {puedeDecidir && vigente.estado !== "anulada" && (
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
                {d.responsable_nombre && ` — a cargo de ${d.responsable_nombre}`}
              </li>
            ))}
          </ul>
          <p className="cp-hint">La decisión vigente es la última versión.</p>
        </section>
      )}

      {/* Fase 4 (EXEC-01/02): evidencia del ejecutor + acciones del decisor
          (solo estado "seguimiento" — D-05/D-06/D-07/D-08). */}
      {detalle.ejecucion && (
        <section className="cp-tarjeta" data-testid="bloque-evidencia">
          <h2 className="cp-seccion-titulo">Evidencia de la ejecución</h2>
          {detalle.ejecucion.evidencias.length > 0 && (
            <div className="evid-grid">
              {detalle.ejecucion.evidencias
                .filter((evidencia) => evidencia.tipo === "foto")
                .map((evidencia) => (
                  <a key={evidencia.id} href={evidencia.url_servida} target="_blank" rel="noreferrer">
                    <img
                      src={evidencia.url_servida}
                      alt={`Evidencia de la intervención en ${detalle.interseccion_nombre}`}
                      className="evid-foto"
                    />
                  </a>
                ))}
            </div>
          )}
          <dl className="cp-explicacion">
            <dt>Nota de quien ejecutó</dt>
            <dd>{detalle.ejecucion.nota}</dd>
            <dt>Fecha real de ejecución</dt>
            <dd>{formatoFechaHora(`${detalle.ejecucion.fecha_real}T00:00:00`)}</dd>
            {detalle.ejecucion.proxima_revision && (
              <>
                <dt>Próxima revisión</dt>
                <dd>{formatoFechaHora(`${detalle.ejecucion.proxima_revision}T00:00:00`)}</dd>
              </>
            )}
            <dt>Ejecutó</dt>
            <dd>{detalle.ejecucion.responsable_nombre}</dd>
          </dl>
        </section>
      )}

      {puedeDecidir && vigente?.estado === "seguimiento" && (
        <section className="cp-tarjeta" data-testid="acciones-decisor">
          <h2 className="cp-seccion-titulo">Acciones del decisor</h2>
          {cerradoOk && <Alert variant="success">Caso cerrado ✓</Alert>}
          {errorCierre && <Alert variant="danger">{errorCierre}</Alert>}
          <div className="d-flex flex-wrap gap-2">
            <button type="button" className="cp-btn-registrar" disabled={enviando} onClick={() => setCerrarAbierto(true)}>
              Cerrar caso
            </button>
            <button
              type="button"
              className="btn btn-outline-secondary"
              disabled={enviando}
              onClick={() => setReintervencionAbierta(true)}
            >
              Requiere nueva intervención
            </button>
          </div>
          <p className="cp-hint">
            Solo quien valida cierra el caso — distinto de quien ejecutó (no juez y parte).
          </p>
          {/* S-09 (ambos): entrada contextual al comparativo de la intersección. */}
          <Link
            className="btn btn-link btn-sm p-0 cp-ver"
            data-testid="evento-comparativo"
            to={`/comparativos?interseccion_id=${detalle.interseccion_id}`}
          >
            Ver comparativo ›
          </Link>
        </section>
      )}

      {/* Paso 3: registro de la decisión (D-06/D-09/D-10) — SOLO roles con
          facultad de decisión (sketch 011: lo prohibido ni aparece; consulta
          y operación ven el detalle en solo lectura). */}
      {puedeDecidir && (
      <section className="cp-tarjeta" id="paso-registro">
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
      )}

      <ConfirmacionAccion
        titulo="Anular decisión"
        mensaje="¿Anular la decisión de este caso? La decisión vigente quedará en el historial y el caso se marcará como anulado."
        etiquetaConfirmar="Anular"
        variante="danger"
        abierto={anularAbierto}
        enConfirmar={() => void anular()}
        enCancelar={() => setAnularAbierto(false)}
      />

      {/* Fase 4 (D-06/D-08): confirmación del cierre con identidad separada. */}
      <ConfirmacionAccion
        titulo="Cerrar caso"
        mensaje={`¿Cerrar el caso de ${detalle.interseccion_nombre}? Quedará cerrado con la evidencia registrada por ${detalle.ejecucion?.responsable_nombre ?? "el ejecutor"}.`}
        etiquetaConfirmar="Cerrar"
        variante="primary"
        abierto={cerrarAbierto}
        enConfirmar={() => void cerrar()}
        enCancelar={() => setCerrarAbierto(false)}
      >
        <div className="mb-3">
          <label className="small fw-semibold" htmlFor="quien-cierra">
            Cierra (quien valida) *
          </label>
          <input
            id="quien-cierra"
            className="form-control"
            list="decisores-cierre"
            // Controlado por NOMBRE (no por id): borrar/teclear no pierde el
            // valor; el id se resuelve al confirmar (o al escribir el nombre
            // exacto — datalist autocompleta).
            value={quienCierraNombre}
            onChange={(e) => {
              const nombre = e.target.value;
              setQuienCierraNombre(nombre);
              const elegido = decisores.find((p) => p.nombre === nombre);
              setQuienCierraId(elegido ? elegido.id : null);
              if (elegido) setErrorQuienCierra(null);
            }}
          />
          <datalist id="decisores-cierre">
            {decisores.map((p) => (
              <option key={p.id} value={p.nombre} />
            ))}
          </datalist>
          {errorQuienCierra && (
            <p className="cp-error-campo" role="alert">
              {errorQuienCierra}
            </p>
          )}
        </div>
        <div>
          <label className="small fw-semibold" htmlFor="observaciones-cierre">
            Observaciones (opcional)
          </label>
          <textarea
            id="observaciones-cierre"
            className="form-control"
            rows={2}
            maxLength={1000}
            value={observacionesCierre}
            onChange={(e) => setObservacionesCierre(e.target.value)}
          />
        </div>
      </ConfirmacionAccion>

      {/* D-07: guía el registro de la decisión v{n+1} — el POST existente
          nace "en_curso" y el caso vuelve a estar encargado. */}
      <ConfirmacionAccion
        titulo="Requiere nueva intervención"
        mensaje={`¿Requiere nueva intervención? Se abrirá el registro de una nueva decisión (v${(vigente?.version ?? 0) + 1}) y el caso volverá a En curso.`}
        etiquetaConfirmar="Registrar nueva decisión"
        variante="primary"
        abierto={reintervencionAbierta}
        enConfirmar={() => {
          setReintervencionAbierta(false);
          // Enfoca el formulario de decisión (paso 3) — el caso sigue en la
          // misma pantalla; al registrar v{n+1} nace en_curso (D-07).
          document.getElementById("paso-registro")?.scrollIntoView({ behavior: "smooth" });
        }}
        enCancelar={() => setReintervencionAbierta(false)}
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
