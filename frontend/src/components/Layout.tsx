import { ReactNode, useState } from "react";
import { Alert, Container, Dropdown, Form, Nav, Navbar } from "react-bootstrap";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { cambiarContrasena } from "../api/cliente";
import type { RolUsuario } from "../api/cliente";
import ConfirmacionAccion from "./ConfirmacionAccion";
import { useSesion } from "../contexto/SesionContexto";

interface LayoutProps {
  children: ReactNode;
}

/** Etiqueta legible del rol de acceso (es-CO) — el menú de usuario la
 * muestra bajo el nombre. "Administración" → "Administrador" (UAT
 * 26-nov-2026: la usuaria pidió ese nombre para el rol). */
const ETIQUETA_ROL: Record<string, string> = {
  consulta: "Consulta",
  decision: "Decisión",
  operacion: "Operador",
  administracion: "Administrador",
};
/** Secciones del menú por rol (sketch 011/UI-SPEC — tabla BLOQUEADA):
 * lo prohibido NI APARECE — sin candados, sin enlaces deshabilitados.
 * /exportar llega con 05-04: mientras tanto la ruta renderiza un placeholder
 * sobrio para no dejar un enlace muerto entre planes. */
interface Seccion {
  ruta: string;
  etiqueta: string;
  end?: boolean;
}

const SECCIONES_POR_ROL: Record<RolUsuario, Seccion[]> = {
  consulta: [
    { ruta: "/", etiqueta: "Tablero", end: true },
    { ruta: "/decisiones", etiqueta: "Decisiones" },
    { ruta: "/seguimiento", etiqueta: "Seguimiento" },
    { ruta: "/exportar", etiqueta: "Exportar" },
  ],
  decision: [
    { ruta: "/", etiqueta: "Tablero", end: true },
    { ruta: "/decisiones", etiqueta: "Decisiones" },
    { ruta: "/seguimiento", etiqueta: "Seguimiento" },
    { ruta: "/comparativos", etiqueta: "Comparativos" },
    { ruta: "/exportar", etiqueta: "Exportar" },
  ],
  operacion: [
    { ruta: "/", etiqueta: "Tablero", end: true },
    { ruta: "/mis-casos", etiqueta: "Mis casos" },
    { ruta: "/seguimiento", etiqueta: "Seguimiento" },
    { ruta: "/decisiones", etiqueta: "Decisiones" },
  ],
  administracion: [
    { ruta: "/", etiqueta: "Tablero", end: true },
    { ruta: "/decisiones", etiqueta: "Decisiones" },
    { ruta: "/seguimiento", etiqueta: "Seguimiento" },
    { ruta: "/comparativos", etiqueta: "Comparativos" },
    { ruta: "/admin", etiqueta: "Administración" },
    { ruta: "/exportar", etiqueta: "Exportar" },
  ],
};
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
              {/* UAT 26-nov-2026 (4ª iteración): el hamburger va AL LADO DE
                  "Cali Previene" (izquierda), no pegado al borde derecho —
                  el icono de usuario es el único a la derecha. El orden del
                  DOM (brand → toggle → collapse) + CSS cp-navbar-toggle
                  quita el ms-auto que Bootstrap le pone al toggle. */}
              <Navbar.Toggle aria-controls="nav-principal" className="cp-navbar-toggle" />
              <Navbar.Collapse id="nav-principal">
                {/* UAT 26-nov-2026 (3ª iteración): la navegación va a la
                    IZQUIERDA, junto a la marca; el icono de usuario queda
                    empujado a la derecha con ms-auto en su dropdown. */}
                <Nav className="align-items-sm-center">
                  {/* Fase 5 (sketch 011): el menú se arma SOLO con las
                      secciones del rol — lo prohibido ni aparece. */}
                  {SECCIONES_POR_ROL[sesion.rol].map((seccion) => (
                    <Nav.Link key={seccion.ruta} as={NavLink} to={seccion.ruta} end={seccion.end}>
                      {seccion.etiqueta}
                    </Nav.Link>
                  ))}
                </Nav>
                {/* UAT 26-nov-2026: icono de usuario sencillo a la derecha —
                    sin nombre ni chip en la barra; todo lo de la cuenta
                    vive en el menú (nombre + acciones). */}
                <Dropdown align="end" className="ms-auto" data-testid="menu-usuario">
                  <Dropdown.Toggle
                    variant="link"
                    className="cp-menu-usuario-toggle d-inline-flex align-items-center justify-content-center text-decoration-none"
                    aria-label="Menú de usuario"
                    data-testid="boton-menu-usuario"
                  >
                    {/* Icono de usuario sencillo (bi-person de Bootstrap Icons). */}
                    <svg
                      aria-hidden="true"
                      width="22"
                      height="22"
                      viewBox="0 0 16 16"
                      fill="currentColor"
                      focusable="false"
                    >
                      <path d="M3 14s-1 0-1-1 1-4 6-4 6 3 6 4-1 1-1 1H3Zm5-6a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z" />
                    </svg>
                  </Dropdown.Toggle>
                  <Dropdown.Menu className="dropdown-menu-end shadow-sm" data-testid="menu-usuario-panel">
                    {/* UAT 26-nov-2026 (5ª iteración): orden pedido — nombre
                        ("Admin"), rol en letra pequeña ("Administrador"),
                        Cambiar contraseña y Cerrar sesión como botón azul. */}
                    <Dropdown.Header className="cp-menu-usuario-nombre">{sesion.nombre}</Dropdown.Header>
                    <Dropdown.Header className="cp-menu-usuario-rol">
                      {ETIQUETA_ROL[sesion.rol] ?? sesion.rol}
                    </Dropdown.Header>
                    <Dropdown.Divider />
                    <Dropdown.Item onClick={abrirModal} data-testid="boton-cambiar-contrasena">
                      Cambiar contraseña
                    </Dropdown.Item>
                    <Dropdown.Item
                      onClick={salir}
                      className="cp-menu-item-primario"
                      data-testid="boton-cerrar-sesion"
                    >
                      Cerrar sesión
                    </Dropdown.Item>
                  </Dropdown.Menu>
                </Dropdown>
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
