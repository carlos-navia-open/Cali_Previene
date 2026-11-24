import { ReactNode } from "react";
import { Container, Nav, Navbar } from "react-bootstrap";
import { Link, NavLink } from "react-router-dom";

interface LayoutProps {
  children: ReactNode;
}

/**
 * Cascarón institucional (D-19): marca "Cali Previene", navegación Bootstrap
 * con la estructura lista para las pantallas de las fases 2–4.
 * El nombre de la fuente es "Plataforma central CGM Cali y analítica de
 * tráfico" — nunca otro (restricción de marca del proyecto).
 */
export default function Layout({ children }: LayoutProps) {
  return (
    <div className="d-flex flex-column min-vh-100 bg-body-tertiary">
      <Navbar expand="sm" variant="dark" bg="primary" className="shadow-sm">
        <Container>
          <Navbar.Brand as={Link} to="/">
            Cali Previene
          </Navbar.Brand>
          <Navbar.Toggle aria-controls="nav-principal" />
          <Navbar.Collapse id="nav-principal">
            <Nav className="ms-auto">
              <Nav.Link as={NavLink} to="/" end>
                Inicio
              </Nav.Link>
              {/* D-15: memoria de decisión — visible desde Fase 3; el control
                  por roles llega con el login de Fase 5. */}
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
            </Nav>
          </Navbar.Collapse>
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
    </div>
  );
}
