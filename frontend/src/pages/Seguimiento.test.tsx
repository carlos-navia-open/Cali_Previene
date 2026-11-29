/**
 * Pruebas de la pantalla de seguimiento /seguimiento (Fase 4, sketch 007;
 * D-09/D-10, EXEC-03). Patrón de Decisiones.test.tsx: fetch global simulado
 * por URL + MemoryRouter con la App completa. Los valores (etiquetas,
 * vencidos, conteos) llegan SERVIDOS por el backend — las pruebas los
 * afirman tal cual llegan, sin derivar nada en el cliente.
 */
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import type { SeguimientoFila, SeguimientoLista } from "../api/cliente";
import App from "../App";

function fila(sobre: Partial<SeguimientoFila>): SeguimientoFila {
  return {
    decision_id: 50,
    evento_id: 45,
    version: 1,
    estado: "en_curso",
    estado_etiqueta: "En curso",
    interseccion_id: 1,
    interseccion_nombre: "Carrera 56 - Calle 9",
    recomendacion_titulo: "Ajustar el temporizador del semáforo",
    pet_segundos: 0.74,
    responsable_id: 1,
    responsable_nombre: "Agente de tránsito (demo)",
    fecha_objetivo: "2026-12-15",
    proxima_revision: null,
    fecha_real_ejecucion: null,
    es_vencida: false,
    dias_vencido: null,
    ...sobre,
  };
}

const pagina: SeguimientoLista = {
  total: 3,
  offset: 0,
  limit: 25,
  conteos: { en_curso: 1, seguimiento: 1, vencidos: 1, cerrados: 1 },
  filas: [
    fila({
      decision_id: 51,
      evento_id: 46,
      estado: "en_curso",
      estado_etiqueta: "En curso",
      interseccion_nombre: "Calle 9 - Carrera 50",
      pet_segundos: 1.2,
      fecha_objetivo: "2026-11-01",
      es_vencida: true,
      dias_vencido: 22,
    }),
    fila({
      decision_id: 52,
      evento_id: 47,
      estado: "seguimiento",
      estado_etiqueta: "Seguimiento",
      interseccion_id: 2,
      interseccion_nombre: "Carrera 100 - Calle 15",
      pet_segundos: 2.5,
      fecha_objetivo: "2026-12-01",
      proxima_revision: "2026-12-18",
      fecha_real_ejecucion: "2026-11-20",
    }),
    fila({
      decision_id: 53,
      evento_id: 48,
      estado: "cerrada",
      estado_etiqueta: "Cerrada",
      interseccion_id: 3,
      interseccion_nombre: "Calle 5 - Carrera 80",
      pet_segundos: 3.2,
      fecha_objetivo: "2026-11-30",
    }),
  ],
};

function simularApi(opciones?: { pagina?: SeguimientoLista; rol?: "decision" | "operacion" | "administracion" | "consulta" }) {
  const urls: string[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => {
      urls.push(url);
      // Fase 5 (ROLE-01): identidad del SesionProveedor — sesión activa
      // mantiene las rutas protegidas renderizando. Rol parametrizable:
      // Test 5 usa operación (ve «Registrar ejecución»).
      if (url.startsWith("/api/auth/me")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            nombre: "Funcionaria de decisión (demo)",
            usuario: "funcionaria.d",
            rol: opciones?.rol ?? "decision",
          }),
          url,
        };
      }
      if (url.startsWith("/api/seguimiento")) {
        const cuerpo = opciones?.pagina ?? pagina;
        return { ok: true, status: 200, json: async () => cuerpo, url };
      }
      return { ok: true, status: 200, json: async () => ({}), url };
    }),
  );
  return { urls };
}

function montar(ruta = "/seguimiento") {
  return render(
    <MemoryRouter initialEntries={[ruta]}>
      <App />
    </MemoryRouter>,
  );
}

describe("Seguimiento (sketch 007, D-09/D-10 — EXEC-03)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
    localStorage.clear();
  });
  afterEach(() => cleanup());

  test("Test 1: KPIs y filas con los valores SERVIDOS — el cliente nunca deriva (C-2)", async () => {
    simularApi();
    montar();

    // KPIs servidos por el backend (conteos del DTO). El marcador de datos
    // cargados va primero. "En curso" aparece 2 veces (KPI + pestaña) — se
    // afirma por presencia múltiple, sin derivar nada en el cliente.
    await screen.findByTestId("seguimiento-kpis");
    expect(screen.getAllByText("En curso").length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText("En seguimiento")).toBeInTheDocument();
    expect(screen.getByText("Vencidos")).toBeInTheDocument();
    expect(screen.getByText("Cerrados")).toBeInTheDocument();

    // Filas: intersección + sub-línea de recomendación · versión + PET coma
    // (formatoPet es-CO: 1.2 → "1,20 s", 2.5 → "2,50 s", 3.2 → "3,20 s").
    expect(screen.getAllByText("Calle 9 - Carrera 50").length).toBeGreaterThan(0);
    expect(screen.getAllByText(/Ajustar el temporizador del semáforo · v1/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/1,20 s/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/2,50 s/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/3,20 s/).length).toBeGreaterThan(0);

    // Etiquetas de estado tal como las sirve el backend (el punto ● es el
    // ::before del CSS — el texto servido no lo incluye).
    expect(screen.getAllByText("En curso").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Seguimiento").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Cerrada").length).toBeGreaterThan(0);

    // Leyenda del D-09 y pill de datos simulados (copies bloqueados).
    expect(screen.getByText(/Vencida = fecha objetivo pasada sin registrar ejecución/)).toBeInTheDocument();
    expect(screen.getByText("DATOS SIMULADOS")).toBeInTheDocument();
  });

  test("Test 2: fila vencida con banda naranja, tag de días y fecha objetivo naranja (D-09/D-10)", async () => {
    simularApi();
    montar();

    const filaVencida = await screen.findByTestId("seguimiento-fila-51");
    expect(filaVencida.className).toContain("fila-venc");
    // Tag computado por el backend — mostrado tal cual (sin cálculo local).
    expect(filaVencida.textContent).toContain("▲ 22 días vencido");
  });

  test("Test 3: pestañas con contador y '● Vencida' SEGUNDA con contador naranja (sketch 007)", async () => {
    simularApi();
    montar();

    // Las pestañas existen desde el montaje; esperar a que la carga termine.
    await screen.findByTestId("seguimiento-kpis");
    const tabs = screen.getAllByRole("tab");
    const nombres = tabs.map((t) => t.textContent ?? "");
    // Orden bloqueado: Todas · ● Vencida · Decidida · En curso · ...
    const todas = nombres.findIndex((n) => n.startsWith("Todas"));
    const vencida = nombres.findIndex((n) => n.includes("Vencida"));
    expect(vencida).toBe(todas + 1);
    // Contadores servidos (el filtro vencida muestra 1).
    expect(nombres[vencida]).toContain("1");
  });

  test("Test 4: filtro 'Solo vencidos' persiste en localStorage y viaja al backend (D-10)", async () => {
    const usuario = userEvent.setup();
    const { urls } = simularApi();
    montar();

    const filtro = await screen.findByRole("button", { name: /Solo vencidos/i });
    await usuario.click(filtro);

    await waitFor(() =>
      expect(urls.some((u) => u.startsWith("/api/seguimiento") && u.includes("solo_vencidos=true"))).toBe(true),
    );
    expect(localStorage.getItem("cp:solo-vencidos")).toBe("true");
  });

  test("Test 5: acciones por fila — 'Registrar ejecución' en En curso, 'Ver' en las demás", async () => {
    // Rol operación: ve «Registrar ejecución» en casos ejecutables (D-01);
    // el guard de propiedad del backend filtra los casos propios.
    simularApi({ rol: "operacion" });
    montar();

    // Botón por TIPO de caso sin navegar (la navegación a /ejecucion/:id y
    // /evento/:id está cubierta por las suites de esas páginas): fila En
    // curso → "Registrar ejecución"; fila Seguimiento/Cerrada → "Ver".
    const registrar = await screen.findByTestId("seguimiento-accion-51");
    expect(registrar.textContent).toContain("Registrar ejecución");
    expect((await screen.findByTestId("seguimiento-accion-52")).textContent).toContain("Ver");
    expect((await screen.findByTestId("seguimiento-accion-53")).textContent).toContain("Ver");
  });

  test("Test 6: empty states con los copies bloqueados (sin casos y con filtro)", async () => {
    const usuario = userEvent.setup();
    simularApi({
      pagina: {
        total: 0,
        offset: 0,
        limit: 25,
        conteos: { en_curso: 0, seguimiento: 0, vencidos: 0, cerrados: 0 },
        filas: [],
      },
    });
    montar();

    // El copy bloqueado se divide entre el <strong> y el texto — matcher de
    // función para la frase completa.
    await screen.findByText((_, nodo) =>
      nodo?.textContent === "Todavía no hay casos en seguimiento. Cuando registre una decisión y su ejecución, los casos aparecerán aquí.",
    );
    expect(screen.getByText("Todavía no hay casos en seguimiento.")).toBeInTheDocument();

    // Con la pestaña Vencida activa (vacía), el empty de filtro ofrece volver.
    const tabVencida = screen.getByRole("tab", { name: /Vencida/ });
    await usuario.click(tabVencida);
    expect(await screen.findByText("Ningún caso coincide con este filtro")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Ver todos los casos" })).toBeInTheDocument();
  });

  test("Test 7: estado de error con Reintentar y Volver al tablero", async () => {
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
        throw new TypeError("Failed to fetch");
      }),
    );
    montar();

    expect(await screen.findByText(/No se pudo cargar el seguimiento/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Reintentar" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Volver al tablero" })).toBeInTheDocument();
  });
});
