import { Alert, Card, Col, Container, Row } from "react-bootstrap";

/**
 * Inicio (cascarón). El tablero de priorización llega en la Fase 2 — por
 * ahora un espacio reservado con el propósito del producto.
 */
export default function Inicio() {
  return (
    <Container>
      <Row className="justify-content-center">
        <Col lg={8}>
          <h1 className="h3 mb-3">Bienvenido a Cali Previene</h1>
          <p className="lead">
            Prioridades explicadas para prevenir accidentes antes de que
            ocurran, a partir de los casi-accidentes que detecta la Plataforma
            central CGM Cali y analítica de tráfico en las intersecciones SAST
            monitoreadas.
          </p>
          <Alert variant="light" className="border">
            <strong>Próximamente — Fase 2:</strong> el tablero de priorización
            mostrará qué casi-accidente atender primero, con la regla
            transparente de priorización y el video como evidencia.
          </Alert>
          <Card className="shadow-sm">
            <Card.Body>
              <Card.Title>¿Cómo empiezo?</Card.Title>
              <Card.Text>
                Si la base de datos está vacía, cargue los datos de
                demostración desde la página de{" "}
                <a href="/admin">Administración</a>.
              </Card.Text>
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </Container>
  );
}
