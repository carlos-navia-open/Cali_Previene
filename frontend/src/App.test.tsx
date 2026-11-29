import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, test, vi } from "vitest";
import type { EstadoIngesta, PaginaPrioridades } from "./api/cliente";
import App from "./App";

const estadoVacio: EstadoIngesta = {
  total_eventos: 0,
  periodo_inicio: null,
  periodo_fin: null,
  fuente: null,
  es_simulado: false,
  ultima_ingesta: null,
};

const paginaVacia: PaginaPrioridades = {
  total: 0,
  offset: 0,
  limit: 100,
  prioridades: [],
};

function paginaConPrioridades(): PaginaPrioridades {
  return {
    total: 2,
    offset: 0,
    limit: 100,
    prioridades: [
      {
        id: 91,
        rank: 1,
        pet_segundos: 0.74,
        banda: "critico",
        interseccion_id: 1,
        actor_principal_id: 5,
        actor_secundario_id: 2,
        es_actor_prioritario: true,
        recurrencia_critica: 12,
        fecha_hora: "2026-10-12T17:42:00",
        es_simulado: true,
        video_url: "/media/clips/carrera56-calle9.ogv",
        fuente: "Plataforma central CGM Cali y analítica de tráfico (simulada)",
        periodo: "octubre 2026",
        criterio: "Prioritario: peatón · PET 0,74 s",
        limitaciones: "Datos de demostración generados a partir de agregados reales; no sustituyen la operación de la plataforma.",
        estado_decision: null,
        decision_version: null,
        decision_resumen: null,
      },
      {
        id: 87,
        rank: 2,
        pet_segundos: 1.4,
        banda: "alto",
        interseccion_id: 2,
        actor_principal_id: 4,
        actor_secundario_id: null,
        es_actor_prioritario: false,
        recurrencia_critica: 3,
        fecha_hora: "2026-10-12T18:10:00",
        es_simulado: true,
        video_url: null,
        fuente: "Plataforma central CGM Cali y analítica de tráfico (simulada)",
        periodo: "octubre 2026",
        criterio: "Prioritario: otro actor vial · PET 1,40 s",
        limitaciones: "Datos de demostración generados a partir de agregados reales; no sustituyen la operación de la plataforma.",
        estado_decision: null,
        decision_version: null,
        decision_resumen: null,
      },
    ],
  };
}

const indicadoresVacios = {
  eventos_criticos: null,
  pet_minimo: null,
  interseccion_mas_critica: null,
  eventos_con_motociclista: null,
  franja_critica: null,
};

/**
 * Simula la API por ruta: el estado de ingesta para /admin y los endpoints
 * del tablero (catálogos, periodos, indicadores, prioridades) para la ruta /.
 */
function simularFetch(
  estado: EstadoIngesta = estadoVacio,
  prioridades: PaginaPrioridades = paginaVacia,
) {
  return vi.fn(async (url: string) => {
    let cuerpo: unknown;
    // Fase 5 (ROLE-01): el SesionProveedor resuelve la identidad al arrancar —
    // una sesión activa mantiene las rutas protegidas renderizando.
    if (url.startsWith("/api/auth/me"))
      cuerpo = { nombre: "Funcionaria de Pruebas", usuario: "funcionaria.p", rol: "administracion" };
    else if (url.startsWith("/api/periodos")) cuerpo = [{ anio: 2026, mes: 10, etiqueta: "octubre 2026" }];
    else if (url.startsWith("/api/intersecciones")) cuerpo = [{ id: 1, nombre: "Carrera 56 - Calle 9" }];
    else if (url.startsWith("/api/actores")) cuerpo = [{ id: 5, nombre: "Motocicleta", peso_relativo: 1.4 }];
    else if (url.startsWith("/api/indicadores")) cuerpo = indicadoresVacios;
    else if (url.startsWith("/api/prioridades")) cuerpo = prioridades;
    // COMP-03: umbrales de bandas que la página /admin lee al montar.
    else if (url.startsWith("/api/parametros/bandas")) cuerpo = { critico_max: 1, alto_max: 3 };
    // Fase 5 (D-04): la sección "Usuarios y roles" consulta el listado —
    // el fallback (DTO de ingesta, un objeto) rompería usuarios.map.
    else if (url.startsWith("/api/admin/usuarios"))
      cuerpo = [
        {
          id: 1,
          persona_id: 1,
          nombre: "Administrador del sistema",
          usuario: "admin",
          rol: "administracion",
          activo: true,
          ultimo_ingreso: null,
        },
      ];
    else cuerpo = estado;
    return {
      ok: true,
      status: 200,
      json: async () => cuerpo,
      url,
    };
  });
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
    // La identidad resuelve async (ROLE-01): esperar el contenido protegido.
    expect(
      await screen.findByText(/Bienvenido a Cali Previene/i),
    ).toBeInTheDocument();
  });

  test("la ruta /admin muestra la carga de datos de demostración", async () => {
    render(
      <MemoryRouter initialEntries={["/admin"]}>
        <App />
      </MemoryRouter>,
    );
    expect(
      await screen.findByRole("button", { name: /cargar datos de demostración/i }),
    ).toBeInTheDocument();
  });

  test("la ruta / renderiza el tablero con la prioridad recibida (D-03)", async () => {
    vi.stubGlobal("fetch", simularFetch(estadoVacio, paginaConPrioridades()));
    render(
      <MemoryRouter initialEntries={["/"]}>
        <App />
      </MemoryRouter>,
    );
    // La prioridad #91 llega del endpoint y el tablero (tabla) la muestra.
    expect(
      await screen.findByRole("row", { name: /Prioridad 1: PET 0,74 s/i }),
    ).toBeInTheDocument();
    // PET con coma decimal (D-14) y mini-frase de criterio (PRIOR-02).
    expect(screen.getAllByText(/0,74 s/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/Prioritario: peatón/).length).toBeGreaterThan(0);
  });
});
