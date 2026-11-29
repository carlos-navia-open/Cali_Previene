import { Alert, Col, Container, Row } from "react-bootstrap";
import { Link, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import RutaProtegida from "./components/RutaProtegida";
import { SesionProveedor } from "./contexto/SesionContexto";
import Admin from "./pages/Admin";
import Comparativos from "./pages/Comparativos";
import Decisiones from "./pages/Decisiones";
import Evento from "./pages/Evento";
import Exportar from "./pages/Exportar";
import Login from "./pages/Login";
import MisCasos from "./pages/MisCasos";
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
// Fase 5 (ROLE-01): SesionProveedor resuelve la identidad al arrancar;
// /login es la única ruta pública — TODAS las demás quedan bajo
// RutaProtegida (sin sesión → redirección a /login conservando la ruta).
export default function App() {
  return (
    <SesionProveedor>
      <Layout>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route
            path="/"
            element={
              <RutaProtegida>
                <Tablero />
              </RutaProtegida>
            }
          />
          <Route
            path="/evento/:id"
            element={
              <RutaProtegida>
                <Evento />
              </RutaProtegida>
            }
          />
          <Route
            path="/decisiones"
            element={
              <RutaProtegida>
                <Decisiones />
              </RutaProtegida>
            }
          />
          <Route
            path="/seguimiento"
            element={
              <RutaProtegida>
                <Seguimiento />
              </RutaProtegida>
            }
          />
          <Route
            path="/comparativos"
            element={
              <RutaProtegida>
                <Comparativos />
              </RutaProtegida>
            }
          />
          <Route
            path="/ejecucion/:decisionId"
            element={
              <RutaProtegida>
                <RegistroEjecucion />
              </RutaProtegida>
            }
          />
          <Route
            path="/admin"
            element={
              <RutaProtegida roles={["administracion"]}>
                <Admin />
              </RutaProtegida>
            }
          />
          {/* Fase 5 (D-01/ROLE-02): Mis casos — solo rol operación. */}
          <Route
            path="/mis-casos"
            element={
              <RutaProtegida roles={["operacion"]}>
                <MisCasos />
              </RutaProtegida>
            }
          />
          {/* Fase 5 (D-01..D-04): registro de ejecución — operación (caso
              propio, guard server-side) y administración. */}
          <Route
            path="/ejecucion/:decisionId"
            element={
              <RutaProtegida roles={["operacion", "administracion"]}>
                <RegistroEjecucion />
              </RutaProtegida>
            }
          />
          {/* Fase 5 (D-02, sketch 013): exportación de documentos por rol. */}
          <Route
            path="/exportar"
            element={
              <RutaProtegida roles={["consulta", "decision", "administracion"]}>
                <Exportar />
              </RutaProtegida>
            }
          />
          <Route path="*" element={<NoEncontrado />} />
        </Routes>
      </Layout>
    </SesionProveedor>
  );
}
