import { cleanup, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, test, vi } from "vitest";
import type { PaginaPrioridades, Prioridad } from "../api/cliente";
import Tablero from "./Tablero";
import { SesionContexto } from "../contexto/SesionContexto";

function prioridadBase(sobre: Partial<Prioridad>): Prioridad {
  return {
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
    limitaciones:
      "Datos de demostración generados a partir de agregados reales; no sustituyen la operación de la plataforma.",
    estado_decision: null,
    decision_version: null,
    decision_resumen: null,
    ...sobre,
  };
}

const paginaConPrioridades: PaginaPrioridades = {
  total: 2,
  offset: 0,
  limit: 100,
  prioridades: [
    prioridadBase({}),
    prioridadBase({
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
      video_url: null,
      criterio: "Prioritario: otro actor vial · PET 1,40 s",
    }),
  ],
};

const paginaVacia: PaginaPrioridades = {
  total: 0,
  offset: 0,
  limit: 100,
  prioridades: [],
};

const intersecciones = [
  { id: 1, nombre: "Carrera 56 - Calle 9" },
  { id: 2, nombre: "Calle 9 - Carrera 50" },
];

const actores = [
  { id: 5, nombre: "Motocicleta", peso_relativo: 1.4 },
  { id: 4, nombre: "Automóvil", peso_relativo: 1.0 },
];

const periodos = [
  { anio: 2026, mes: 10, etiqueta: "octubre 2026" },
  { anio: 2026, mes: 9, etiqueta: "septiembre 2026" },
];

const indicadores = {
  eventos_criticos: 12,
  pet_minimo: 0.74,
  interseccion_mas_critica: { id: 1, nombre: "Carrera 56 - Calle 9", criticos: 12 },
  eventos_con_motociclista: 7,
  franja_critica: { franja: "tarde", rango: "12–18 h" },
};

type UrlRegistrada = string;

/**
 * Simula la API completa del tablero: catálogos, periodos, prioridades e
 * indicadores. Registra las URLs para afirmar la coherencia de parámetros
 * entre la lista y los indicadores (Pitfall 8).
 */
function simularApi(opciones?: { prioridades?: PaginaPrioridades }) {
  const urls: UrlRegistrada[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => {
      urls.push(url);
      let cuerpo: unknown;
      if (url.startsWith("/api/intersecciones")) cuerpo = intersecciones;
      else if (url.startsWith("/api/actores")) cuerpo = actores;
      else if (url.startsWith("/api/periodos")) cuerpo = periodos;
      else if (url.startsWith("/api/indicadores")) cuerpo = indicadores;
      else cuerpo = opciones?.prioridades ?? paginaConPrioridades;
      return { ok: true, status: 200, json: async () => cuerpo, url };
    }),
  );
  return { urls };
}

function montar() {
  return render(
    <MemoryRouter initialEntries={["/"]}>
      {/* Fase 5 (sketch 011): PanelExplicacion usa useSesion para condicionar
          "Decidir este caso" — el test monta el componente suelto con una
          sesión de administración inyectada. */}
      <SesionContexto.Provider
        value={{
          sesion: { nombre: "Admin", usuario: "admin", rol: "administracion" },
          cargando: false,
          iniciarSesion: () => Promise.reject(new Error("no aplica")),
          cerrarSesion: () => Promise.resolve(),
          cambiarContrasena: () => Promise.reject(new Error("no aplica")),
        }}
      >
        <Tablero />
      </SesionContexto.Provider>
    </MemoryRouter>,
  );
}

describe("Tablero de prioridades (D-01/D-03/D-08/D-09/D-16)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
  });

  test("renderiza la prioridad recibida del endpoint con su criterio", async () => {
    simularApi();
    montar();
    // La prioridad #91 llega del endpoint y se muestra en la tabla (rank 1).
    const fila = await screen.findByRole("row", {
      name: /Prioridad 1: PET 0,74 s en Carrera 56 - Calle 9/i,
    });
    expect(fila).toBeInTheDocument();
    // PET con coma decimal (D-14) y mini-frase de criterio visible (PRIOR-02).
    expect(screen.getAllByText(/0,74 s/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/Prioritario: peatón/).length).toBeGreaterThan(0);
  });

  test("inicializa el selector de mes en el más reciente con datos (D-09)", async () => {
    const { urls } = simularApi();
    montar();
    // El selector muestra octubre 2026 (primero de /api/periodos).
    const selector = (await screen.findByTestId("selector-mes")) as HTMLSelectElement;
    await waitFor(() => expect(selector.value).toBe("2026-10"));
    // La lista se pidió con ese mes (Pitfall 11: nunca el reloj del navegador).
    await waitFor(() =>
      expect(urls.some((u) => u.startsWith("/api/prioridades?") && u.includes("mes=10"))).toBe(true),
    );
  });

  test("lista e indicadores se piden con los MISMOS filtros (Pitfall 8)", async () => {
    const usuario = userEvent.setup();
    const { urls } = simularApi();
    montar();
    await screen.findByTestId("selector-mes");
    await waitFor(() => expect(urls.some((u) => u.startsWith("/api/indicadores"))).toBe(true));

    // Cambiar el filtro de franja dispara una nueva petición de lista E indicadores.
    urls.length = 0;
    await usuario.selectOptions(screen.getByLabelText("Franja horaria"), "tarde");
    await waitFor(() => {
      const lista = urls.find((u) => u.startsWith("/api/prioridades?"));
      const resumen = urls.find((u) => u.startsWith("/api/indicadores?"));
      expect(lista).toBeDefined();
      expect(resumen).toBeDefined();
      const extraer = (u: string) => new URL(u, "http://x").search;
      expect(extraer(lista!)).toBe(extraer(resumen!));
      expect(extraer(lista!)).toContain("franja=tarde");
    });
    // Ajuste 2 (2026-11-26): con el filtro de franja activo, la tarjeta de
    // críticos cambia la cola del rótulo (ya no son "todas las intersecciones").
    expect(await screen.findByText(/según filtros/)).toBeInTheDocument();
    expect(screen.queryByText(/todas las intersecciones/)).not.toBeInTheDocument();
  });

  test("muestra los cuatro indicadores, la pill del mes y el chip de franja crítica (D-11/D-16, IN-03)", async () => {
    simularApi();
    montar();
    // WR-01: los datos llegan en la segunda tanda (catálogos primero) — se
    // espera una tarjeta de datos, no el título de la sección (que está
    // presente desde el primer render).
    expect(await screen.findByText(/Eventos críticos del mes/i)).toBeInTheDocument();
    // Ajuste 2 (2026-11-26): sin filtros activos, la cola del rótulo dice
    // "todas las intersecciones".
    expect(screen.getByText(/todas las intersecciones/)).toBeInTheDocument();
    expect(screen.getByText("Resumen de indicadores del mes")).toBeInTheDocument();
    // IN-03: pill del mes junto al título (UI-SPEC paso 3).
    expect(screen.getByTestId("pill-mes")).toHaveTextContent("octubre 2026");
    expect(screen.getByText(/PET mínimo del mes/i)).toBeInTheDocument();
    expect(screen.getByText(/Intersección más crítica/i)).toBeInTheDocument();
    expect(screen.getByText(/Eventos con actor prioritario/i)).toBeInTheDocument();
    // D-11: chip textual, sin gráficas — partes servidas por el backend.
    expect(screen.getByTestId("franja-critica")).toHaveTextContent(
      "Franja más crítica: tarde (12–18 h)",
    );
  });

  test("estado BD vacía: copy contractual, enlace a administración y sin Limpiar filtros (D-08, IN-07)", async () => {
    // Periodos vacío = BD sin eventos: estado global distinto del filtrado.
    // IN-07: prueba única con las TRES afirmaciones del estado D-08.
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: string) => {
        const cuerpo =
          url.startsWith("/api/periodos") || url.startsWith("/api/intersecciones") || url.startsWith("/api/actores")
            ? []
            : url.startsWith("/api/indicadores")
              ? {
                  eventos_criticos: null,
                  pet_minimo: null,
                  interseccion_mas_critica: null,
                  eventos_con_motociclista: null,
                  franja_critica: null,
                }
              : paginaVacia;
        return { ok: true, status: 200, json: async () => cuerpo, url };
      }),
    );
    montar();
    // Copy bloqueado UI-SPEC: heading + body + acción.
    expect(await screen.findByText(/No se han presentado eventos en las intersecciones/i)).toBeInTheDocument();
    expect(screen.getByText(/Verifique que la base de datos esté correctamente enlazada y cargada/i)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /ir a administración/i })).toHaveAttribute("href", "/admin");
    // Pitfall 9: el botón "Limpiar filtros" NO aparece sin filtros activos.
    expect(screen.queryByRole("button", { name: /limpiar filtros/i })).not.toBeInTheDocument();
  });

  test("error de consulta presenta el fallo y permite reintentar", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => {
        throw new TypeError("Failed to fetch");
      }),
    );
    montar();
    expect(await screen.findByText(/No se pudo conectar con el servidor/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /reintentar/i })).toBeInTheDocument();
  });

  test("filtro sin resultados muestra 'Ningún evento coincide' + 'Limpiar filtros' (Task 2)", async () => {
    const usuario = userEvent.setup();
    // Con periodos pero página filtrada vacía: estado de filtros, no de BD.
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: string) => {
        let cuerpo: unknown;
        if (url.startsWith("/api/periodos")) cuerpo = periodos;
        else if (url.startsWith("/api/intersecciones")) cuerpo = intersecciones;
        else if (url.startsWith("/api/actores")) cuerpo = actores;
        else if (url.startsWith("/api/indicadores")) cuerpo = indicadores;
        else cuerpo = paginaVacia;
        return { ok: true, status: 200, json: async () => cuerpo, url };
      }),
    );
    montar();
    expect(await screen.findByText(/Ningún evento coincide con los filtros/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /limpiar filtros/i })).toBeInTheDocument();
    // Pitfall 9: sin "Ir a administración" cuando hay filtros activos.
    expect(screen.queryByRole("link", { name: /ir a administración/i })).not.toBeInTheDocument();

    // "Limpiar filtros" restablece y vuelve a pedir la lista.
    await usuario.click(screen.getByRole("button", { name: /limpiar filtros/i }));
    expect(screen.getByLabelText("Intersección")).toHaveValue("");
    expect(screen.getByLabelText("Actor vial")).toHaveValue("");
    expect(screen.getByLabelText("Franja horaria")).toHaveValue("");
  });

  test("carga inicial presenta 'Cargando eventos…' mientras llegan los datos (Task 2, WR-01)", async () => {
    // WR-01: sin periodo NO se pide nada — la primera tanda son solo
    // catálogos; lista e indicadores salen después, ya con el mes de D-09.
    const pendientes: Array<{ url: string; resolver: (cuerpo: unknown) => void }> = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(
        (url: string) =>
          new Promise((resolve) => {
            pendientes.push({
              url,
              resolver: (cuerpo: unknown) =>
                resolve({ ok: true, status: 200, json: async () => cuerpo, url }),
            });
          }),
      ),
    );
    montar();

    function resolverTanda() {
      for (const { url, resolver } of pendientes.splice(0)) {
        let cuerpo: unknown;
        if (url.startsWith("/api/periodos")) cuerpo = periodos;
        else if (url.startsWith("/api/intersecciones")) cuerpo = intersecciones;
        else if (url.startsWith("/api/actores")) cuerpo = actores;
        else if (url.startsWith("/api/indicadores")) cuerpo = indicadores;
        else cuerpo = paginaConPrioridades;
        resolver(cuerpo);
      }
    }

    // Tanda 1: SOLO catálogos — ninguna petición de datos sin periodo (WR-01).
    await waitFor(() => expect(pendientes.length).toBe(3));
    expect(
      pendientes.every(
        ({ url }) => !url.startsWith("/api/prioridades") && !url.startsWith("/api/indicadores"),
      ),
    ).toBe(true);
    resolverTanda();

    // Tanda 2: lista + indicadores, ya con el mes más reciente (D-09).
    await waitFor(() => expect(pendientes.length).toBe(2));
    expect(pendientes.every(({ url }) => url.includes("mes=10"))).toBe(true);
    resolverTanda();

    await screen.findByRole("row", { name: /Prioridad 1/i });
  });

  test("un solo evento conserva las cuatro medidas válidas (zero-one-many, Task 2)", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: string) => {
        let cuerpo: unknown;
        if (url.startsWith("/api/periodos")) cuerpo = periodos;
        else if (url.startsWith("/api/intersecciones")) cuerpo = intersecciones;
        else if (url.startsWith("/api/actores")) cuerpo = actores;
        else if (url.startsWith("/api/indicadores"))
          cuerpo = {
            eventos_criticos: 1,
            pet_minimo: 0.74,
            interseccion_mas_critica: { id: 1, nombre: "Carrera 56 - Calle 9", criticos: 1 },
            eventos_con_motociclista: 1,
            franja_critica: null,
          };
        else
          cuerpo = {
            total: 1,
            offset: 0,
            limit: 100,
            prioridades: [prioridadBase({})],
          };
        return { ok: true, status: 200, json: async () => cuerpo, url };
      }),
    );
    montar();
    await screen.findByRole("row", { name: /Prioridad 1/i });
    // Con 1 evento: PET mínimo = ese PET, intersección más crítica = la única.
    await waitFor(() => {
      expect(screen.getAllByText("0,74 s").length).toBeGreaterThan(0);
      expect(screen.getAllByText("Carrera 56 - Calle 9").length).toBeGreaterThan(0);
    });
  });

  test("backstop: el nombre largo 'Carrera 56 - Calle 9' permanece íntegro (Task 2)", async () => {
    simularApi();
    montar();
    // WR-01: la tarjeta de indicadores llega una tanda después de la fila —
    // se esperan AMBAS apariciones del nombre, no solo la primera.
    await waitFor(() =>
      expect(screen.getAllByText("Carrera 56 - Calle 9").length).toBeGreaterThanOrEqual(2),
    );
    const celdas = screen.getAllByText("Carrera 56 - Calle 9");
    for (const celda of celdas) {
      expect(celda).toHaveTextContent("Carrera 56 - Calle 9");
    }
  });

  test("paginación real: Pagination bajo la tabla y offset al cambiar de página (WR-02, UI-SPEC paso 8)", async () => {
    const usuario = userEvent.setup();
    const paginaLarga: PaginaPrioridades = {
      total: 60,
      offset: 0,
      limit: 25,
      prioridades: [prioridadBase({})],
    };
    const { urls } = simularApi({ prioridades: paginaLarga });
    montar();
    await screen.findByRole("row", { name: /Prioridad 1/i });

    // 60 eventos con páginas de 25 → 3 páginas + conteo del periodo.
    const paginacion = screen.getByTestId("paginacion");
    expect(within(paginacion).getByText("3")).toBeInTheDocument();
    expect(screen.getByText(/Mostrando 1–1 de 60 eventos del periodo/i)).toBeInTheDocument();

    // Ir a la página 2 pide offset=25; el rank 1-based del backend continúa.
    urls.length = 0;
    await usuario.click(within(paginacion).getByText("2"));
    await waitFor(() =>
      expect(urls.some((u) => u.startsWith("/api/prioridades") && u.includes("offset=25"))).toBe(true),
    );
  });

  test("Limpiar filtros NO borra la fijación persistente (WR-04/D-18)", async () => {
    const usuario = userEvent.setup();
    // Fijación vigente del navegador (D-18), restaurada al montar.
    localStorage.setItem("cp:intersecciones-fijadas", JSON.stringify([1]));
    const urls: UrlRegistrada[] = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: string) => {
        urls.push(url);
        let cuerpo: unknown;
        if (url.startsWith("/api/intersecciones")) cuerpo = intersecciones;
        else if (url.startsWith("/api/actores")) cuerpo = actores;
        else if (url.startsWith("/api/periodos")) cuerpo = periodos;
        else if (url.startsWith("/api/indicadores")) cuerpo = indicadores;
        // Filtrar por Automóvil (id 4): sin resultados → estado de filtros.
        else if (url.includes("actor_id=4")) cuerpo = paginaVacia;
        else cuerpo = paginaConPrioridades;
        return { ok: true, status: 200, json: async () => cuerpo, url };
      }),
    );
    montar();
    await screen.findByRole("row", { name: /Prioridad 1/i });
    expect(screen.getByRole("button", { name: /quitar fijación de carrera 56 - calle 9/i })).toBeInTheDocument();

    // Filtrar por un actor sin resultados: aparece "Limpiar filtros".
    await usuario.selectOptions(screen.getByLabelText("Actor vial"), "4");
    expect(await screen.findByText(/Ningún evento coincide con los filtros/i)).toBeInTheDocument();

    // Limpiar: la fijación SOBREVIVE (localStorage intacto), la estrella sigue
    // encendida y el filtro de intersección vuelve a la intersección fijada.
    const peticionesAntes = urls.length;
    await usuario.click(screen.getByRole("button", { name: /limpiar filtros/i }));
    expect(await screen.findByRole("row", { name: /Prioridad 1/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /quitar fijación de carrera 56 - calle 9/i })).toBeInTheDocument();
    expect(JSON.parse(localStorage.getItem("cp:intersecciones-fijadas")!)).toEqual([1]);
    await waitFor(() =>
      expect(
        urls
          .slice(peticionesAntes)
          .some(
            (u) =>
              u.startsWith("/api/prioridades") && u.includes("interseccion_id=1") && !u.includes("actor_id"),
          ),
      ).toBe(true),
    );
  });
});

describe("Panel de explicación, fijar y coach-mark (D-04/D-07/D-17/D-18, 02-03)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
    localStorage.clear();
  });

  async function abrirPanel() {
    const usuario = userEvent.setup();
    simularApi();
    montar();
    const fila = await screen.findByRole("row", {
      name: /Prioridad 1: PET 0,74 s/i,
    });
    await usuario.click(fila);
    return usuario;
  }

  test("clic en el evento abre el modal con la explicación completa (D-13)", async () => {
    await abrirPanel();
    const panel = await screen.findByRole("dialog");
    expect(panel).toBeInTheDocument();
    expect(screen.getByText("DATOS SIMULADOS")).toBeInTheDocument();
    // El periodo aparece en el panel (además del título de la lista).
    expect(screen.getAllByText(/octubre 2026/).length).toBeGreaterThan(0);
    // ENMIENDA D-13 (G-02-16): el panel NO muestra Fuente ni Limitaciones por
    // evento; la recurrencia es SOLO el número (la intersección ya está en el
    // encabezado). "12" también aparece en los indicadores — afirmar dentro del panel.
    expect(within(panel).queryByText("Fuente")).not.toBeInTheDocument();
    expect(within(panel).queryByText("Limitaciones")).not.toBeInTheDocument();
    expect(within(panel).getByText("12")).toBeInTheDocument();
    expect(within(panel).queryByText(/casi-accidente\(s\) crítico\(s\)/)).not.toBeInTheDocument();
    expect(within(panel).getByText(/Prioritario: peatón · PET 0,74 s/)).toBeInTheDocument();
    // T-02-06: la marca simulada lee es_simulado del evento.
    expect(screen.getByTestId("marca-simulada")).toBeInTheDocument();
  });

  test("aviso único de fuente y limitaciones al pie del tablero (G-02-16, D-13 enmendado)", async () => {
    simularApi();
    montar();
    // El aviso de página SIEMPRE visible (sin abrir el panel).
    const aviso = await screen.findByTestId("aviso-fuente");
    expect(aviso).toHaveTextContent(
      /Fuente de los datos: Plataforma central CGM Cali y analítica de tráfico \(simulada\)\. Limitaciones del piloto: datos de demostración generados a partir de agregados reales; no sustituyen la operación de la plataforma\./,
    );
  });

  test("red de seguridad CSS: panel 1 columna con max-height 92vh (G-02-18)", async () => {
    // G-02-18: el spec exige max-height: 92vh (nunca implementado) y el
    // rediseño G-02-16 fija 1 columna — se afirma el CSS real, no el render.
    // Sin node:fs (tsconfig sin types node) ni fetch/?raw (vitest 5 entrega
    // los CSS importados como string vacío en jsdom): se usa import.meta.url,
    // que en vitest sí es URL file:// del módulo de prueba.
    const urlModulo = new URL(import.meta.url);
    const rutaCss = new URL("../index.css", urlModulo);
    const { readFile } = await import("node:fs/promises");
    const css = await readFile(rutaCss, "utf-8");
    expect(css.length).toBeGreaterThan(0);
    expect(css).toMatch(/\.cp-panel\s*\{[^}]*max-height:\s*92vh/s);
    expect(css).toMatch(/\.cp-panel-grid\s*\{[^}]*grid-template-columns:\s*1fr/s);
    expect(css).not.toMatch(/\.cp-panel-grid\s*\{[^}]*210px/s);
  });

  test("los TRES mecanismos de cierre funcionan y el foco vuelve a la fila (Test 2)", async () => {
    // 1. Botón ✕.
    const usuario = await abrirPanel();
    await usuario.click(screen.getByRole("button", { name: /cerrar/i }));
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());

    // 2. Tecla Esc.
    await usuario.click(screen.getAllByTestId("prioridad-fila")[0]);
    await screen.findByRole("dialog");
    await usuario.keyboard("{Escape}");
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());

    // 3. Clic en la capa (backdrop).
    await usuario.click(screen.getAllByTestId("prioridad-fila")[0]);
    const panel = await screen.findByRole("dialog");
    await usuario.click(panel.parentElement!.querySelector(".modal-backdrop")!);
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());

    // El foco vuelve a la fila activadora.
    await waitFor(() =>
      expect(document.activeElement).toHaveAttribute("data-testid", "prioridad-fila"),
    );
  });

  test("video con URL muestra player con marca; null muestra el aviso exacto (D-07, Test 3)", async () => {
    // Con video_url: player embebido + marca CLIP DE DEMOSTRACIÓN.
    const usuario = await abrirPanel();
    expect(screen.getByTestId("video-demostracion")).toBeInTheDocument();
    expect(screen.getByText("CLIP DE DEMOSTRACIÓN")).toBeInTheDocument();
    expect(screen.getByTestId("video-demostracion").querySelector("video")).toHaveAttribute(
      "src",
      "/media/clips/carrera56-calle9.ogv",
    );
    // Desmontar: cambiar el stub de fetch no dispara refetch (los filtros no
    // cambian), así que re-montamos para que el componente consuma el stub nuevo.
    cleanup();
    vi.unstubAllGlobals();

    // Con video_url null: el aviso exacto en el lugar del video.
    const sinVideo: PaginaPrioridades = {
      ...paginaConPrioridades,
      prioridades: [
        prioridadBase({ id: 91, video_url: null }),
        prioridadBase({ id: 87, rank: 2, pet_segundos: 1.4, banda: "alto", es_actor_prioritario: false, video_url: null }),
      ],
    };
    simularApi({ prioridades: sinVideo });
    montar();
    const fila = await screen.findByRole("row", { name: /Prioridad 1/i });
    await usuario.click(fila);
    const panel = await screen.findByRole("dialog");
    const ausente = within(panel).getByTestId("video-ausente");
    expect(ausente).toHaveTextContent("Video no disponible para este evento");
  });

  test("evento no simulado no lleva la marca DATOS SIMULADOS", async () => {
    vi.unstubAllGlobals();
    const sinMarca: PaginaPrioridades = {
      ...paginaConPrioridades,
      prioridades: [prioridadBase({ id: 91, es_simulado: false, fuente: "operacion_real", limitaciones: "" })],
    };
    simularApi({ prioridades: sinMarca });
    montar();
    const fila = await screen.findByRole("row", { name: /Prioridad 1/i });
    await userEvent.setup().click(fila);
    await screen.findByRole("dialog");
    expect(screen.queryByTestId("marca-simulada")).not.toBeInTheDocument();
    // D-13 enmendado: la fuente ya no se muestra por evento dentro del panel.
    const panel = screen.getByRole("dialog");
    expect(within(panel).queryByText("operacion_real")).not.toBeInTheDocument();
  });

  test("fijar intersección persiste IDs y limita la consulta (D-17/D-18, Test 4)", async () => {
    const usuario = userEvent.setup();
    const { urls } = simularApi();
    montar();
    await screen.findByRole("row", { name: /Prioridad 1/i });

    // Fijar la intersección de la primera fila.
    await usuario.click(screen.getByRole("button", { name: /fijar intersección carrera 56 - calle 9/i }));
    await waitFor(() =>
      expect(urls.some((u) => u.includes("interseccion_id=1"))).toBe(true),
    );
    // Persistencia en localStorage (D-18).
    expect(JSON.parse(localStorage.getItem("cp:intersecciones-fijadas")!)).toEqual([1]);
    // El botón alterna su etiqueta accesible.
    expect(screen.getByRole("button", { name: /quitar fijación de carrera 56 - calle 9/i })).toBeInTheDocument();
  });

  test("fijar una segunda intersección REEMPLAZA la fijación (una estrella = un filtro, WR-03)", async () => {
    const usuario = userEvent.setup();
    const { urls } = simularApi();
    montar();
    await screen.findByRole("row", { name: /Prioridad 1/i });

    // Fijar la primera intersección.
    await usuario.click(screen.getByRole("button", { name: /fijar intersección carrera 56 - calle 9/i }));
    await waitFor(() => expect(urls.some((u) => u.includes("interseccion_id=1"))).toBe(true));

    // Fijar la segunda: REEMPLAZA (D-17 singular) — no quedan dos estrellas
    // encendidas con un solo filtro efectivo.
    await usuario.click(screen.getByRole("button", { name: /fijar intersección calle 9 - carrera 50/i }));
    await waitFor(() =>
      expect(urls.some((u) => u.includes("interseccion_id=2") && !u.includes("interseccion_id=1"))).toBe(true),
    );
    expect(JSON.parse(localStorage.getItem("cp:intersecciones-fijadas")!)).toEqual([2]);
    expect(screen.queryByRole("button", { name: /quitar fijación de carrera 56 - calle 9/i })).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: /quitar fijación de calle 9 - carrera 50/i })).toBeInTheDocument();
  });

  test("fijación previa se restaura entre visitas", async () => {
    localStorage.setItem("cp:intersecciones-fijadas", JSON.stringify([1]));
    simularApi();
    montar();
    await screen.findByRole("row", { name: /Prioridad 1/i });
    expect(screen.getByRole("button", { name: /quitar fijación de carrera 56 - calle 9/i })).toBeInTheDocument();
  });

  test("coach-mark aparece una sola vez hasta Entendido (Test 5)", async () => {
    const usuario = userEvent.setup();
    simularApi();
    montar();
    // El copy del coach-mark es distinto de la ayuda bajo el título de la
    // tabla (ambos existen a la vez): usar el rol del botón Entendido.
    expect(await screen.findByRole("button", { name: /entendido/i })).toBeInTheDocument();
    await usuario.click(screen.getByRole("button", { name: /entendido/i }));
    expect(localStorage.getItem("cp:coach-visto")).toBe("true");
    expect(screen.queryByRole("button", { name: /entendido/i })).not.toBeInTheDocument();

    // Una segunda visita no vuelve a mostrarlo (viene de localStorage).
    vi.unstubAllGlobals();
    simularApi();
    montar();
    await screen.findByRole("row", { name: /Prioridad 1/i });
    expect(screen.queryByRole("button", { name: /entendido/i })).not.toBeInTheDocument();
  });

  test("storage corrupto o denegado degrada sin excepción en AMBAS claves", async () => {
    // JSON malformado en ambas claves.
    localStorage.setItem("cp:intersecciones-fijadas", "{no-es-json");
    localStorage.setItem("cp:coach-visto", "{tampoco");
    simularApi();
    montar();
    // El tablero renderiza igual (coach visible, sin fijaciones).
    expect(await screen.findByRole("row", { name: /Prioridad 1/i })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /quitar fijación/i })).not.toBeInTheDocument();

    // Storage que lanza (modo privado): degradación sin excepción.
    vi.unstubAllGlobals();
    const stub = vi.spyOn(Storage.prototype, "getItem").mockImplementation(() => {
      throw new DOMException("denied");
    });
    vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => {
      throw new DOMException("denied");
    });
    simularApi();
    montar();
    expect(await screen.findByRole("row", { name: /Prioridad 1/i })).toBeInTheDocument();
    stub.mockRestore();
  });

  test("fila accesible por teclado: Enter abre el panel", async () => {
    const usuario = userEvent.setup();
    simularApi();
    montar();
    const fila = await screen.findByRole("row", { name: /Prioridad 1/i });
    fila.focus();
    await usuario.keyboard("{Enter}");
    expect(await screen.findByRole("dialog")).toBeInTheDocument();
  });
});

describe("Chip de decisión y filtro rápido (03-05 Task 2, D-16/D-17, sketch 005)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
    localStorage.clear();
  });

  test("Test 1: chip '✓ Decidida' ANTES del nombre + sub-línea resumen · v{n} — sin columnas nuevas", async () => {
    const conDecision: PaginaPrioridades = {
      ...paginaConPrioridades,
      prioridades: [
        prioridadBase({
          estado_decision: "decidida",
          decision_version: 1,
          decision_resumen: "Ajustar el temporizador del semáforo",
        }),
      ],
    };
    simularApi({ prioridades: conDecision });
    montar();
    await screen.findByRole("row", { name: /Prioridad 1/i });

    const chip = screen.getByTestId("chip-decision-evento-91");
    expect(chip).toHaveTextContent("✓ Decidida");
    // Sub-línea con resumen y versión bajo el nombre.
    const celda = chip.closest("td")!;
    expect(celda).toHaveTextContent(/Ajustar el temporizador del semáforo · v1/);
    // SIN columnas nuevas: los encabezados de Fase 2 quedan intactos.
    const encabezados = screen.getAllByTestId("tabla-prioridades")[0].querySelectorAll("thead th");
    expect(encabezados.length).toBe(8);
  });

  test("Test 2: '✕ Anulada' y '○ Sin decisión' según el estado servido", async () => {
    const variantes: PaginaPrioridades = {
      ...paginaConPrioridades,
      prioridades: [
        prioridadBase({ id: 91, estado_decision: "anulada", decision_version: 2, decision_resumen: "Operativo" }),
        prioridadBase({ id: 87, rank: 2, estado_decision: null, decision_version: null, decision_resumen: null }),
      ],
    };
    simularApi({ prioridades: variantes });
    montar();
    await screen.findByRole("row", { name: /Prioridad 1/i });

    expect(screen.getByTestId("chip-decision-evento-91")).toHaveTextContent("✕ Anulada");
    const chipSin = screen.getByTestId("chip-decision-evento-87");
    expect(chipSin).toHaveTextContent("○ Sin decisión");
    // Sin decisión → SIN sub-línea.
    expect(chipSin.closest("td")!).not.toHaveTextContent("· v");
  });

  test("Test 3: leyenda al pie de la tabla con el copy bloqueado (D-16)", async () => {
    simularApi();
    montar();
    expect(
      await screen.findByText(
        "✓ Decidida · ✕ Anulada · ○ Sin decisión — El estado se registra desde el detalle del evento.",
      ),
    ).toBeInTheDocument();
  });

  test("Test 4: 'Solo sin decisión' consulta con solo_sin_decision=true y marca aria-pressed (D-17)", async () => {
    const usuario = userEvent.setup();
    const { urls } = simularApi();
    montar();
    await screen.findByRole("row", { name: /Prioridad 1/i });

    urls.length = 0;
    await usuario.click(screen.getByRole("button", { name: "Solo sin decisión" }));
    expect(screen.getByRole("button", { name: "Solo sin decisión" })).toHaveAttribute("aria-pressed", "true");
    await waitFor(() => {
      const consulta = urls.find((u) => u.startsWith("/api/prioridades"));
      expect(consulta).toBeDefined();
      expect(consulta!).toContain("solo_sin_decision=true");
      // El offset se resetea al alternar el filtro.
      expect(consulta!).toContain("offset=0");
    });
  });

  test("Test 5 (backstop): sub-línea larga se trunca con elipsis + title completo", async () => {
    const resumenLargo =
      "Instalar semáforo peatonal con estudio de flujo peatonal previo y respaldo de energía para los bajones — texto largo de prueba del backstop";
    const conLargo: PaginaPrioridades = {
      ...paginaConPrioridades,
      prioridades: [
        prioridadBase({
          estado_decision: "decidida",
          decision_version: 3,
          decision_resumen: resumenLargo,
        }),
      ],
    };
    simularApi({ prioridades: conLargo });
    montar();
    await screen.findByRole("row", { name: /Prioridad 1/i });

    // El title lleva el texto completo CON la versión (así se renderiza).
    const sublinea = screen.getByTitle(`${resumenLargo} · v3`);
    expect(sublinea).toHaveClass("cp-sublinea");
  });
});
