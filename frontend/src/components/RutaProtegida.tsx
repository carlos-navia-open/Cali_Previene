/**
 * Guardián de rutas (Fase 5, ROLE-01) — guard básico.
 *
 * Mientras se resuelve la identidad muestra un girador centrado; sin sesión
 * activa redirige a /login conservando la ruta solicitada (state.from) para
 * volver tras ingresar. La ampliación con la prop `roles` (aterrizaje del
 * rol + toast "Esa sección no está disponible para tu rol.") la añade el
 * plan 05-03 sobre esta base (hallazgo F-4 de REVIEWS.md — evitar doble
 * implementación). El guardián es cosmético: la frontera real es la
 * dependencia require_rol del backend.
 */
import { ReactNode } from "react";
import { Col, Container, Row, Spinner } from "react-bootstrap";
import { Navigate, useLocation } from "react-router-dom";
import { useSesion } from "../contexto/SesionContexto";

interface RutaProtegidaProps {
  children: ReactNode;
}

export default function RutaProtegida({ children }: RutaProtegidaProps) {
  const { sesion, cargando } = useSesion();
  const location = useLocation();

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

  return <>{children}</>;
}
