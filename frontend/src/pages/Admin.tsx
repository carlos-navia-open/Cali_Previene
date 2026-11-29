import { Alert, Button, Card, Col, Container, Form, Modal, Row, Spinner } from "react-bootstrap";
import { useEffect, useState } from "react";
import {
  CausaProbable,
  EstadoIngesta,
  ParametrosBandas,
  Recomendacion,
  UsuarioLista,
  cargarDatosDemostracion,
  crearCausa,
  crearRecomendacion,
  crearUsuario,
  desactivarUsuario,
  editarCausa,
  editarRecomendacion,
  editarUsuario,
  eliminarCausa,
  eliminarRecomendacion,
  guardarParametrosBandas,
  listarUsuarios,
  listarRecomendacionesAdmin,
  obtenerCausas,
  obtenerEstadoIngesta,
  obtenerParametrosBandas,
  purgarDatosSimulados,
  reactivarUsuario,
  recargarDatosSimulados,
  restablecerContrasena,
} from "../api/cliente";
import type { DatosRecomendacion, RecomendacionAdmin, RolUsuario } from "../api/cliente";
import ConfirmacionAccion from "../components/ConfirmacionAccion";
import ModalCatalogo from "../components/ModalCatalogo";
import ModalUsuario from "../components/ModalUsuario";
import { formatoFechaHora } from "../utils/formato";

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

/** Tag del rol por privilegio — pares de color EXISTENTES del tema (sketch 012). */
const CLASE_ROL: Record<string, string> = {
  administracion: "cp-rol-tag administracion",
  decision: "cp-rol-tag decision",
  operacion: "cp-rol-tag operacion",
  consulta: "cp-rol-tag consulta",
};

const ETIQUETA_ROL: Record<string, string> = {
  consulta: "Consulta",
  decision: "Decisión",
  operacion: "Operación",
  administracion: "Administración",
};

/** Avatar de iniciales (patrón del Layout) — 30px. */
function iniciales(nombre: string): string {
  const partes = (nombre ?? "").trim().split(/\s+/).filter(Boolean);
  if (partes.length === 0) return "·";
  return partes
    .slice(0, 2)
    .map((parte) => parte.charAt(0).toUpperCase())
    .join("");
}

/** Estado del modal de usuarios. */
type ModalEstado =
  | { abierto: false }
  | { abierto: true; modo: "alta" }
  | { abierto: true; modo: "edicion"; fila: UsuarioLista }
  | { abierto: true; modo: "contrasena"; fila: UsuarioLista };

/** Confirmación de desactivación con su fila destino. */
type ConfirmacionEstado = { abierto: false } | { abierto: true; fila: UsuarioLista };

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

  // Fase 5 (D-04/D-05/D-06/D-08): gestión de usuarios desde la interfaz.
  const [usuarios, setUsuarios] = useState<UsuarioLista[] | null>(null);
  const [errorUsuarios, setErrorUsuarios] = useState<string | null>(null);
  const [modal, setModal] = useState<ModalEstado>({ abierto: false });
  const [confirmacion, setConfirmacion] = useState<ConfirmacionEstado>({ abierto: false });
  const [ocupadoUsuarios, setOcupadoUsuarios] = useState(false);
  const [errorModal, setErrorModal] = useState<string | null>(null);
  const [exitoUsuarios, setExitoUsuarios] = useState<string | null>(null);
  // Contraseña temporal del modal pequeño (D-06).
  const [temporal, setTemporal] = useState("");

  // Fase 5 (D-04/D-13): CRUD del catálogo de recomendaciones/causas.
  const [seccionCatalogo, setSeccionCatalogo] = useState(false);
  const [causas, setCausas] = useState<CausaProbable[] | null>(null);
  const [recomendaciones, setRecomendaciones] = useState<RecomendacionAdmin[] | null>(null);
  const [filtroCausa, setFiltroCausa] = useState<number | null>(null);
  const [errorCatalogo, setErrorCatalogo] = useState<string | null>(null);
  const [exitoCatalogo, setExitoCatalogo] = useState<string | null>(null);
  const [ocupadoCatalogo, setOcupadoCatalogo] = useState(false);
  const [errorModalCatalogo, setErrorModalCatalogo] = useState<string | null>(null);
  const [modalCatalogo, setModalCatalogo] = useState<
    | { abierto: false }
    | { abierto: true; modo: "alta" }
    | { abierto: true; modo: "edicion"; fila: Recomendacion }
  >({ abierto: false });
  const [modalCausa, setModalCausa] = useState<
    | { abierto: false }
    | { abierto: true; modo: "alta" }
    | { abierto: true; modo: "edicion"; fila: CausaProbable }
  >({ abierto: false });
  const [nombreCausa, setNombreCausa] = useState("");
  const [errorModalCausa, setErrorModalCausa] = useState<string | null>(null);
  const [confirmarCatalogo, setConfirmarCatalogo] = useState<
    | { abierto: false }
    | { abierto: true; tipo: "causa"; fila: CausaProbable }
    | { abierto: true; tipo: "recomendacion"; fila: RecomendacionAdmin }
  >({ abierto: false });

  useEffect(() => {
    obtenerEstadoIngesta()
      .then(setEstado)
      .catch((error: Error) => setMensajeError(error.message));
    // COMP-03: lectura inicial de los umbrales vigentes (fila única de BD).
    obtenerParametrosBandas()
      .then(setUmbrales)
      .catch((error: Error) => setErrorUmbrales(error.message));
    // Fase 5 (D-04): listado de usuarios para la sección "Usuarios y roles".
    listarUsuarios()
      .then(setUsuarios)
      .catch((error: Error) => setErrorUsuarios(error.message));
  }, []);

  /** Carga el catálogo al abrir la sección (y tras cada operación). */
  async function cargarCatalogo(filtro: number | null = filtroCausa): Promise<void> {
    try {
      const [listaCausas, listaRecomendaciones] = await Promise.all([
        obtenerCausas(),
        listarRecomendacionesAdmin(filtro ?? undefined),
      ]);
      setCausas(listaCausas);
      setRecomendaciones(listaRecomendaciones);
    } catch (error) {
      setErrorCatalogo((error as Error).message);
    }
  }

  function abrirCatalogo(): void {
    setSeccionCatalogo(true);
    setErrorCatalogo(null);
    setExitoCatalogo(null);
    void cargarCatalogo();
  }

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

  /** Recarga el listado tras una operación de usuarios. */
  async function recargarUsuarios(): Promise<void> {
    try {
      setUsuarios(await listarUsuarios());
    } catch (error) {
      setErrorUsuarios((error as Error).message);
    }
  }

  /** Alta/edición desde ModalUsuario — el rol SIEMPRE llega (radios required). */
  async function guardarUsuario(
    nombre: string,
    usuario: string,
    rol: RolUsuario,
    contrasena: string,
  ): Promise<void> {
    if (modal.abierto && modal.modo === "alta") {
      setOcupadoUsuarios(true);
      setErrorModal(null);
      try {
        await crearUsuario({ nombre, usuario, contrasena, rol });
        setModal({ abierto: false });
        setExitoUsuarios(`Usuario ${usuario} creado.`);
        await recargarUsuarios();
      } catch (error) {
        setErrorModal((error as Error).message);
      } finally {
        setOcupadoUsuarios(false);
      }
    } else if (modal.abierto && modal.modo === "edicion") {
      setOcupadoUsuarios(true);
      setErrorModal(null);
      try {
        await editarUsuario(modal.fila.id, { nombre, usuario, rol });
        setModal({ abierto: false });
        setExitoUsuarios("Usuario actualizado.");
        await recargarUsuarios();
      } catch (error) {
        setErrorModal((error as Error).message);
      } finally {
        setOcupadoUsuarios(false);
      }
    }
  }

  /** Desactiva con confirmación (D-05: sin borrado, historial conservado). */
  async function desactivar(fila: UsuarioLista): Promise<void> {
    setOcupadoUsuarios(true);
    try {
      await desactivarUsuario(fila.id);
      setConfirmacion({ abierto: false });
      setExitoUsuarios(`${fila.nombre} quedó inactivo.`);
      await recargarUsuarios();
    } catch (error) {
      setConfirmacion({ abierto: false });
      setErrorUsuarios((error as Error).message);
    } finally {
      setOcupadoUsuarios(false);
    }
  }

  /** Asigna la contraseña temporal (D-06: entrega personal, sesiones mueren). */
  async function guardarTemporal(): Promise<void> {
    if (modal.abierto && modal.modo === "contrasena") {
      if (temporal.length < 8) {
        setErrorModal("La contraseña debe tener al menos 8 caracteres.");
        return;
      }
      setOcupadoUsuarios(true);
      setErrorModal(null);
      try {
        await restablecerContrasena(modal.fila.id, temporal);
        setModal({ abierto: false });
        setTemporal("");
        setExitoUsuarios(`Contraseña temporal asignada a ${modal.fila.nombre}. Entréguela personalmente.`);
        await recargarUsuarios();
      } catch (error) {
        setErrorModal((error as Error).message);
      } finally {
        setOcupadoUsuarios(false);
      }
    }
  }

  /** Reactiva una cuenta inactiva (D-05). */
  async function reactivar(fila: UsuarioLista): Promise<void> {
    setOcupadoUsuarios(true);
    try {
      await reactivarUsuario(fila.id);
      setExitoUsuarios(`${fila.nombre} quedó activo.`);
      await recargarUsuarios();
    } catch (error) {
      setErrorUsuarios((error as Error).message);
    } finally {
      setOcupadoUsuarios(false);
    }
  }

  /* ------------------------------------------------ CRUD del catálogo (D-04/D-13) */

  async function recargarCatalogo(): Promise<void> {
    try {
      const [listaCausas, listaRecomendaciones] = await Promise.all([
        obtenerCausas(),
        listarRecomendacionesAdmin(filtroCausa ?? undefined),
      ]);
      setCausas(listaCausas);
      setRecomendaciones(listaRecomendaciones);
    } catch (error) {
      setErrorCatalogo((error as Error).message);
    }
  }

  async function guardarRecomendacion(datos: DatosRecomendacion): Promise<void> {
    if (!modalCatalogo.abierto) return;
    setOcupadoCatalogo(true);
    setErrorModalCatalogo(null);
    try {
      if (modalCatalogo.modo === "alta") {
        await crearRecomendacion(datos);
        setExitoCatalogo("Recomendación creada.");
      } else {
        await editarRecomendacion(modalCatalogo.fila.id, datos);
        setExitoCatalogo("Recomendación actualizada.");
      }
      setModalCatalogo({ abierto: false });
      await recargarCatalogo();
    } catch (error) {
      setErrorModalCatalogo((error as Error).message);
    } finally {
      setOcupadoCatalogo(false);
    }
  }

  async function quitarRecomendacion(fila: RecomendacionAdmin): Promise<void> {
    setOcupadoCatalogo(true);
    try {
      await eliminarRecomendacion(fila.id);
      setConfirmarCatalogo({ abierto: false });
      setExitoCatalogo("Recomendación eliminada.");
      await recargarCatalogo();
    } catch (error) {
      // 409 (decisiones que la usan) u otro: mensaje operable del backend.
      setConfirmarCatalogo({ abierto: false });
      setErrorCatalogo((error as Error).message);
    } finally {
      setOcupadoCatalogo(false);
    }
  }

  async function guardarCausa(): Promise<void> {
    if (!modalCausa.abierto) return;
    const nombre = nombreCausa.trim();
    if (nombre === "") {
      setErrorModalCausa("Escriba el nombre de la causa.");
      return;
    }
    setOcupadoCatalogo(true);
    setErrorModalCausa(null);
    try {
      if (modalCausa.modo === "alta") {
        await crearCausa(nombre);
        setExitoCatalogo("Causa creada.");
      } else {
        await editarCausa(modalCausa.fila.id, nombre);
        setExitoCatalogo("Causa actualizada.");
      }
      setModalCausa({ abierto: false });
      setNombreCausa("");
      await recargarCatalogo();
    } catch (error) {
      setErrorModalCausa((error as Error).message);
    } finally {
      setOcupadoCatalogo(false);
    }
  }

  async function quitarCausa(fila: CausaProbable): Promise<void> {
    setOcupadoCatalogo(true);
    try {
      await eliminarCausa(fila.id);
      setConfirmarCatalogo({ abierto: false });
      setExitoCatalogo("Causa eliminada.");
      await recargarCatalogo();
    } catch (error) {
      // 409 del guard de referencias: mensaje operable en español.
      setConfirmarCatalogo({ abierto: false });
      setErrorCatalogo((error as Error).message);
    } finally {
      setOcupadoCatalogo(false);
    }
  }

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
          {seccionCatalogo ? (
            <>
              <Button
                variant="link"
                className="ps-0 text-decoration-none"
                data-testid="boton-regreso-catalogo"
                onClick={() => setSeccionCatalogo(false)}
              >
                ← Volver al panel
              </Button>
              <h1 className="h3 mb-1">Catálogo de recomendaciones</h1>
              <p className="text-body-secondary">
                Las intervenciones que el sistema sugiere según la causa del
                casi-accidente. Una recomendación usada por decisiones no se
                puede eliminar: la memoria de decisión se conserva.
              </p>
            </>
          ) : (
            <>
              <h1 className="h3 mb-1">Administración de datos</h1>
              <p className="text-body-secondary">
                Carga los casi-accidentes de la Plataforma central CGM Cali y
                analítica de tráfico para usar la aplicación.
              </p>
            </>
          )}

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

          {/* Fase 5 (D-04/D-13, sketch 012): sección "Catálogo de recomendaciones".
              La tarjeta 📋 del panel tiene destino: misma navegación de usuarios. */}
          {seccionCatalogo ? (
            <>
              {exitoCatalogo && (
                <Alert variant="success" role="status" data-testid="exito-catalogo" className="py-2">
                  {exitoCatalogo}
                </Alert>
              )}
              {errorCatalogo && (
                <Alert variant="danger" role="alert" data-testid="error-catalogo" className="py-2">
                  {errorCatalogo}
                </Alert>
              )}

              <Card className="shadow-sm mb-3" data-testid="seccion-catalogo">
                <Card.Body>
                  <div className="d-flex justify-content-between align-items-start mb-2 gap-2 flex-wrap">
                    <Form.Group controlId="filtro-causa" className="mb-0">
                      <Form.Label className="visually-hidden">Filtrar por causa</Form.Label>
                      <Form.Select
                        size="sm"
                        data-testid="filtro-causa"
                        value={filtroCausa ?? ""}
                        onChange={(e) => {
                          const valor = e.target.value === "" ? null : Number(e.target.value);
                          setFiltroCausa(valor);
                          void cargarCatalogo(valor);
                        }}
                      >
                        <option value="">Todas las causas</option>
                        {(causas ?? []).map((causa) => (
                          <option key={causa.id} value={causa.id}>
                            {causa.nombre}
                          </option>
                        ))}
                      </Form.Select>
                    </Form.Group>
                    <Button
                      variant="primary"
                      size="sm"
                      data-testid="boton-nueva-recomendacion"
                      onClick={() => {
                        setErrorModalCatalogo(null);
                        setModalCatalogo({ abierto: true, modo: "alta" });
                      }}
                    >
                      Nueva recomendación
                    </Button>
                  </div>
                  {recomendaciones === null ? (
                    <p className="text-body-secondary mb-0">Consultando catálogo…</p>
                  ) : recomendaciones.length === 0 ? (
                    <div className="text-center py-4">
                      <p className="text-body-secondary mb-2">
                        Todavía no hay recomendaciones para esta causa.
                      </p>
                      <Button
                        variant="outline-primary"
                        size="sm"
                        onClick={() => {
                          setErrorModalCatalogo(null);
                          setModalCatalogo({ abierto: true, modo: "alta" });
                        }}
                      >
                        Nueva recomendación
                      </Button>
                    </div>
                  ) : (
                    <div className="table-responsive">
                      <table className="table table-sm align-middle mb-0" data-testid="tabla-catalogo">
                        <thead>
                          <tr>
                            <th scope="col">Recomendación</th>
                            <th scope="col">Causa</th>
                            <th scope="col">Tipo</th>
                            <th scope="col">Responsable</th>
                            <th scope="col">Plazo</th>
                            <th scope="col">
                              <span className="visually-hidden">Acciones</span>
                            </th>
                          </tr>
                        </thead>
                        <tbody>
                          {recomendaciones.map((fila) => (
                            <tr key={fila.id} data-testid={`fila-recomendacion-${fila.id}`}>
                              <td>
                                <span className="d-block fw-semibold">{fila.titulo}</span>
                                <span className="cp-celda-secundaria">{fila.descripcion}</span>
                              </td>
                              <td>
                                <span className="cp-rol-tag consulta">{fila.causa_nombre}</span>
                              </td>
                              <td className="cp-celda-secundaria">{fila.tipo_intervencion || "—"}</td>
                              <td className="cp-celda-secundaria">{fila.responsable_tipico || "—"}</td>
                              <td className="cp-celda-secundaria">
                                {fila.plazo_tipico || "—"}
                                {fila.requiere_apoyo_externo && (
                                  <span className="d-block cp-celda-secundaria">Con apoyo externo</span>
                                )}
                              </td>
                              <td className="text-end">
                                <div className="d-flex gap-1 justify-content-end">
                                  <Button
                                    variant="link"
                                    size="sm"
                                    className="p-0 text-decoration-none"
                                    data-testid={`boton-editar-recomendacion-${fila.id}`}
                                    onClick={() => {
                                      setErrorModalCatalogo(null);
                                      setModalCatalogo({ abierto: true, modo: "edicion", fila });
                                    }}
                                  >
                                    Editar
                                  </Button>
                                  <Button
                                    variant="link"
                                    size="sm"
                                    className="p-0 text-decoration-none cp-accion-peligro"
                                    data-testid={`boton-eliminar-recomendacion-${fila.id}`}
                                    onClick={() =>
                                      setConfirmarCatalogo({ abierto: true, tipo: "recomendacion", fila })
                                    }
                                  >
                                    Eliminar
                                  </Button>
                                </div>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </Card.Body>
              </Card>

              {/* Causas probables: bloque compacto con editar/eliminar. */}
              <Card className="shadow-sm mb-3" data-testid="seccion-causas">
                <Card.Body>
                  <div className="d-flex justify-content-between align-items-start mb-2">
                    <Card.Title className="h6 mb-0">Causas probables</Card.Title>
                    <Button
                      variant="outline-primary"
                      size="sm"
                      data-testid="boton-nueva-causa"
                      onClick={() => {
                        setErrorModalCausa(null);
                        setNombreCausa("");
                        setModalCausa({ abierto: true, modo: "alta" });
                      }}
                    >
                      Nueva causa
                    </Button>
                  </div>
                  <div className="d-flex gap-2 flex-wrap">
                    {(causas ?? []).map((causa) => (
                      <span
                        key={causa.id}
                        className="cp-causa-chip"
                        data-testid={`chip-causa-${causa.id}`}
                      >
                        {causa.nombre}
                        <Button
                          variant="link"
                          size="sm"
                          className="p-0 text-decoration-none"
                          aria-label={`Editar causa ${causa.nombre}`}
                          onClick={() => {
                            setErrorModalCausa(null);
                            setNombreCausa(causa.nombre);
                            setModalCausa({ abierto: true, modo: "edicion", fila: causa });
                          }}
                        >
                          Editar
                        </Button>
                        <Button
                          variant="link"
                          size="sm"
                          className="p-0 text-decoration-none cp-accion-peligro"
                          aria-label={`Eliminar causa ${causa.nombre}`}
                          onClick={() => setConfirmarCatalogo({ abierto: true, tipo: "causa", fila: causa })}
                        >
                          Eliminar
                        </Button>
                      </span>
                    ))}
                  </div>
                </Card.Body>
              </Card>
            </>
          ) : (
          <>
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
                        Crítico: menos de {umbrales?.critico_max?.toFixed(2).replace(".", ",") ?? "—"} s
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
                        Alto: de {umbrales?.critico_max?.toFixed(2).replace(".", ",") ?? "—"} a{" "}
                        {umbrales?.alto_max?.toFixed(2).replace(".", ",") ?? "—"} s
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
                        Moderado: {umbrales?.alto_max?.toFixed(2).replace(".", ",") ?? "—"} s o más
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

          <Card className="shadow-sm mb-3" data-testid="card-catalogo">
            <Card.Body>
              <Card.Title>📋 Catálogo de recomendaciones</Card.Title>
              <Card.Text>
                Gestiona las intervenciones sugeridas y sus causas: lo que el
                sistema propone al decidir un caso.
              </Card.Text>
              <Button variant="primary" size="sm" onClick={abrirCatalogo}>
                Administrar catálogo
              </Button>
            </Card.Body>
          </Card>

          <Card className="shadow-sm mb-3">
            <Card.Body>
              <Card.Title>Usuarios y roles</Card.Title>
              <Card.Text>
                Quién ingresa al sistema y qué puede hacer. Un usuario
                desactivado conserva su historial; nunca se borra (D-05).
              </Card.Text>
              {exitoUsuarios && (
                <Alert variant="success" role="status" data-testid="exito-usuarios" className="py-2">
                  {exitoUsuarios}
                </Alert>
              )}
              {errorUsuarios && (
                <Alert variant="danger" role="alert" data-testid="error-usuarios" className="py-2">
                  {errorUsuarios}
                </Alert>
              )}
              {usuarios === null && errorUsuarios === null ? (
                <p className="text-body-secondary mb-0">Consultando usuarios…</p>
              ) : usuarios === null ? null : (
                <>
                  <div className="d-flex justify-content-end mb-2">
                    <Button
                      variant="primary"
                      size="sm"
                      data-testid="boton-nuevo-usuario"
                      onClick={() => {
                        setErrorModal(null);
                        setModal({ abierto: true, modo: "alta" });
                      }}
                    >
                      Nuevo usuario
                    </Button>
                  </div>
                  <div className="table-responsive">
                    <table className="table table-sm align-middle mb-0" data-testid="tabla-usuarios">
                      <thead>
                        <tr>
                          <th scope="col">Usuario</th>
                          <th scope="col">Rol</th>
                          <th scope="col">Estado</th>
                          <th scope="col">Último ingreso</th>
                          <th scope="col">
                            <span className="visually-hidden">Acciones</span>
                          </th>
                        </tr>
                      </thead>
                      <tbody>
                        {usuarios.map((fila) => (
                          <tr key={fila.id} data-testid={`fila-usuario-${fila.usuario}`}>
                            <td>
                              <div
                className={`d-flex align-items-center gap-2 ${fila.activo ? "" : "cp-usuario-inactivo"}`}
                              >
                                <span className="cp-avatar-sm" aria-hidden="true">
                                  {iniciales(fila.nombre)}
                                </span>
                                <span>
                                  <span className="d-block fw-semibold">{fila.nombre}</span>
                                  <span className="cp-usuario-cuenta">{fila.usuario}</span>
                                </span>
                              </div>
                            </td>
                            <td>
                              <span className={CLASE_ROL[fila.rol] ?? "cp-rol-tag consulta"}>
                                {ETIQUETA_ROL[fila.rol] ?? fila.rol}
                              </span>
                            </td>
                            <td>
                              {fila.activo ? (
                                <span className="cp-estado-activo">Activo</span>
                              ) : (
                                <span className="cp-estado-inactivo">Inactivo</span>
                              )}
                            </td>
                            <td>
                              {fila.ultimo_ingreso
                                ? formatoFechaHora(fila.ultimo_ingreso)
                                : "—"}
                            </td>
                            <td className="text-end">
                              <div className="d-flex gap-1 justify-content-end flex-wrap">
                                <Button
                                  variant="link"
                                  size="sm"
                                  className="p-0 text-decoration-none"
                                  data-testid={`boton-editar-${fila.usuario}`}
                                  onClick={() => {
                                    setErrorModal(null);
                                    setModal({ abierto: true, modo: "edicion", fila });
                                  }}
                                >
                                  Editar
                                </Button>
                                <Button
                                  variant="link"
                                  size="sm"
                                  className="p-0 text-decoration-none"
                                  data-testid={`boton-temporal-${fila.usuario}`}
                                  onClick={() => {
                                    setErrorModal(null);
                                    setTemporal("");
                                    setModal({ abierto: true, modo: "contrasena", fila });
                                  }}
                                >
                                  Asignar contraseña temporal
                                </Button>
                                {fila.activo ? (
                                  <Button
                                    variant="link"
                                    size="sm"
                                    className="p-0 text-decoration-none cp-accion-peligro"
                                    data-testid={`boton-desactivar-${fila.usuario}`}
                                    onClick={() => setConfirmacion({ abierto: true, fila })}
                                  >
                                    Desactivar
                                  </Button>
                                ) : (
                                  <Button
                                    variant="link"
                                    size="sm"
                                    className="p-0 text-decoration-none"
                                    data-testid={`boton-reactivar-${fila.usuario}`}
                                    onClick={() => void reactivar(fila)}
                                    disabled={ocupadoUsuarios}
                                  >
                                    Reactivar
                                  </Button>
                                )}
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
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
          </>
          )}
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

      {/* D-05: confirmación con el copy bloqueado del sketch 012 — explica
          que el historial se conserva (desactivar ≠ borrar). */}
      <ConfirmacionAccion
        titulo="Desactivar usuario"
        mensaje={
          confirmacion.abierto
            ? `¿Desactivar a ${confirmacion.fila.nombre}? No podrá ingresar al sistema, pero su historial de decisiones y ejecuciones se conserva.`
            : ""
        }
        etiquetaConfirmar="Sí, desactivar"
        variante="danger"
        abierto={confirmacion.abierto}
        enConfirmar={() => {
          if (confirmacion.abierto) void desactivar(confirmacion.fila);
        }}
        enCancelar={() => setConfirmacion({ abierto: false })}
      />

      {/* D-04/D-08: alta y edición — el rol llega SIEMPRE (radios required). */}
      <ModalUsuario
        abierto={modal.abierto && (modal.modo === "alta" || modal.modo === "edicion")}
        modo={modal.abierto && modal.modo === "edicion" ? "edicion" : "alta"}
        nombre={modal.abierto && modal.modo === "edicion" ? modal.fila.nombre : ""}
        usuario={modal.abierto && modal.modo === "edicion" ? modal.fila.usuario : ""}
        rol={modal.abierto && modal.modo === "edicion" ? modal.fila.rol : null}
        ocupado={ocupadoUsuarios}
        mensajeError={errorModal}
        enGuardar={(nombre, usuario, rol, contrasena) =>
          void guardarUsuario(nombre, usuario, rol, contrasena)
        }
        enCancelar={() => setModal({ abierto: false })}
      />

      {/* D-06: contraseña temporal — nota de entrega personal (sketch 012). */}
      <Modal
        show={modal.abierto && modal.modo === "contrasena"}
        onHide={() => setModal({ abierto: false })}
        centered
        aria-labelledby="titulo-modal-temporal"
      >
        <Modal.Header closeButton>
          <Modal.Title id="titulo-modal-temporal">Asignar contraseña temporal</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          <Form.Group controlId="modal-temporal">
            <Form.Label>Contraseña temporal</Form.Label>
            <Form.Control
              type="password"
              value={temporal}
              onChange={(e) => setTemporal(e.target.value)}
              minLength={8}
              autoComplete="new-password"
            />
            <Form.Text className="text-body-secondary">
              Mínimo 8 caracteres. Entréguela personalmente a{" "}
              {modal.abierto && modal.modo === "contrasena" ? modal.fila.nombre : ""}. La
              persona podrá cambiarla después con su contraseña actual.
            </Form.Text>
          </Form.Group>
          {errorModal && (
            <div className="alert alert-danger mt-3 mb-0" role="alert">
              {errorModal}
            </div>
          )}
        </Modal.Body>
        <Modal.Footer>
          <Button variant="outline-secondary" onClick={() => setModal({ abierto: false })}>
            Cancelar
          </Button>
          <Button
            variant="primary"
            onClick={() => void guardarTemporal()}
            disabled={ocupadoUsuarios}
          >
            Asignar contraseña
          </Button>
        </Modal.Footer>
      </Modal>

      {/* D-04/D-13: alta/edición de recomendación del catálogo (patrón ModalUsuario). */}
      <ModalCatalogo
        abierto={modalCatalogo.abierto}
        modo={modalCatalogo.abierto && modalCatalogo.modo === "edicion" ? "edicion" : "alta"}
        causas={causas ?? []}
        datos={
          modalCatalogo.abierto && modalCatalogo.modo === "edicion"
            ? { ...modalCatalogo.fila }
            : null
        }
        ocupado={ocupadoCatalogo}
        mensajeError={errorModalCatalogo}
        enGuardar={(datos) => void guardarRecomendacion(datos)}
        enCancelar={() => setModalCatalogo({ abierto: false })}
      />

      {/* Alta/edición de causa probable (modal pequeño, patrón del temporal). */}
      <Modal
        show={modalCausa.abierto}
        onHide={() => setModalCausa({ abierto: false })}
        centered
        aria-labelledby="titulo-modal-causa"
      >
        <form
          onSubmit={(e) => {
            e.preventDefault();
            void guardarCausa();
          }}
        >
          <Modal.Header closeButton>
            <Modal.Title id="titulo-modal-causa">
              {modalCausa.abierto && modalCausa.modo === "edicion"
                ? "Editar causa"
                : "Nueva causa"}
            </Modal.Title>
          </Modal.Header>
          <Modal.Body>
            <Form.Group controlId="modal-causa-nombre">
              <Form.Label>Nombre de la causa</Form.Label>
              <Form.Control
                type="text"
                value={nombreCausa}
                onChange={(e) => setNombreCausa(e.target.value)}
                maxLength={80}
                required
                autoComplete="off"
              />
              <Form.Text className="text-body-secondary">
                Describe qué provocó el casi-accidente (p. ej. «Distancia entre
                vehículos corta»).
              </Form.Text>
            </Form.Group>
            {errorModalCausa && (
              <div className="alert alert-danger mt-3 mb-0" role="alert">
                {errorModalCausa}
              </div>
            )}
          </Modal.Body>
          <Modal.Footer>
            <Button
              variant="outline-secondary"
              onClick={() => setModalCausa({ abierto: false })}
              disabled={ocupadoCatalogo}
            >
              Cancelar
            </Button>
            <Button variant="primary" type="submit" disabled={ocupadoCatalogo}>
              Guardar
            </Button>
          </Modal.Footer>
        </form>
      </Modal>

      {/* Confirmación de eliminación del catálogo — el 409 del guard de
          referencias llega como toast/alerta con su mensaje en español. */}
      <ConfirmacionAccion
        titulo={
          confirmarCatalogo.abierto && confirmarCatalogo.tipo === "causa"
            ? "Eliminar causa"
            : "Eliminar recomendación"
        }
        mensaje={
          confirmarCatalogo.abierto
            ? confirmarCatalogo.tipo === "causa"
              ? `¿Eliminar la causa «${confirmarCatalogo.fila.nombre}»? Si tiene recomendaciones asociadas, el sistema no permitirá eliminarla.`
              : `¿Eliminar la recomendación «${confirmarCatalogo.fila.titulo}»? Si hay decisiones que la usan, el sistema no permitirá eliminarla y la memoria de decisión se conserva.`
            : ""
        }
        etiquetaConfirmar="Sí, eliminar"
        variante="danger"
        abierto={confirmarCatalogo.abierto}
        enConfirmar={() => {
          if (confirmarCatalogo.abierto) {
            if (confirmarCatalogo.tipo === "causa") {
              void quitarCausa(confirmarCatalogo.fila);
            } else {
              void quitarRecomendacion(confirmarCatalogo.fila);
            }
          }
        }}
        enCancelar={() => setConfirmarCatalogo({ abierto: false })}
      />
    </Container>
  );
}
