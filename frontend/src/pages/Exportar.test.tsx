/**
 * Pruebas de la página "Exportar documentos" (Fase 5, D-02, D-10, D-15;
 * sketch 013).
 *
 * Patrón de MisCasos.test.tsx: fetch global simulado por URL + App completa
 * (SesionProveedor + RutaProtegida activos). La visibilidad de las fichas la
 * impone el rol de la sesión (D-02); la bitácora solo aparece para
 * administración (D-10); el banner de marca de simulados siempre (D-15).
 *
 * Las descargas se ejercitan con respuestas de blob (URL.createObjectURL
 * simulado) para verificar estados "Generando…", toast de éxito y restauración
 * del botón.
 */
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import App from "../App";

type Rol = "consulta" | "decision" | "operacion" | "administracion";

const eventos = {
  total: 2,
  offset: 0,
  limit: 1000,
  eventos: [
    { id: 7, interseccion_id: 3, fecha_hora: "2026-11-20T08:30:00", pet_segundos: 0.9 },
    { id: 12, interseccion_id: 1, fecha_hora: "2026-11-21T09:15:00", pet_segundos: 2.1 },
  ],
};

const intersecciones = [
  { id: 1, nombre: "Carrera 56 - Calle 9" },
  { id: 3, nombre: "Calle 9 - Carrera 50" },
];

const bitacora = {
  total: 1,
  offset: 0,
  limit: 25,
  filas: [
    {
      id: 9,
      fecha_hora: "2026-11-21T10:00:00",
      usuario: "Admin Uno",
      accion: "descarga_ficha",
      detalle: "EV-7",
    },
  ],
};

const respuestasBlob = {
  ok: true,
  status: 200,
  blob: async () => new Blob(["pdf"]),
  headers: new Headers({ "Content-Disposition": 'filename="ficha-EV-7.pdf"' }),
  url: "",
};

function simularApi(opciones?: {
  rol?: Rol;
  bitacoraFalla?: boolean;
  descargaPendiente?: Promise<void>;
  /** Total del catálogo de eventos — > eventos.length activa el aviso de truncamiento (WR-3). */
  eventosTotal?: number;
}) {
  const rol: Rol = opciones?.rol ?? "administracion";
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => {
      if (url.startsWith("/api/auth/me")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({ nombre: "Admin Uno", usuario: "admin.u", rol }),
          url,
        };
      }
      if (url.startsWith("/api/eventos")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({ ...eventos, total: opciones?.eventosTotal ?? eventos.total }),
          url,
        };
      }
      if (url.startsWith("/api/intersecciones")) {
        return { ok: true, status: 200, json: async () => intersecciones, url };
      }
      if (url.startsWith("/api/admin/bitacora")) {
        if (opciones?.bitacoraFalla) {
          return {
            ok: false,
            status: 500,
            json: async () => ({ detail: "fallo" }),
            url,
          };
        }
        return { ok: true, status: 200, json: async () => bitacora, url };
      }
      if (url.startsWith("/api/exportaciones/")) {
        if (opciones?.descargaPendiente) {
          await opciones.descargaPendiente;
        }
        return { ...respuestasBlob, url };
      }
      return { ok: true, status: 200, json: async () => ({}), url };
    }),
  );
}

function montar(ruta = "/exportar") {
  return render(
    <MemoryRouter initialEntries={[ruta]}>
      <App />
    </MemoryRouter>,
  );
}

describe("Exportar documentos (Fase 5, D-02/D-10/D-15 — sketch 013)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
    localStorage.clear();
    vi.stubGlobal("URL", {
      ...URL,
      createObjectURL: vi.fn(() => "blob:prueba"),
      revokeObjectURL: vi.fn(),
    });
  });
  afterEach(() => cleanup());

  test("Test 1: rol consulta ve solo la ficha del caso (D-02) y el banner de simulados (D-15)", async () => {
    simularApi({ rol: "consulta" });
    montar();

    expect(await screen.findByTestId("ficha-ficha")).toBeInTheDocument();
    expect(screen.queryByTestId("ficha-informe")).not.toBeInTheDocument();
    expect(screen.queryByTestId("ficha-comparativo")).not.toBeInTheDocument();
    expect(screen.queryByTestId("ficha-crudo")).not.toBeInTheDocument();
    expect(screen.getByTestId("banner-simulados").textContent).toContain("DATOS SIMULADOS");
    // Sin bitácora para consulta (D-10: lo prohibido ni aparece).
    expect(screen.queryByTestId("seccion-bitacora")).not.toBeInTheDocument();
  });

  test("Test 2: rol decisión ve ficha, informe y comparativo; sin crudo ni bitácora", async () => {
    simularApi({ rol: "decision" });
    montar();

    expect(await screen.findByTestId("ficha-ficha")).toBeInTheDocument();
    expect(screen.getByTestId("ficha-informe")).toBeInTheDocument();
    expect(screen.getByTestId("ficha-comparativo")).toBeInTheDocument();
    expect(screen.queryByTestId("ficha-crudo")).not.toBeInTheDocument();
    expect(screen.queryByTestId("seccion-bitacora")).not.toBeInTheDocument();
  });

  test("Test 3: administración ve las 4 fichas y la bitácora de descargas (D-10)", async () => {
    simularApi({ rol: "administracion" });
    montar();

    expect(await screen.findByTestId("ficha-ficha")).toBeInTheDocument();
    expect(screen.getByTestId("ficha-informe")).toBeInTheDocument();
    expect(screen.getByTestId("ficha-comparativo")).toBeInTheDocument();
    expect(screen.getByTestId("ficha-crudo")).toBeInTheDocument();
    expect(await screen.findByTestId("tabla-bitacora")).toBeInTheDocument();
    expect(screen.getByTestId("seccion-bitacora").textContent).toContain("Ley 1581");
  });

  test("Test 4: selector de ficha muestra EV-id · nombre de intersección (nombre resuelto del catálogo)", async () => {
    simularApi({ rol: "consulta" });
    montar();

    const selector = await screen.findByTestId("ficha-selector");
    await waitFor(() => {
      expect((selector as HTMLSelectElement).textContent).toContain("Calle 9 - Carrera 50");
    });
    expect((selector as HTMLSelectElement).textContent).toContain("EV-7");
  });

  test("Test 5: descargar ficha — Generando… en su ficha, toast de éxito y botón restaurado", async () => {
    const usuario = userEvent.setup();
    // Promesa diferida: sostiene el estado "generando" mientras afirmamos.
    let liberar!: () => void;
    const descargaPendiente = new Promise<void>((resolver) => {
      liberar = resolver;
    });
    simularApi({ rol: "consulta", descargaPendiente });
    montar();

    const boton = await screen.findByRole("button", { name: /Descargar/ });
    await usuario.click(boton);

    // Durante la generación el botón muestra "Generando…" (con spinner).
    expect(await screen.findByText(/Generando/)).toBeInTheDocument();
    // Liberar la descarga → toast de éxito.
    liberar();
    expect(await screen.findByTestId("toast-exportar")).toBeInTheDocument();
    expect(screen.getByTestId("toast-exportar").textContent).toContain("Documento generado.");
    // El botón vuelve a "Descargar" (estado restaurado).
    await waitFor(() => {
      expect(screen.getByRole("button", { name: /Descargar/ })).toBeInTheDocument();
    });
  });

  test("Test 6: fallo de descarga — toast de error y botón restaurado", async () => {
    const usuario = userEvent.setup();
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: string) => {
        if (url.startsWith("/api/auth/me")) {
          return {
            ok: true,
            status: 200,
            json: async () => ({
              nombre: "Admin Uno",
              usuario: "admin.u",
              rol: "administracion",
            }),
            url,
          };
        }
        if (url.startsWith("/api/eventos")) {
          return {
            ok: true,
            status: 200,
            json: async () => ({ total: 0, offset: 0, limit: 1000, eventos: [] }),
            url,
          };
        }
        if (url.startsWith("/api/intersecciones")) {
          return { ok: true, status: 200, json: async () => [], url };
        }
        if (url.startsWith("/api/admin/bitacora")) {
          return {
            ok: true,
            status: 200,
            json: async () => ({ total: 0, offset: 0, limit: 25, filas: [] }),
            url,
          };
        }
        if (url.startsWith("/api/exportaciones/")) {
          return { ok: false, status: 500, json: async () => ({ detail: "fallo" }), url };
        }
        return { ok: true, status: 200, json: async () => ({}), url };
      }),
    );
    montar();

    // Esperar a que la página cargue (fichas presentes; los catálogos fallan
    // silenciosamente a vacío).
    expect(await screen.findByTestId("ficha-ficha")).toBeInTheDocument();
    const botonCrudo = screen.getByTestId("ficha-crudo").querySelector("button");
    expect(botonCrudo).not.toBeNull();
    await usuario.click(botonCrudo!);

    expect(await screen.findByTestId("toast-exportar")).toBeInTheDocument();
    expect(screen.getByTestId("toast-exportar").textContent).toContain(
      "No se pudo generar el documento",
    );
    await waitFor(() => {
      expect(screen.getByTestId("ficha-crudo").textContent).toContain("Descargar");
    });
  });

  test("Test 7: bitácora que falla no rompe la página (mensaje de carga/aviso)", async () => {
    simularApi({ rol: "administracion", bitacoraFalla: true });
    montar();

    expect(await screen.findByTestId("ficha-ficha")).toBeInTheDocument();
    // La sección de bitácora existe pero sin filas — la página sigue usable.
    expect(screen.getByTestId("seccion-bitacora")).toBeInTheDocument();
  });

  test("Test 8: aviso de truncamiento cuando el catálogo tiene más eventos que la primera página (WR-3 de 05-REVIEW)", async () => {
    simularApi({ rol: "consulta", eventosTotal: 5000 });
    montar();

    expect(await screen.findByTestId("ficha-ficha")).toBeInTheDocument();
    expect(
      await screen.findByText(/Mostrando los primeros 2 eventos de 5000/),
    ).toBeInTheDocument();
  });
});
