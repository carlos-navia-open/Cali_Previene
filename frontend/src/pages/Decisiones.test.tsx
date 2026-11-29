/**
 * Pruebas de la memoria de decisión /decisiones (03-05 Task 1, D-15, C-2).
 * Patrón de Tablero.test.tsx: fetch global simulado + MemoryRouter.
 */
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import type { DecisionLista } from "../api/cliente";
import App from "../App";

function decisionFila(sobre: Partial<DecisionLista["decisiones"][number]>) {
  return {
    id: 50,
    evento_id: 45,
    version: 1,
    estado: "decidida" as const,
    estado_etiqueta: "Decidida",
    interseccion_id: 1,
    interseccion_nombre: "Carrera 56 - Calle 9",
    evento_fecha_hora: "2026-10-12T17:42:00",
    recomendacion_id: 11,
    recomendacion_titulo: "Ajustar el temporizador del semáforo",
    texto_final: null,
    apoyo_externo: null,
    fecha_objetivo: "2026-11-30",
    fecha_registro: "2026-11-20T10:00:00",
    responsable_id: 1,
    responsable_nombre: "Agente de tránsito (demo)",
    registrado_por_id: 2,
    registrado_por_nombre: "Funcionaria de decisión (demo)",
    ...sobre,
  };
}

const paginaDecisiones: DecisionLista = {
  total: 2,
  offset: 0,
  limit: 25,
  decisiones: [
    decisionFila({}),
    decisionFila({
      id: 51,
      evento_id: 46,
      version: 2,
      estado: "anulada" as const,
      estado_etiqueta: "Anulada",
      interseccion_id: 2,
      interseccion_nombre: "Calle 9 - Carrera 50",
      evento_fecha_hora: "2026-10-13T08:15:00",
      recomendacion_titulo: null,
      texto_final: "Operativo de control con agentes en hora pico",
      fecha_registro: "2026-11-21T09:30:00",
    }),
  ],
};

const paginaVacia: DecisionLista = { total: 0, offset: 0, limit: 25, decisiones: [] };

const personas = [
  { id: 1, nombre: "Agente de tránsito (demo)", rol: "ejecucion" },
  { id: 2, nombre: "Funcionaria de decisión (demo)", rol: "decision" },
];

const intersecciones = [
  { id: 1, nombre: "Carrera 56 - Calle 9" },
  { id: 2, nombre: "Calle 9 - Carrera 50" },
];

function simularApi(opciones?: { pagina?: DecisionLista }) {
  const urls: string[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => {
      urls.push(url);
      // Fase 5 (ROLE-01): identidad del SesionProveedor — sesión activa
      // mantiene las rutas protegidas renderizando.
      if (url.startsWith("/api/auth/me")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({ nombre: "Funcionaria de decisión (demo)", usuario: "funcionaria.d", rol: "decision" }),
          url,
        };
      }
      if (url.startsWith("/api/decisiones")) {
        // Stub consciente del filtro: estado=anulada → página vacía (así los
        // tests de vacío-con-filtros ejercitan el camino real).
        const cuerpo =
          opciones?.pagina ?? (url.includes("estado=anulada") ? paginaVacia : paginaDecisiones);
        return { ok: true, status: 200, json: async () => cuerpo, url };
      }
      if (url.startsWith("/api/personas")) {
        return { ok: true, status: 200, json: async () => personas, url };
      }
      if (url.startsWith("/api/intersecciones")) {
        return { ok: true, status: 200, json: async () => intersecciones, url };
      }
      return { ok: true, status: 200, json: async () => [], url };
    }),
  );
  return { urls };
}

function montar(ruta = "/decisiones") {
  return render(
    <MemoryRouter initialEntries={[ruta]}>
      <App />
    </MemoryRouter>,
  );
}

describe("Memoria de decisiones (D-15, contrato C-2)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
  });
  afterEach(() => cleanup());

  test("Test 1: filas con datos RESUELTOS del DTO — sin resolver nada en el cliente (C-2)", async () => {
    simularApi();
    montar();

    // La fila consume interseccion_nombre/evento_fecha_hora/responsable_nombre/
    // registrado_por_nombre DIRECTO del DTO (jamás joins de catálogos aquí).
    // El nombre también aparece en el <option> del filtro de intersección.
    expect((await screen.findAllByText("Carrera 56 - Calle 9")).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/12 de oct de 2026 · 17:42/).length).toBeGreaterThan(0);
    expect(screen.getByText(/Ajustar el temporizador del semáforo · v1/)).toBeInTheDocument();
    expect(screen.getAllByText("Agente de tránsito (demo)").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Funcionaria de decisión (demo)").length).toBeGreaterThan(0);
    // Texto libre en la segunda fila, con su versión.
    expect(screen.getByText(/Operativo de control con agentes en hora pico · v2/)).toBeInTheDocument();
    // Estado como pill con icono (estado_etiqueta servida por el backend).
    expect(screen.getAllByText(/✓ Decidida/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/✕ Anulada/).length).toBeGreaterThan(0);
  });

  test("Test 2: cambiar filtro consulta con query params y resetea el offset", async () => {
    const usuario = userEvent.setup();
    const { urls } = simularApi();
    montar();
    await screen.findByText(/Ajustar el temporizador del semáforo · v1/);

    urls.length = 0;
    await usuario.selectOptions(screen.getByLabelText("Estado"), "anulada");
    await waitFor(() => {
      const consulta = urls.find((u) => u.startsWith("/api/decisiones?"));
      expect(consulta).toBeDefined();
      expect(consulta!).toContain("estado=anulada");
      expect(consulta!).toContain("offset=0");
    });
  });

  test("Test 3: 'Limpiar filtros' restaura y re-consulta sin filtros", async () => {
    const usuario = userEvent.setup();
    const { urls } = simularApi();
    montar();
    await screen.findByText(/Ajustar el temporizador del semáforo · v1/);

    await usuario.selectOptions(screen.getByLabelText("Estado"), "anulada");
    await screen.findByText(/Ninguna decisión coincide con los filtros/);

    urls.length = 0;
    await usuario.click(screen.getByRole("button", { name: "Limpiar filtros" }));
    await waitFor(() => {
      const consulta = urls.find((u) => u.startsWith("/api/decisiones"));
      expect(consulta).toBeDefined();
      expect(consulta!).not.toContain("estado=");
    });
    expect((screen.getByLabelText("Estado") as HTMLSelectElement).value).toBe("");
  });

  test("Test 4: vacío sin registros y vacío con filtros — copies bloqueados", async () => {
    simularApi({ pagina: paginaVacia });
    montar();
    expect(
      await screen.findByText(/Todavía no hay decisiones registradas/),
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        /Las decisiones que registre desde el detalle de cada evento aparecerán aquí con su responsable, fecha y estado\./,
      ),
    ).toBeInTheDocument();

    // Con filtros sin resultados → mensaje distinto + Limpiar filtros.
    const usuario = userEvent.setup();
    await usuario.selectOptions(screen.getByLabelText("Estado"), "anulada");
    expect(
      await screen.findByText("Ninguna decisión coincide con los filtros"),
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Limpiar filtros" })).toBeInTheDocument();
  });

  test("Test 5: la acción 'Ver' navega a /evento/{evento_id}", async () => {
    const usuario = userEvent.setup();
    const { urls } = simularApi();
    montar();
    await screen.findByText(/Ajustar el temporizador del semáforo · v1/);

    await usuario.click(screen.getAllByRole("button", { name: /^Ver el detalle/ })[0]);
    // La pantalla del evento (03-04) carga el detalle del evento_id de la fila.
    // El stub de Decisiones no conoce /api/eventos → se afirma el intento de
    // navegación por la ruta: el crumb de la pantalla del evento pide el
    // detalle (URL registrada) aunque el stub responda vacío.
    await waitFor(() =>
      expect(urls.some((u) => /^\/api\/eventos\/45/.test(u))).toBe(true),
    );
  });

  test("Test 6: el enlace 'Decisiones' queda entre Tablero y Comparativos (D-15)", async () => {
    simularApi();
    montar();
    // La identidad resuelve async (ROLE-01): el menú aparece con la sesión.
    // UAT 26-nov: el chip fue sustituido por el menú de usuario (icono).
    // Fase 5 (sketch 011): el menú es POR ROL — con sesión de decisión el
    // orden del contrato es Tablero · Decisiones · Seguimiento · Comparativos
    // · Exportar (sin Administración, que no corresponde a este rol).
    await screen.findByTestId("boton-menu-usuario");
    const enlaces = screen.getAllByRole("link");
    const nombres = enlaces.map((e) => e.textContent?.trim());
    const tablero = nombres.indexOf("Tablero");
    const decisiones = nombres.indexOf("Decisiones");
    const seguimiento = nombres.indexOf("Seguimiento");
    expect(decisiones).toBeGreaterThan(-1);
    expect(tablero).toBeGreaterThan(-1);
    expect(seguimiento).toBeGreaterThan(-1);
    expect(decisiones).toBeGreaterThan(tablero);
    expect(seguimiento).toBeGreaterThan(decisiones);
    // Lo prohibido ni aparece: el rol decisión no ve Administración.
    expect(nombres).not.toContain("Administración");
  });

  test("Test 7: carga y error con copies bloqueados", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: string) => {
        // La sesión sigue válida (ROLE-01): solo falla la carga de datos.
        if (url.startsWith("/api/auth/me")) {
          return {
            ok: true,
            status: 200,
            json: async () => ({ nombre: "Funcionaria de decisión (demo)", usuario: "funcionaria.d", rol: "decision" }),
            url,
          };
        }
        return { ok: false, status: 500, json: async () => ({ detail: "Error 500" }), url };
      }),
    );
    montar();
    expect(
      await screen.findByText(
        "No se pudo cargar las decisiones. Compruebe su conexión e inténtelo de nuevo.",
      ),
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Reintentar" })).toBeInTheDocument();
  });
});
