import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, test, vi } from "vitest";
import App from "./App";

const estadoVacio = {
  total_eventos: 0,
  periodo_inicio: null,
  periodo_fin: null,
  fuente: null,
  es_simulado: false,
  ultima_ingesta: null,
};

function simularFetch(estado = estadoVacio) {
  return vi.fn(async (url: string) => ({
    ok: true,
    status: 200,
    json: async () => estado,
    url,
  }));
}

describe("Cascarón Cali Previene (smoke)", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", simularFetch());
  });

  test("la ruta / muestra la marca y la página de inicio", async () => {
    render(
      <MemoryRouter initialEntries={["/"]}>
        <App />
      </MemoryRouter>,
    );
    expect(screen.getByText("Cali Previene")).toBeInTheDocument();
    expect(
      screen.getByText(/Bienvenido a Cali Previene/i),
    ).toBeInTheDocument();
  });

  test("la ruta /admin muestra la carga de datos de demostración", async () => {
    render(
      <MemoryRouter initialEntries={["/admin"]}>
        <App />
      </MemoryRouter>,
    );
    expect(
      screen.getByRole("button", { name: /cargar datos de demostración/i }),
    ).toBeInTheDocument();
  });
});
