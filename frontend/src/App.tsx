import { Alert, Col, Container, Row } from "react-bootstrap";
import { Link, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import Admin from "./pages/Admin";
import Comparativos from "./pages/Comparativos";
import Decisiones from "./pages/Decisiones";
import Evento from "./pages/Evento";
import RegistroEjecucion from "./pages/RegistroEjecucion";
import Seguimiento from "./pages/Seguimiento";
import Tablero from "./pages/Tablero";

/** IN-06: ruta desconocida — aviso claro en español en vez del layout vacío. */
function NoEncontrado() {
  return (
    <Container>
      <Row className="justify-content-center">
        <Col lg={8}>
          <Alert variant="warning">
            <strong>Página no encontrada.</strong> La dirección que buscó no
            existe en Cali Previene. Vuelva al{" "}
            <Link to="/">inicio</Link>.
          </Alert>
        </Col>
      </Row>
    </Container>
  );
}

// Rutas del cascarón: / (Tablero de prioridades, D-03) y /admin (ingesta).
// Las pantallas de las fases 3–4 (decisión, comparativo) se agregan aquí (D-19).
export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Tablero />} />
        <Route path="/evento/:id" element={<Evento />} />
        <Route path="/decisiones" element={<Decisiones />} />
        <Route path="/seguimiento" element={<Seguimiento />} />
        <Route path="/comparativos" element={<Comparativos />} />
        <Route path="/ejecucion/:decisionId" element={<RegistroEjecucion />} />
        <Route path="/admin" element={<Admin />} />
        <Route path="*" element={<NoEncontrado />} />
      </Routes>
    </Layout>
  );
}
