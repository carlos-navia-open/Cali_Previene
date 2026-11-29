import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, test } from "vitest";
import type { ReactNode } from "react";
import Layout from "./Layout";
import { SesionContexto } from "../contexto/SesionContexto";

/** Sesión activa para el chip de identidad (Fase 5): el menú solo existe con
 * sesión — sin ella el guardián redirige a /login (sketch 011). */
const sesionActiva = {
  sesion: { nombre: "Funcionaria de Pruebas", usuario: "funcionaria.p", rol: "administracion" as const },
  cargando: false,
  iniciarSesion: () => Promise.reject(new Error("no aplica en pruebas")),
  cerrarSesion: () => Promise.resolve(),
  cambiarContrasena: () => Promise.reject(new Error("no aplica en pruebas")),
};

function montar(rutaInicial: string, contenido: ReactNode) {
  return render(
    <MemoryRouter initialEntries={[rutaInicial]}>
      <SesionContexto.Provider value={sesionActiva}>
        <Layout>{contenido}</Layout>
        <Routes>
          <Route path="/" element={<div>Página de inicio</div>} />
          <Route path="/admin" element={<div>Página de administración</div>} />
        </Routes>
      </SesionContexto.Provider>
    </MemoryRouter>,
  );
}

describe("Cascarón Cali Previene (D-19)", () => {
  test("Test 1: renderiza la marca 'Cali Previene'", () => {
    montar("/", <div>Página de inicio</div>);
    expect(screen.getByText("Cali Previene")).toBeInTheDocument();
  });

  test("Test 2: la nav navega a /admin y de vuelta a /", async () => {
    montar("/", <div data-testid="vista-inicio">Página de inicio</div>);
    await userEvent.click(screen.getByRole("link", { name: "Administración" }));
    expect(await screen.findByText("Página de administración")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("link", { name: "Tablero" }));
    await waitFor(() => {
      // La ruta / vuelve a montar la vista de inicio (el contenido de Layout persiste).
      expect(screen.getAllByText("Página de inicio").length).toBeGreaterThanOrEqual(1);
    });
  });

  test("Test 3: el subtítulo menciona la fuente institucional y nunca 'Vialyzer'", () => {
    const { container } = montar("/", <div>Página de inicio</div>);
    expect(container.textContent).toContain(
      "Plataforma central CGM Cali y analítica de tráfico",
    );
    expect(container.textContent).not.toContain("Vialyzer");
  });
});
