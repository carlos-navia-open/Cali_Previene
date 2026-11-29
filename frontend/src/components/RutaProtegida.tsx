/**
 * Guardián de rutas (Fase 5, ROLE-01; sketch 011) — guard + aterrizaje por rol.
 *
 * Mientras se resuelve la identidad muestra un girador centrado; sin sesión
 * activa redirige a /login conservando la ruta solicitada (state.from) para
 * volver tras ingresar. Con la prop `roles` (05-03, hallazgo F-4 de
 * REVIEWS.md — AMPLÍA el guard básico de 05-01, no lo re-implementa): si el
 * rol de la sesión no está permitido, redirige al ATERRIZAJE natural del rol
 * + toast "Esa sección no está disponible para tu rol." — nunca una página
 * de error 403 (sketch 011: lo prohibido ni aparece; la frontera real sigue
 * siendo la dependencia require_rol del backend).
 */
import { ReactNode, useState } from "react";
import { Col, Container, Row, Spinner } from "react-bootstrap";
import { Navigate, useLocation } from "react-router-dom";
import Toast from "react-bootstrap/Toast";
import ToastContainer from "react-bootstrap/ToastContainer";
import { useSesion } from "../contexto/SesionContexto";
import type { RolUsuario } from "../api/cliente";

interface RutaProtegidaProps {
  children: ReactNode;
  /** Roles permitidos en la ruta — ausente = cualquier rol autenticado. */
  roles?: RolUsuario[];
}

/** Aterrizaje natural por rol (sketch 011): consulta/decisión → Tablero,
 * operación → Mis casos, administración → Panel de administración. */
export const ATERRIZAJE_POR_ROL: Record<RolUsuario, string> = {
  consulta: "/",
  decision: "/",
  operacion: "/mis-casos",
  administracion: "/admin",
};

export default function RutaProtegida({ children, roles }: RutaProtegidaProps) {
  const { sesion, cargando } = useSesion();
  const location = useLocation();
  // El toast de acceso directo sobrevive a la redirección: se levanta en el
  // render del aterrizaje y se apaga a los ~4 s (patrón Toast de Login).
  const [toastVisible, setToastVisible] = useState(false);

  if (cargando) {
    return (
      <Container className="py-5">
        <Row className="justify-content-center">
          <Col className="text-center py-5" xs="auto">
            <Spinner animation="border" role="status" aria-label="Cargando" />
            <p className="text-body-secondary mt-3 mb-0">Verificando…</p>
          </Col>
        </Row>
      </Container>
    );
  }

  if (!sesion) {
    return <Navigate replace state={{ from: location.pathname }} to="/login" />;
  }

  // URL directa fuera del rol (sketch 011): al aterrizaje del rol + toast —
  // JAMÁS una página de error 403. El control real es require_rol (05-01).
  if (roles && !roles.includes(sesion.rol)) {
    const aterrizaje = ATERRIZAJE_POR_ROL[sesion.rol] ?? "/";
    return (
      <>
        <Navigate replace state={{ from: location.pathname }} to={aterrizaje} />
        <ToastContainer position="top-center" className="p-3">
          <Toast
            onClose={() => setToastVisible(false)}
            show={toastVisible}
            delay={4000}
            autohide
            bg="warning"
            data-testid="toast-rol"
          >
            <Toast.Body>Esa sección no está disponible para tu rol.</Toast.Body>
          </Toast>
        </ToastContainer>
      </>
    );
  }

  return <>{children}</>;
}
