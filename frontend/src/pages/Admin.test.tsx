import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, test, vi } from "vitest";
import type { EstadoIngesta } from "../api/cliente";
import Admin from "./Admin";

const estadoCargado: EstadoIngesta = {
  total_eventos: 23971,
  periodo_inicio: "2026-02-01",
  periodo_fin: "2026-10-31",
  fuente: "simulado",
  es_simulado: true,
  ultima_ingesta: {
    fecha_ingesta: "2026-11-17T20:00:00",
    fuente: "simulado",
    total_eventos: 23971,
    exito: true,
  },
};

const estadoVacio: EstadoIngesta = {
  ...estadoCargado,
  total_eventos: 0,
  ultima_ingesta: null,
};

type RespuestaFalsa = { ok: boolean; status: number; json: () => Promise<unknown> };

function respuestaJson(datos: unknown, estado = 200): RespuestaFalsa {
  return { ok: estado < 400, status: estado, json: async () => datos };
}

/**
 * Simula la API: GET estado y las tres operaciones del ciclo de ingesta.
 * `estadoActual` cambia con las llamadas, como el backend real.
 */
function simularApi(opciones?: { errorEn?: string; estado?: number; iniciaCon?: typeof estadoVacio }) {
  let estado = { ...(opciones?.iniciaCon ?? estadoVacio) };
  const llamadas: string[] = [];

  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string, init?: { method?: string }) => {
      const metodo = init?.method ?? "GET";
      llamadas.push(`${metodo} ${url}`);
      const destinoError = opciones?.errorEn;
      if (destinoError && url.includes(destinoError)) {
        return respuestaJson(
          { detail: "No se pudo completar la operación" },
          opciones?.estado ?? 500,
        );
      }
      if (url === "/api/admin/ingesta/estado") return respuestaJson(estado);
      if (url === "/api/admin/ingesta" && metodo === "POST") {
        // Cargar dos veces → 409 con sugerencia de recargar (comportamiento del backend).
        if (estado.total_eventos > 0) {
          return respuestaJson(
            { detail: "Ya hay eventos de la fuente 'simulado'. Use la acción Recargar." },
            409,
          );
        }
        estado = { ...estadoCargado };
        return respuestaJson(estado, 201);
      }
      if (url === "/api/admin/ingesta" && metodo === "DELETE") {
        estado = { ...estadoVacio };
        return respuestaJson(estado);
      }
      if (url === "/api/admin/ingesta/recargar") {
        estado = { ...estadoCargado };
        return respuestaJson(estado);
      }
      return respuestaJson({ detail: "Ruta no encontrada" }, 404);
    }),
  );
  return { llamadas, leerEstado: () => estado };
}

function montar() {
  return render(
    <MemoryRouter initialEntries={["/admin"]}>
      <Admin />
    </MemoryRouter>,
  );
}

describe("Página /admin (D-13/D-14/D-20)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
  });

  test("Test 1: renderiza el resumen de estado con datos del cliente simulado", async () => {
    // El backend ya tiene datos cargados: el resumen los muestra al montar.
    simularApi({ iniciaCon: estadoCargado });
    montar();
    await waitFor(() => {
      expect(screen.getByTestId("total-eventos")).toHaveTextContent("23971");
    });
    expect(screen.getByText(/2026-02-01/)).toBeInTheDocument();
    expect(screen.getByText("simulado")).toBeInTheDocument();
  });

  test("Test 2: 'Cargar datos de demostración' llama POST /api/admin/ingesta y actualiza el resumen", async () => {
    const api = simularApi();
    montar();
    await screen.findByText("Consultando estado…");
    await userEvent.click(
      screen.getByRole("button", { name: /cargar datos de demostración/i }),
    );
    await waitFor(() => {
      expect(screen.getByTestId("total-eventos")).toHaveTextContent("23971");
    });
    expect(api.llamadas).toContain("POST /api/admin/ingesta");
    expect(screen.getByTestId("mensaje-exito")).toHaveTextContent(/cargados/i);
  });

  test("Test 3: 'Purgar datos simulados' pide confirmación antes de llamar DELETE", async () => {
    const api = simularApi({ iniciaCon: estadoCargado });
    montar();
    const botonPurgar = await screen.findByRole("button", {
      name: /purgar datos simulados/i,
    });
    await userEvent.click(botonPurgar);
    // Aparece la confirmación y aún NO se llamó DELETE.
    const dialogo = await screen.findByRole("dialog");
    expect(dialogo).toBeInTheDocument();
    expect(api.llamadas.filter((l) => l.startsWith("DELETE"))).toHaveLength(0);
    await userEvent.click(screen.getByRole("button", { name: /sí, purgar/i }));
    await waitFor(() => {
      expect(api.llamadas.some((l) => l.startsWith("DELETE"))).toBe(true);
    });
  });

  test("Test 4: 'Recargar' llama POST /api/admin/ingesta/recargar sin exigir los dos pasos", async () => {
    const api = simularApi({ iniciaCon: estadoCargado });
    montar();
    const botonRecargar = await screen.findByRole("button", { name: /^recargar$/i });
    await userEvent.click(botonRecargar);
    await waitFor(() => {
      expect(api.llamadas.some((l) => l.includes("/recargar"))).toBe(true);
    });
    expect(screen.getByTestId("mensaje-exito")).toHaveTextContent(/recargados/i);
  });

  test("Test 5: un error de la API muestra un mensaje claro en español y conserva el último estado válido", async () => {
    simularApi({ errorEn: "/recargar", iniciaCon: estadoCargado });
    montar();
    const botonRecargar = await screen.findByRole("button", { name: /^recargar$/i });
    await userEvent.click(botonRecargar);
    const error = await screen.findByTestId("mensaje-error");
    expect(error).toHaveTextContent(/no se pudo completar la operación/i);
    // El resumen conserva el último estado válido.
    expect(screen.getByTestId("total-eventos")).toHaveTextContent("23971");
  });

  test("Test 6: cuando la fuente ya está cargada (409), el mensaje sugiere usar recargar", async () => {
    simularApi({ iniciaCon: estadoCargado });
    montar();
    await userEvent.click(
      await screen.findByRole("button", { name: /cargar datos de demostración/i }),
    );
    const error = await screen.findByTestId("mensaje-error");
    expect(error).toHaveTextContent(/recargar/i);
  });
});
