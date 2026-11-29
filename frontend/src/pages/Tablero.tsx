import { Alert, Button, Card, Col, Container, Form, Pagination, Row } from "react-bootstrap";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import {
  ActorVialCatalogo,
  ErrorApi,
  Indicadores,
  InterseccionCatalogo,
  Periodo,
  Prioridad,
  obtenerActores,
  obtenerIndicadores,
  obtenerIntersecciones,
  obtenerPeriodos,
  obtenerPrioridades,
} from "../api/cliente";
import CoachMark from "../components/CoachMark";
import FiltrosTablero, { FranjaValor } from "../components/FiltrosTablero";
import IndicadoresMes from "../components/IndicadoresMes";
import TablaPrioridades from "../components/TablaPrioridades";
import PanelExplicacion from "../components/PanelExplicacion";
import { guardarFijadas, leerFijadas } from "../utils/preferencias";

interface Filtros {
  anio: number | null;
  mes: number | null;
  interseccionId: number | null;
  actorId: number | null;
  franja: FranjaValor | null;
  /** D-17: filtro rápido de pendientes (03-05). */
  soloSinDecision: boolean;
  /** WR-02: paginación offset/limit del contrato del endpoint (UI-SPEC paso 8). */
  offset: number;
}

const FILTROS_INICIALES: Filtros = {
  anio: null,
  mes: null,
  interseccionId: null,
  actorId: null,
  franja: null,
  soloSinDecision: false,
  offset: 0,
};

/** Tamaño de página del tablero (WR-02, UI-SPEC paso 8). */
const EVENTOS_POR_PAGINA = 25;

/**
 * Aviso ÚNICO de fuente y limitaciones (ENMIENDA D-13 2026-11-20, G-02-16):
 * literal EXACTO fijado en el UI-SPEC. Se muestra UNA sola vez al pie del
 * tablero — nunca por evento dentro del panel. SIEMPRE visible (con datos,
 * vacío o cargando).
 */
const AVISO_FUENTE_LIMITACIONES =
  "Fuente de los datos: Plataforma central CGM Cali y analítica de tráfico (simulada). " +
  "Limitaciones del piloto: datos de demostración generados a partir de agregados " +
  "reales; no sustituyen la operación de la plataforma.";

/**
 * Páginas visibles con elipsis (WR-02): primera, última y la vecindad de la
 * página actual — evita cientos de botones con datasets grandes.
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

/**
 * Tablero de prioridades (D-03): la ruta `/` del funcionario. Una prioridad
 * = un evento nearness (D-01); la cascada se calcula en el backend (PRIOR-01)
 * y esta pantalla la presenta con su explicación (PRIOR-02). Selector de mes
 * en el encabezado (D-09, UI-SPEC paso 2), indicadores del mes (D-16) y
 * filtros (D-10) comparten el mismo conjunto filtrado (Pitfall 8). Fijar una
 * intersección ES filtrar por ella (D-17) y persiste en el navegador (D-18).
 */
export default function Tablero() {
  const [filtros, setFiltros] = useState<Filtros>(FILTROS_INICIALES);
  const [periodos, setPeriodos] = useState<Periodo[]>([]);
  const [intersecciones, setIntersecciones] = useState<InterseccionCatalogo[]>([]);
  const [actores, setActores] = useState<ActorVialCatalogo[]>([]);
  const [prioridades, setPrioridades] = useState<Prioridad[] | null>(null);
  const [total, setTotal] = useState(0);
  const [indicadores, setIndicadores] = useState<Indicadores | null>(null);
  const [cargandoIndicadores, setCargandoIndicadores] = useState(true);
  const [error, setError] = useState<string | null>(null);
  /** WR-01: catálogos cargados — gate de la primera consulta de datos. */
  const [catalogosListos, setCatalogosListos] = useState(false);
  const [fijadas, setFijadas] = useState<number[]>([]);
  const [seleccionada, setSeleccionada] = useState<Prioridad | null>(null);
  /** WR-01: identificador de la última solicitud; solo su respuesta actualiza. */
  const solicitudVigente = useRef(0);

  // Preferencia persistente (D-18): cargar al montar con degradación silenciosa.
  // WR-03/D-17: la fijación es SINGULAR — si una versión anterior dejó varias,
  // la vigente es la última (la que aplicaba el filtro) y al restaurarla el
  // tablero vuelve a mostrar solo esa intersección, igual que al fijarla.
  useEffect(() => {
    const restauradas = leerFijadas();
    const vigente = restauradas.length > 0 ? [restauradas[restauradas.length - 1]] : [];
    setFijadas(vigente);
    if (vigente.length > 0) {
      setFiltros((f) => ({ ...f, interseccionId: vigente[0] }));
    }
  }, []);

  // Catálogos + periodos: una sola carga al montar.
  useEffect(() => {
    async function cargarCatalogos() {
      try {
        const [interseccionesCargadas, actoresCargados, periodosCargados] = await Promise.all([
          obtenerIntersecciones(),
          obtenerActores(),
          obtenerPeriodos(),
        ]);
        setIntersecciones(interseccionesCargadas);
        setActores(actoresCargados);
        setPeriodos(periodosCargados);
        // D-09: al entrar, el mes más reciente CON DATOS (nunca el reloj del
        // navegador — Pitfall 11).
        if (periodosCargados.length > 0) {
          const reciente = periodosCargados[0];
          setFiltros((f) => ({ ...f, anio: reciente.anio, mes: reciente.mes }));
        }
      } catch (e) {
        setError(e instanceof ErrorApi ? e.message : "Error inesperado.");
      } finally {
        setCatalogosListos(true);
      }
    }
    void cargarCatalogos();
  }, []);

  // Lista + indicadores: en cada cambio de mes o filtros, con los MISMOS
  // query params (D-02/D-11 — coherencia lista↔resumen por contrato).
  // WR-01: cada respuesta obsoleta se descarta — solo la última solicitud
  // vigente actualiza el estado, sin importar el orden en que lleguen.
  const cargarDatos = useCallback(async () => {
    const idSolicitud = ++solicitudVigente.current;
    setError(null);
    setPrioridades(null);
    setCargandoIndicadores(true);
    const parametros = {
      anio: filtros.anio ?? undefined,
      mes: filtros.mes ?? undefined,
      interseccion_id: filtros.interseccionId ?? undefined,
      actor_id: filtros.actorId ?? undefined,
      franja: filtros.franja ?? undefined,
      solo_sin_decision: filtros.soloSinDecision ? true : undefined,
      offset: filtros.offset,
      limit: EVENTOS_POR_PAGINA,
    };
    try {
      const [pagina, resumen] = await Promise.all([
        obtenerPrioridades(parametros),
        obtenerIndicadores(parametros),
      ]);
      if (idSolicitud !== solicitudVigente.current) return; // respuesta obsoleta: descartar
      setPrioridades(pagina.prioridades);
      setTotal(pagina.total);
      setIndicadores(resumen);
    } catch (e) {
      if (idSolicitud !== solicitudVigente.current) return; // error de una tanda vieja
      setError(e instanceof ErrorApi ? e.message : "Error inesperado.");
    } finally {
      if (idSolicitud === solicitudVigente.current) setCargandoIndicadores(false);
    }
  }, [filtros]);

  useEffect(() => {
    // WR-01: con meses con datos, la carga inicial espera el periodo (D-09) —
    // NUNCA se piden cifras globales bajo un mes seleccionado, y cada
    // respuesta obsoleta se descarta. Con la BD vacía (periodos = [] ya con
    // catálogos listos) sí se consulta una vez: la respuesta vacía alimenta
    // el estado D-08 sin cifras que puedan confundir.
    if (!catalogosListos) return;
    if (periodos.length > 0 && (filtros.anio === null || filtros.mes === null)) return;
    void cargarDatos();
  }, [cargarDatos, catalogosListos, periodos.length]);

  // D-17: fijar = filtrar. WR-03: la fijación es SINGULAR — fijar una
  // intersección reemplaza la anterior (una sola estrella encendida = un solo
  // filtro efectivo, coherente con aria-pressed). Quitarla devuelve el
  // tablero a todas las intersecciones.
  function alternarFijado(interseccionId: number) {
    // IN-05: el cálculo sale del updater (que debe ser puro); la persistencia
    // y el filtro se ejecutan como sentencias normales, una sola vez.
    const nuevas = fijadas.includes(interseccionId) ? [] : [interseccionId];
    setFijadas(nuevas);
    guardarFijadas(nuevas);
    setFiltros((f) => ({
      ...f,
      interseccionId: nuevas.length > 0 ? nuevas[0] : null,
      offset: 0,
    }));
  }

  function limpiarFiltros() {
    // WR-04/D-18: "Limpiar filtros" restablece SOLO los filtros de consulta;
    // NUNCA borra la fijación persistente (localStorage intacto) — el filtro
    // de intersección vuelve a la fijación vigente si existe.
    setFiltros((f) => ({
      ...f,
      interseccionId: fijadas.length > 0 ? fijadas[0] : null,
      actorId: null,
      franja: null,
      offset: 0,
    }));
  }

  const nombresIntersecciones = useMemo(
    () => Object.fromEntries(intersecciones.map((i) => [i.id, i.nombre])),
    [intersecciones],
  );
  const nombresActores = useMemo(
    () => Object.fromEntries(actores.map((a) => [a.id, a.nombre])),
    [actores],
  );

  const mesSeleccionado = periodos.find((p) => p.anio === filtros.anio && p.mes === filtros.mes);
  const vacioGlobal = periodos.length === 0;
  // WR-02: paginación real debajo de la tabla (UI-SPEC paso 8).
  const totalPaginas = Math.max(1, Math.ceil(total / EVENTOS_POR_PAGINA));
  const paginaActual = Math.floor(filtros.offset / EVENTOS_POR_PAGINA) + 1;

  function cambiarPagina(pagina: number) {
    setFiltros((f) => ({ ...f, offset: (pagina - 1) * EVENTOS_POR_PAGINA }));
  }

  return (
    <Container fluid="lg">
      <CoachMark />

      <Row className="align-items-end mb-3">
        <Col md={7}>
          <h1 className="h3 mb-1">Bienvenido a Cali Previene</h1>
          <p className="text-muted mb-0">
            Prioridades explicadas para prevenir accidentes antes de que
            ocurran, a partir de los casi-accidentes que detecta la Plataforma
            central CGM Cali y analítica de tráfico en las intersecciones SAST
            monitoreadas.
          </p>
        </Col>
        {/* D-09/UI-SPEC paso 2: selector de mes SIEMPRE visible y destacado
            en el encabezado, arriba a la derecha junto al título. */}
        <Col md={5} className="mt-3 mt-md-0">
          <Form.Label className="small fw-semibold mb-1" htmlFor="selector-mes">
            Mes
          </Form.Label>
          <Form.Select
            id="selector-mes"
            data-testid="selector-mes"
            className="border-2 cp-selector-mes"
            value={filtros.anio !== null && filtros.mes !== null ? `${filtros.anio}-${filtros.mes}` : ""}
            onChange={(e) => {
              const [anio, mes] = e.target.value.split("-").map(Number);
              // Cambiar de mes reinicia la paginación (WR-02).
              setFiltros((f) => ({ ...f, anio, mes, offset: 0 }));
            }}
          >
            {periodos.length === 0 && <option value="">Sin meses cargados</option>}
            {periodos.map((p) => (
              <option key={`${p.anio}-${p.mes}`} value={`${p.anio}-${p.mes}`}>
                {p.etiqueta}
              </option>
            ))}
          </Form.Select>
        </Col>
      </Row>

      {error !== null && (
        <Alert variant="danger" className="d-flex justify-content-between align-items-center">
          <span>{error}</span>
          {/* UI-SPEC estado de error: presentar el fallo y permitir reintentar. */}
          <button type="button" className="btn btn-outline-danger btn-sm" onClick={() => void cargarDatos()}>
            Reintentar
          </button>
        </Alert>
      )}

      {/* Ajuste 2 (2026-11-26): la cola del rótulo de críticos refleja si hay
          filtros activos (el mes NO cuenta — la tarjeta ya dice "del mes"). */}
      <IndicadoresMes
        indicadores={indicadores}
        cargando={cargandoIndicadores}
        etiquetaMes={mesSeleccionado?.etiqueta ?? null}
        filtrosActivos={
          filtros.interseccionId !== null ||
          filtros.actorId !== null ||
          filtros.franja !== null ||
          filtros.soloSinDecision
        }
      />

      <FiltrosTablero
        intersecciones={intersecciones}
        actores={actores}
        interseccionId={filtros.interseccionId}
        actorId={filtros.actorId}
        franja={filtros.franja}
        soloSinDecision={filtros.soloSinDecision}
        onInterseccion={(id) => setFiltros((f) => ({ ...f, interseccionId: id, offset: 0 }))}
        onActor={(id) => setFiltros((f) => ({ ...f, actorId: id, offset: 0 }))}
        onFranja={(franja) => setFiltros((f) => ({ ...f, franja, offset: 0 }))}
        onSoloSinDecision={(activo) => setFiltros((f) => ({ ...f, soloSinDecision: activo, offset: 0 }))}
      />

      {prioridades !== null && prioridades.length === 0 && (
        <Alert variant="light" className="border" data-testid="estado-vacio">
          {vacioGlobal ? (
            /* D-08: el vacío real es una BD sin enlazar/cargar. */
            <>
              <strong>No se han presentado eventos en las intersecciones.</strong>{" "}
              Verifique que la base de datos esté correctamente enlazada y cargada.
              <div className="mt-2">
                {/* Copy bloqueado UI-SPEC: acción "Ir a administración".
                    IN-05: navegación por el cliente (Link, no <a href> crudo). */}
                <Link to="/admin" className="btn btn-primary btn-sm">
                  📡 Ir a administración
                </Link>
              </div>
            </>
          ) : (
            /* Filtros sin resultados: copy bloqueado + acción de limpieza. */
            <>
              Ningún evento coincide con los filtros.
              <div className="mt-2">
                <Button variant="outline-secondary" size="sm" onClick={limpiarFiltros}>
                  Limpiar filtros
                </Button>
              </div>
            </>
          )}
        </Alert>
      )}

      {prioridades !== null && prioridades.length > 0 && (
        <Card className="shadow-sm">
          <Card.Body>
            <Card.Title>
              Prioridades{mesSeleccionado ? ` — ${mesSeleccionado.etiqueta}` : ""}
            </Card.Title>
            {/* Red de seguridad (UI-SPEC paso 6): ayuda de clic bajo el título. */}
            <p className="text-muted small">
              Haga clic en cualquier evento para ver por qué es prioritaria y su video.
            </p>
            {/* D-02: UNA sola lista ordenada por la cascada del backend;
                WR-02: paginación offset/limit del contrato del endpoint — el
                rank 1-based del backend continúa entre páginas sin solaparse. */}
            <TablaPrioridades
              prioridades={prioridades}
              nombresIntersecciones={nombresIntersecciones}
              nombresActores={nombresActores}
              fijadas={fijadas}
              enAbrirDetalle={setSeleccionada}
              enAlternarFijado={alternarFijado}
            />
            {/* D-16 (sketch 005): leyenda de chips al pie de la tabla — copy bloqueado. */}
            <p className="text-muted small mb-0 mt-2" data-testid="leyenda-chips">
              ✓ Decidida · ✕ Anulada · ○ Sin decisión — El estado se registra desde el detalle del evento.
            </p>
            {totalPaginas > 1 && (
              <>
                <p className="text-muted small mb-1 mt-2">
                  Mostrando {filtros.offset + 1}–{filtros.offset + prioridades.length} de {total} eventos del periodo.
                </p>
                {/* UI-SPEC paso 8: Pagination debajo de la tabla, en español. */}
                <Pagination className="justify-content-center mb-0" data-testid="paginacion">
                  <Pagination.First
                    onClick={() => cambiarPagina(1)}
                    disabled={paginaActual === 1}
                    aria-label="Primera página"
                  />
                  <Pagination.Prev
                    onClick={() => cambiarPagina(paginaActual - 1)}
                    disabled={paginaActual === 1}
                    aria-label="Página anterior"
                  />
                  {rangoPaginas(paginaActual, totalPaginas).map((p, indice) =>
                    p === "…" ? (
                      <Pagination.Ellipsis key={`elipsis-${indice}`} />
                    ) : (
                      <Pagination.Item
                        key={p}
                        active={p === paginaActual}
                        onClick={() => cambiarPagina(p)}
                        aria-label={`Página ${p}`}
                      >
                        {p}
                      </Pagination.Item>
                    ),
                  )}
                  <Pagination.Next
                    onClick={() => cambiarPagina(paginaActual + 1)}
                    disabled={paginaActual === totalPaginas}
                    aria-label="Página siguiente"
                  />
                  <Pagination.Last
                    onClick={() => cambiarPagina(totalPaginas)}
                    disabled={paginaActual === totalPaginas}
                    aria-label="Última página"
                  />
                </Pagination>
              </>
            )}
          </Card.Body>
        </Card>
      )}

      {/* ENMIENDA G-02-16: aviso único de fuente/limitaciones al pie del
          tablero, SIEMPRE renderizado (sin condicional). */}
      <p className="text-muted small mb-0 mt-3" data-testid="aviso-fuente">
        {AVISO_FUENTE_LIMITACIONES}
      </p>

      <PanelExplicacion
        prioridad={seleccionada}
        nombreInterseccion={
          seleccionada ? (nombresIntersecciones[seleccionada.interseccion_id] ?? `Intersección ${seleccionada.interseccion_id}`) : ""
        }
        nombreActorPrincipal={
          seleccionada ? (nombresActores[seleccionada.actor_principal_id] ?? `Actor ${seleccionada.actor_principal_id}`) : ""
        }
        nombreActorSecundario={
          seleccionada?.actor_secundario_id !== null && seleccionada !== null
            ? (nombresActores[seleccionada.actor_secundario_id] ?? `Actor ${seleccionada.actor_secundario_id}`)
            : null
        }
        abierto={seleccionada !== null}
        enCerrar={() => setSeleccionada(null)}
      />
    </Container>
  );
}
