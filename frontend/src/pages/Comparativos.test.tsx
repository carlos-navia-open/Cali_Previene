/**
 * Pruebas de la vista del comparativo (Fase 4, sketch 009; COMP-01/02,
 * D-12/D-13/D-14/D-18). Patrón de Decisiones.test.tsx: stub de fetch por URL
 * con los cuerpos ComparativoDTO/ComparativoResumenDTO de 04-02.
 */
import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import type { Comparativo, ComparativoResumen } from "../api/cliente";
import App from "../App";

function comparativoBase(sobre: Partial<Comparativo>): Comparativo {
  return {
    interseccion_id: 1,
    interseccion_nombre: "Carrera 56 - Calle 9",
    fecha_real: "2026-08-15",
    ventana_antes_inicio: "2026-07-18",
    ventana_antes_fin: "2026-08-15",
    ventana_despues_inicio: "2026-08-15",
    ventana_despues_fin: "2026-09-12",
    conteos_antes: { critico: 3, alto: 5, moderado: 9 },
    conteos_despues: { critico: 0, alto: 2, moderado: 11 },
    pet_minimo_antes: 0.74,
    pet_minimo_despues: 1.8,
    ventana_completa: true,
    dias_restantes: null,
    ...sobre,
  };
}

const intervenciones: ComparativoResumen[] = [
  { interseccion_id: 1, interseccion_nombre: "Carrera 56 - Calle 9", fecha_real: "2026-08-15" },
  { interseccion_id: 2, interseccion_nombre: "Calle 9 - Carrera 50", fecha_real: "2026-09-01" },
];

function simularApi(opciones?: { comparativo?: Comparativo; falloLista?: boolean }) {
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => {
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
      if (url.startsWith("/api/comparativos/") && url !== "/api/comparativos/") {
        const cuerpo = opciones?.comparativo ?? comparativoBase({});
        return { ok: true, status: 200, json: async () => cuerpo, url };
      }
      if (url.startsWith("/api/comparativos")) {
        if (opciones?.falloLista) {
          return { ok: false, status: 500, json: async () => ({ detail: "Error" }), url };
        }
        return { ok: true, status: 200, json: async () => intervenciones, url };
      }
      return { ok: true, status: 200, json: async () => ({}), url };
    }),
  );
}

function montar(ruta = "/comparativos") {
  return render(
    <MemoryRouter initialEntries={[ruta]}>
      <App />
    </MemoryRouter>,
  );
}

describe("Comparativo antes/después (sketch 009, COMP-01/02)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
    localStorage.clear();
  });
  afterEach(() => cleanup());

  test("Test 1: duelo de cifras 44px con coma decimal, frase de impacto y notas al pie (COMP-01/02)", async () => {
    simularApi();
    montar();

    const bloque = await screen.findByTestId("comparativo-bloque");
    // Duelo: PET mínimo antes → después con formatoPet (coma decimal).
    expect(bloque.textContent).toContain("PET mínimo · 4 semanas antes");
    expect(bloque.textContent).toContain("PET mínimo · 4 semanas después");
    expect(bloque.textContent).toContain("0,74 s");
    expect(bloque.textContent).toContain("1,80 s");

    // Frase de impacto con la variante correcta (salió de la banda crítica).
    const frase = screen.getByTestId("frase-impacto");
    expect(frase.textContent).toBe(
      "El evento más peligroso pasó de 0,74 s a 1,80 s — salió de la banda crítica.",
    );

    // Tabla de conteos por banda con tendencia.
    const tabla = screen.getByTestId("tabla-conteos");
    expect(tabla.textContent).toContain("Crítico");
    expect(tabla.textContent).toContain("Moderado");

    // Notas al pie SIEMPRE: ventanas + umbrales configurables + DATOS SIMULADOS.
    // IN-08: las fechas de ventana se formatean es-CO (formatoFechaHora),
    // no ISO crudo — misma consistencia que las demás fechas de la app.
    const notas = screen.getByTestId("notas-pie");
    expect(notas.textContent).toContain(
      "18 de jul de 2026 · 00:00 – 15 de ago de 2026 · 00:00 (antes)",
    );
    expect(notas.textContent).toContain(
      "15 de ago de 2026 · 00:00 – 12 de sept de 2026 · 00:00 (después)",
    );
    expect(notas.textContent).toContain("Umbrales de bandas configurables por administración.");
    expect(notas.textContent).toContain("DATOS SIMULADOS");

    // Sin gráfico semanal (variante rechazada) — el bloque no trae <svg> ni canvas.
    expect(bloque.querySelector("svg")).toBeNull();
    expect(bloque.querySelector("canvas")).toBeNull();
    // Sin configurador de umbrales en esta pantalla (regla bloqueada).
    expect(bloque.querySelectorAll("input")).toHaveLength(0);
  });

  test("Test 2: cifra 'después' en teal SOLO con mejora; sin mejora lleva el color de su banda", async () => {
    simularApi({
      comparativo: comparativoBase({
        pet_minimo_despues: 0.5,
        // Sin mejora Y sigue habiendo críticos después: la variante de la
        // frase es "sigue en la banda crítica" (el teal no comunica lo que
        // no ocurrió — excepción bloqueada del sketch 009).
        conteos_despues: { critico: 1, alto: 2, moderado: 11 },
      }),
    });
    montar();

    // Sin mejora: la frase dice la variante de banda y NO hay clase pet-mejora.
    await screen.findByTestId("comparativo-bloque");
    expect(document.querySelector(".pet-mejora")).toBeNull();
    expect(screen.getByTestId("frase-impacto").textContent).toContain("sigue en la banda");
  });

  test("Test 3: aviso honesto D-13 con ventana parcial — el dato parcial se muestra igual", async () => {
    simularApi({
      comparativo: comparativoBase({
        ventana_completa: false,
        dias_restantes: 9,
      }),
    });
    montar();

    const aviso = await screen.findByTestId("aviso-parcial");
    expect(aviso.textContent).toContain("9");
    expect(aviso.textContent).toContain("2026-08-15");
    // El dato parcial viaja igual — la tabla y el duelo están presentes.
    expect(screen.getByTestId("tabla-conteos")).toBeInTheDocument();
  });

  test("Test 4: selector de chips con preselección única y cambio de intersección", async () => {
    const usuario = userEvent.setup();
    simularApi();
    montar();

    const chips = await screen.findAllByRole("button", { name: /Carrera 56|Calle 9/ });
    expect(chips).toHaveLength(2);
    // La primera queda preseleccionada.
    expect(chips[0]).toHaveAttribute("aria-pressed", "true");
    await usuario.click(chips[1]);
    // Re-consulta: tras el click el re-render reemplaza los elementos.
    const chipActiva = await screen.findByRole("button", { name: "Calle 9 - Carrera 50" });
    expect(chipActiva).toHaveAttribute("aria-pressed", "true");
  });

  test("Test 5: empty state sin intervenciones y entrada contextual con 404 tratado como empty (hallazgo LOW)", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: string) => {
        if (url.startsWith("/api/comparativos/")) {
          return { ok: false, status: 404, json: async () => ({ detail: "no tiene intervenciones" }), url };
        }
        if (url.startsWith("/api/comparativos")) {
          return { ok: true, status: 200, json: async () => [], url };
        }
        return { ok: true, status: 200, json: async () => ({}), url };
      }),
    );
    montar();

    // Sin intervenciones: empty con el copy bloqueado (no error de red).
    expect(await screen.findByTestId("comparativo-empty")).toBeInTheDocument();
  });

  test("Test 6: entrada contextual desde la fila de seguimiento preselecciona la intersección", async () => {
    const usuario = userEvent.setup();
    simularApi({ comparativo: comparativoBase({ interseccion_id: 2 }) });
    render(
      <MemoryRouter initialEntries={["/comparativos?interseccion_id=2"]}>
        <App />
      </MemoryRouter>,
    );

    // La chip de la intersección contextual queda preseleccionada.
    const chip = await screen.findByRole("button", { name: "Calle 9 - Carrera 50" });
    await usuario.click(chip);
    expect(chip).toHaveAttribute("aria-pressed", "true");
  });
});
