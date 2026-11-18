import { Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import Admin from "./pages/Admin";
import Inicio from "./pages/Inicio";

// Rutas del cascarón: / (Inicio) y /admin (ingesta). Las pantallas de las
// fases 2–4 (tablero, decisión, comparativo) se agregan aquí (D-19).
export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Inicio />} />
        <Route path="/admin" element={<Admin />} />
      </Routes>
    </Layout>
  );
}
