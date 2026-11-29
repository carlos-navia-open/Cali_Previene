/**
 * Pruebas del aviso de inactividad (Fase 5, D-07).
 *
 * La mecánica 28/30 vive en SesionContexto con temporizadores REALES de
 * 15 s de tick — el test de integración usa vi.useFakeTimers con
 * advanceTimersByTimeAsync para recorrer los 28/30 minutos sin esperar.
 * El componente AvisoInactividad puro se prueba por separado (copies
 * bloqueados, botones y callbacks).
 */
import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import AvisoInactividad from "./AvisoInactividad";
import App from "../App";

afterEach(() => cleanup());

describe("AvisoInactividad (componente puro, D-07)", () => {
  test("Test 1: los copies bloqueados y los dos botones", () => {
    render(
      <AvisoInactividad
        abierto
        ocupado={false}
        enSeguirConectado={vi.fn()}
        enCerrarSesion={vi.fn()}
      />,
    );
    expect(screen.getByText("¿Sigues ahí?")).toBeInTheDocument();
    expect(screen.getByText(/Tu sesión se cerrará por inactividad en 2 minutos\./)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Seguir conectado" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Cerrar sesión ahora" })).toBeInTheDocument();
  });

  test("Test 2: «Seguir conectado» llama a la renovación", async () => {
    const usuario = userEvent.setup();
    const enSeguir = vi.fn();
    render(
      <AvisoInactividad
        abierto
        ocupado={false}
        enSeguirConectado={enSeguir}
        enCerrarSesion={vi.fn()}
      />,
    );
    await usuario.click(screen.getByRole("button", { name: "Seguir conectado" }));
    expect(enSeguir).toHaveBeenCalledTimes(1);
  });

  test("Test 3: «Cerrar sesión ahora» llama al cierre", async () => {
    const usuario = userEvent.setup();
    const enCerrar = vi.fn();
    render(
      <AvisoInactividad
        abierto
        ocupado={false}
        enSeguirConectado={vi.fn()}
        enCerrarSesion={enCerrar}
      />,
    );
    await usuario.click(screen.getByRole("button", { name: "Cerrar sesión ahora" }));
    expect(enCerrar).toHaveBeenCalledTimes(1);
  });

  test("Test 4: cerrado no renderiza el diálogo", () => {
    render(
      <AvisoInactividad
        abierto={false}
        ocupado={false}
        enSeguirConectado={vi.fn()}
        enCerrarSesion={vi.fn()}
      />,
    );
    expect(screen.queryByText("¿Sigues ahí?")).not.toBeInTheDocument();
  });
});

describe("Integración 28/30 min (SesionContexto, D-07)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
  });

  test("Test 5: a los 28 min aparece el aviso; «Seguir conectado» renueva con /api/auth/me; a los 30 min redirige a /login con la alerta", async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    try {
      const llamadas: string[] = [];
      vi.stubGlobal(
        "fetch",
        vi.fn(async (url: string, init?: { method?: string }) => {
          llamadas.push(`${init?.method ?? "GET"} ${url}`);
          if (url.startsWith("/api/auth/me")) {
            // La sesión sigue vigente server-side (la renovación la hace
            // usuario_actual con ultima_actividad — el front solo pregunta).
            return {
              ok: true,
              status: 200,
              json: async () => ({
                nombre: "Funcionaria de Pruebas",
                usuario: "funcionaria.p",
                rol: "administracion",
              }),
              url,
            };
          }
          // Rutas de LISTA del tablero: el fallback de objeto rompería los .map.
          if (
            url.startsWith("/api/intersecciones") ||
            url.startsWith("/api/actores") ||
            url.startsWith("/api/periodos")
          ) {
            return { ok: true, status: 200, json: async () => [], url };
          }
          if (url.startsWith("/api/indicadores")) {
            return {
              ok: true,
              status: 200,
              json: async () => ({
                eventos_criticos: null,
                pet_minimo: null,
                interseccion_mas_critica: null,
                eventos_con_motociclista: null,
                franja_critica: null,
              }),
              url,
            };
          }
          if (url.startsWith("/api/prioridades")) {
            return {
              ok: true,
              status: 200,
              json: async () => ({ total: 0, offset: 0, limit: 100, prioridades: [] }),
              url,
            };
          }
          return { ok: true, status: 200, json: async () => ({}), url };
        }),
      );

      render(
        <MemoryRouter initialEntries={["/"]}>
          <App />
        </MemoryRouter>,
      );

      // Esperar la identidad inicial (la sesión queda activa) avanzando el
      // reloj simulado — el tick de 15 s del temporizador corre con él.
      await vi.advanceTimersByTimeAsync(100);
      await vi.waitFor(() => {
        expect(screen.getByTestId("boton-menu-usuario")).toBeInTheDocument();
      });

      // 28 minutos de silencio → el aviso aparece (el tick de 15 s corre
      // con el avance del reloj simulado).
      await vi.advanceTimersByTimeAsync(28 * 60 * 1000);
      await vi.waitFor(() => {
        expect(screen.getByTestId("aviso-inactividad")).toBeInTheDocument();
      });
      expect(screen.getByText("¿Sigues ahí?")).toBeInTheDocument();

      // «Seguir conectado» → GET /api/auth/me (renueva el backend) y el
      // aviso desaparece.
      const usuario = userEvent.setup({ advanceTimers: vi.advanceTimersByTimeAsync });
      await usuario.click(screen.getByRole("button", { name: "Seguir conectado" }));
      await vi.waitFor(() => {
        expect(llamadas.some((l) => l === "GET /api/auth/me")).toBe(true);
      });
      await vi.waitFor(() => {
        expect(screen.queryByTestId("aviso-inactividad")).not.toBeInTheDocument();
      });

      // Otra ventana completa de silencio (31 min más SIN renovar) → cierre
      // y alerta informativa en /login (copy bloqueado).
      await vi.advanceTimersByTimeAsync(31 * 60 * 1000);
      await vi.waitFor(() => {
        expect(screen.getByTestId("alerta-sesion-expirada")).toBeInTheDocument();
      });
      expect(
        screen.getByText("Tu sesión se cerró por inactividad. Vuelve a ingresar."),
      ).toBeInTheDocument();
    } finally {
      vi.useRealTimers();
    }
  }, 30000);
});
