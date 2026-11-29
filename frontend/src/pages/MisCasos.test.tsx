/**
 * Pruebas de la vista "Mis casos" (Fase 5, D-01, ROLE-02; sketch 011).
 *
 * Patrón de Seguimiento.test.tsx: fetch global simulado por URL + App
 * completa (SesionProveedor + RutaProtegida activos). Los valores llegan
 * SERVIDOS por el backend (C-2) — el cliente nunca deriva nada. El filtro de
 * casos lo impone el backend: el test solo verifica que la vista consume
 * GET /api/ejecucion/mis-casos y pinta lo que llega.
 */
import { cleanup, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import App from "../App";

function fila(sobre: Partial<Record<string, unknown>>) {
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
    responsable_nombre: "Operador Cuatro",
    fecha_objetivo: "2026-12-15",
    proxima_revision: null,
    fecha_real_ejecucion: null,
    es_vencida: false,
    dias_vencido: null,
    ...sobre,
  };
}

const casos = {
  total: 2,
  offset: 0,
  limit: 25,
  conteos: { en_curso: 1, seguimiento: 1, vencidos: 0, cerrados: 0 },
  filas: [
    fila({}),
    fila({
      decision_id: 52,
      evento_id: 47,
      estado: "seguimiento",
      estado_etiqueta: "Seguimiento",
      interseccion_nombre: "Calle 9 - Carrera 50",
      pet_segundos: 2.5,
      fecha_objetivo: "2026-12-01",
      proxima_revision: "2026-12-18",
      fecha_real_ejecucion: "2026-11-20",
    }),
  ],
};

function simularApi(opciones?: { pagina?: typeof casos; sinCasos?: boolean }) {
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => {
      if (url.startsWith("/api/auth/me")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            nombre: "Operador Cuatro",
            usuario: "operador.c",
            rol: "operacion",
          }),
          url,
        };
      }
      if (url.startsWith("/api/ejecucion/mis-casos")) {
        const cuerpo = opciones?.sinCasos
          ? { total: 0, offset: 0, limit: 25, conteos: { en_curso: 0, seguimiento: 0, vencidos: 0, cerrados: 0 }, filas: [] }
          : (opciones?.pagina ?? casos);
        return { ok: true, status: 200, json: async () => cuerpo, url };
      }
      return { ok: true, status: 200, json: async () => ({}), url };
    }),
  );
}

function montar(ruta = "/mis-casos") {
  return render(
    <MemoryRouter initialEntries={[ruta]}>
      <App />
    </MemoryRouter>,
  );
}

describe("Mis casos (Fase 5, D-01, ROLE-02 — sketch 011)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
    localStorage.clear();
  });
  afterEach(() => cleanup());

  test("Test 1: lista los casos del backend con columnas y formato es-CO", async () => {
    simularApi();
    montar();

    // Nota explicativa con el copy bloqueado.
    expect(
      await screen.findByText(/Ves solo los casos de ejecución asignados a tu usuario/),
    ).toBeInTheDocument();
    // Filas: esperar la tabla cargada (el fetch resuelve async).
    await screen.findByTestId("mis-casos-fila-50");
    // Filas: intersección + sub-línea de recomendación · versión + PET coma.
    expect(screen.getByTestId("mis-casos-fila-50").textContent).toContain("Carrera 56 - Calle 9");
    expect(screen.getByTestId("mis-casos-fila-50").textContent).toContain(
      "Ajustar el temporizador del semáforo · v1",
    );
    expect(screen.getByTestId("mis-casos-fila-50").textContent).toContain("0,74 s");
    expect(screen.getByTestId("mis-casos-fila-50").textContent).toContain("En curso");
    // Acción correcta por estado: pendiente → Registrar ejecución.
    expect(screen.getByTestId("mis-casos-accion-50").textContent).toContain("Registrar ejecución");
    // Ejecutado (seguimiento) → Ver evidencia.
    expect(screen.getByTestId("mis-casos-accion-52").textContent).toContain("Ver evidencia");
  });

  test("Test 2: fila vencida marcada con la tag de días (sketch 007)", async () => {
    simularApi({
      pagina: {
        ...casos,
        filas: [
          fila({
            decision_id: 60,
            evento_id: 55,
            fecha_objetivo: "2026-11-01",
            es_vencida: true,
            dias_vencido: 22,
          }),
        ],
      },
    });
    montar();

    const filaVencida = await screen.findByTestId("mis-casos-fila-60");
    expect(filaVencida.className).toContain("fila-venc");
    expect(filaVencida.textContent).toContain("▲ 22 días vencido");
  });

  test("Test 3: estado vacío con los copies bloqueados", async () => {
    simularApi({ sinCasos: true });
    montar();

    expect(await screen.findByTestId("vacio-mis-casos")).toHaveTextContent(
      "No tienes casos asignados.",
    );
    expect(screen.getByTestId("vacio-mis-casos")).toHaveTextContent(
      "Cuando administración te asigne un caso de ejecución, aparecerá aquí.",
    );
  });

  test("Test 4: error de carga con el copy bloqueado", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: string) => {
        if (url.startsWith("/api/auth/me")) {
          return {
            ok: true,
            status: 200,
            json: async () => ({
              nombre: "Operador Cuatro",
              usuario: "operador.c",
              rol: "operacion",
            }),
            url,
          };
        }
        throw new TypeError("Failed to fetch");
      }),
    );
    montar();

    expect(await screen.findByTestId("error-mis-casos")).toHaveTextContent(
      "No se pudo cargar sus casos. Compruebe su conexión e inténtelo de nuevo.",
    );
  });
});
