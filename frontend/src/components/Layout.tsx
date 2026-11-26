import { ReactNode, useState } from "react";
import { Alert, Button, Container, Form, Nav, Navbar } from "react-bootstrap";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { cambiarContrasena } from "../api/cliente";
import ConfirmacionAccion from "./ConfirmacionAccion";
import { useSesion } from "../contexto/SesionContexto";

interface LayoutProps {
  children: ReactNode;
}

/** Tag del chip por privilegio — pares de color EXISTENTES del tema (sin
 * colores nuevos; la tabla de usuarios usa el mismo par por rol). */
const CLASE_ROL: Record<string, string> = {
  administracion: "cp-chip dec",
  decision: "cp-chip enc",
  operacion: "cp-chip ope",
  consulta: "cp-chip cer",
};

const ETIQUETA_ROL: Record<string, string> = {
  consulta: "Consulta",
  decision: "Decisión",
  operacion: "Operación",
  administracion: "Administración",
};

function iniciales(nombre: string | undefined): string {
  // Defensivo: una carga de identidad degradada (p. ej. {} en entornos de
  // prueba) no debe tumbar el cascarón — el chip muestra "·".
  const partes = (nombre ?? "").trim().split(/\s+/).filter(Boolean);
  if (partes.length === 0) return "·";
  return partes
    .slice(0, 2)
    .map((parte) => parte.charAt(0).toUpperCase())
    .join("");
}

/**
 * Cascarón institucional (D-19): marca "Cali Previene", navegación Bootstrap
 * con la estructura lista para las pantallas de las fases 2–4.
 * El nombre de la fuente es "Plataforma central CGM Cali y analítica de
 * tráfico" — nunca otro (restricción de marca del proyecto).
 *
 * Fase 5 (sketch 011): con sesión activa la barra muestra el chip de
 * identidad (avatar + nombre + tag de rol), el botón "Cerrar sesión" (D-07)
 * y el terciario "Cambiar contraseña" (D-06); SIN sesión no hay menú ni
 * chip — el guardián redirige a /login.
 */
export default function Layout({ children }: LayoutProps) {
  const { sesion, cerrarSesion } = useSesion();
  const navigate = useNavigate();

  // Modal de cambio de contraseña (D-06/Pitfall 6).
  const [modalAbierto, setModalAbierto] = useState(false);
  const [actual, setActual] = useState("");
  const [nueva, setNueva] = useState("");
  const [guardando, setGuardando] = useState(false);
  const [errorModal, setErrorModal] = useState<string | null>(null);
  const [exitoModal, setExitoModal] = useState(false);

  async function salir(): Promise<void> {
    await cerrarSesion();
    navigate("/login");
  }

  function abrirModal(): void {
    setActual("");
    setNueva("");
    setErrorModal(null);
    setExitoModal(false);
    setModalAbierto(true);
  }

  async function guardarContrasena(): Promise<void> {
    setGuardando(true);
    setErrorModal(null);
    try {
      await cambiarContrasena(actual, nueva);
      setExitoModal(true);
    } catch (error) {
      setErrorModal((error as Error).message);
    } finally {
      setGuardando(false);
    }
  }

  return (
    <div className="d-flex flex-column min-vh-100 bg-body-tertiary">
      <Navbar expand="sm" variant="dark" bg="primary" className="shadow-sm">
        <Container>
          <Navbar.Brand as={Link} to="/">
            Cali Previene
          </Navbar.Brand>
          {sesion && (
            <>
              <Navbar.Toggle aria-controls="nav-principal" />
              <Navbar.Collapse id="nav-principal">
                <Nav className="ms-auto align-items-sm-center">
                  <Nav.Link as={NavLink} to="/" end>
                    Inicio
                  </Nav.Link>
                  {/* D-15: memoria de decisión — visible desde Fase 3; el control
                      fino por rol (lo prohibido ni aparece) llega con 05-03. */}
                  <Nav.Link as={NavLink} to="/decisiones">
                    Decisiones
                  </Nav.Link>
                  {/* Fase 4 (sketch 007): pantalla 6 de seguimiento — vencidos
                      siempre visibles. */}
                  <Nav.Link as={NavLink} to="/seguimiento">
                    Seguimiento
                  </Nav.Link>
                  {/* Fase 4 (S-09 = ambos): vista del comparativo antes/después. */}
                  <Nav.Link as={NavLink} to="/comparativos">
                    Comparativos
                  </Nav.Link>
                  <Nav.Link as={NavLink} to="/admin">
                    Administración
                  </Nav.Link>
                  <Nav.Item className="d-flex align-items-center gap-2 ms-sm-3 mt-2 mt-sm-0">
                    {/* Chip de identidad (sketch 011): ¿quién soy y qué puedo hacer? */}
                    <span
                      className="d-inline-flex align-items-center gap-2"
                      data-testid="chip-identidad"
                    >
                      <span className="cp-avatar" aria-hidden="true">
                        {iniciales(sesion.nombre)}
                      </span>
                      <span className="cp-chip-nombre">{sesion.nombre}</span>
                      <span className={CLASE_ROL[sesion.rol] ?? "cp-chip cer"}>
                        {ETIQUETA_ROL[sesion.rol] ?? sesion.rol}
                      </span>
                    </span>
                    <Button
                      variant="link"
                      size="sm"
                      className="text-decoration-none p-0 link-light"
                      onClick={abrirModal}
                      data-testid="boton-cambiar-contrasena"
                    >
                      Cambiar contraseña
                    </Button>
                    <Button
                      variant="outline-light"
                      size="sm"
                      onClick={salir}
                      data-testid="boton-cerrar-sesion"
                    >
                      Cerrar sesión
                    </Button>
                  </Nav.Item>
                </Nav>
              </Navbar.Collapse>
            </>
          )}
        </Container>
      </Navbar>
      <main className="flex-grow-1 py-4">{children}</main>
      <footer className="py-3 border-top bg-body">
        <Container>
          <small className="text-body-secondary">
            Secretaría de Movilidad de Santiago de Cali · Datos de la Plataforma
            central CGM Cali y analítica de tráfico
          </small>
        </Container>
      </footer>

      <ConfirmacionAccion
        titulo="Cambiar contraseña"
        mensaje="Elija una contraseña nueva de al menos 8 caracteres."
        etiquetaConfirmar="Guardar contraseña"
        variante="primary"
        abierto={modalAbierto}
        enConfirmar={guardarContrasena}
        enCancelar={() => setModalAbierto(false)}
        ocupado={guardando}
      >
        <Form className="mt-2">
          <Form.Group controlId="contrasena-actual" className="mb-3">
            <Form.Label>Contraseña actual</Form.Label>
            <Form.Control
              type="password"
              value={actual}
              onChange={(e) => setActual(e.target.value)}
              autoComplete="current-password"
            />
          </Form.Group>
          <Form.Group controlId="contrasena-nueva">
            <Form.Label>Contraseña nueva</Form.Label>
            <Form.Control
              type="password"
              value={nueva}
              onChange={(e) => setNueva(e.target.value)}
              autoComplete="new-password"
            />
          </Form.Group>
          {exitoModal && (
            <Alert variant="success" role="status" className="mt-3 mb-0">
              Su contraseña se actualizó.
            </Alert>
          )}
          {errorModal && (
            <Alert variant="danger" role="alert" className="mt-3 mb-0">
              {errorModal}
            </Alert>
          )}
        </Form>
      </ConfirmacionAccion>
    </div>
  );
}
