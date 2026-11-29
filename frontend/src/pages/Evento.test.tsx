/**
 * Pruebas de la pantalla dedicada /evento/:id (03-04, D-01..D-11, VIDEO-01..03).
 * Patrón de Tablero.test.tsx: fetch global simulado con URLs registradas +
 * MemoryRouter. El detalle trae TODO resuelto por el backend (patrón C-2).
 */
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import type { DetalleEvento } from "../api/cliente";
import App from "../App";

function detalleBase(sobre: Partial<DetalleEvento>): DetalleEvento {
  return {
    id: 45,
    interseccion_id: 1,
    interseccion_nombre: "Carrera 56 - Calle 9",
    fecha_hora: "2026-10-12T17:42:00",
    franja: "tarde",
    pet_segundos: 0.74,
    actor_principal_id: 5,
    actor_principal_nombre: "Motocicleta",
    actor_secundario_id: 4,
    actor_secundario_nombre: "Automóvil",
    es_simulado: true,
    video_url: "/media/clips/carrera56-calle9.ogv",
    fuente: "Plataforma central CGM Cali y analítica de tráfico (simulada)",
    banda: "critico",
    criterio: "Prioritario: peatón · PET 0,74 s",
    recurrencia_critica: 12,
    periodo: "octubre 2026",
    limitaciones:
      "Datos de demostración generados a partir de agregados reales; no sustituyen la operación de la plataforma.",
    causa_sugerida: { id: 1, nombre: "Semáforo" },
    recomendaciones: [
      {
        id: 11,
        causa_probable_id: 1,
        titulo: "Ajustar el temporizador del semáforo",
        tipo_intervencion: "Ajuste operativo",
        riesgo_que_ataca: "Cruces con poco tiempo para despejar la vía",
        descripcion: "Revisar los tiempos del semáforo y ajustarlos.",
        responsable_tipico: "Secretaría de Movilidad",
        plazo_tipico: "2 semanas",
        prerrequisitos: "Diagnóstico técnico del semáforo",
        requiere_apoyo_externo: false,
      },
      {
        id: 12,
        causa_probable_id: 1,
        titulo: "Instalar semáforo peatonal",
        tipo_intervencion: "Obra",
        riesgo_que_ataca: "Peatones cruzan sin un tiempo propio",
        descripcion: "Instalar una luz propia para el cruce de peatones.",
        responsable_tipico: "Secretaría de Movilidad",
        plazo_tipico: "3 meses",
        prerrequisitos: "Estudio de flujo peatonal",
        requiere_apoyo_externo: true,
      },
    ],
    decisiones: [],
    ejecucion: null,
    ...sobre,
  };
}

const causas = [
  { id: 1, nombre: "Semáforo" },
  { id: 2, nombre: "Señalización" },
  { id: 3, nombre: "Velocidad" },
];

const personas = [
  { id: 1, nombre: "Agente de tránsito (demo)", rol: "ejecucion" },
  { id: 2, nombre: "Funcionaria de decisión (demo)", rol: "decision" },
];

const detalleSinDecision = detalleBase({});
const detalleConHistorial = detalleBase({
  decisiones: [
    {
      id: 100,
      evento_id: 45,
      version: 1,
      estado: "decidida",
      estado_etiqueta: "Decidida",
      recomendacion_id: 11,
      // IN-04: el contrato Decision ahora trae recomendacion_titulo (C-2).
      recomendacion_titulo: "Ajustar el temporizador del semáforo",
      texto_final: null,
      responsable_id: 1,
      registrado_por_id: 2,
      apoyo_externo: null,
      fecha_objetivo: "2026-11-30",
      fecha_registro: "2026-11-20T10:00:00",
    },
    {
      id: 101,
      evento_id: 45,
      version: 2,
      estado: "anulada",
      estado_etiqueta: "Anulada",
      recomendacion_id: 11,
      recomendacion_titulo: "Ajustar el temporizador del semáforo",
      texto_final: null,
      responsable_id: 1,
      registrado_por_id: 2,
      apoyo_externo: null,
      fecha_objetivo: "2026-11-30",
      fecha_registro: "2026-11-21T11:30:00",
    },
  ],
});

type UrlRegistrada = string;

const prioridadTablero = {
  id: 45,
  rank: 1,
  pet_segundos: 0.74,
  banda: "critico",
  interseccion_id: 1,
  actor_principal_id: 5,
  actor_secundario_id: null,
  es_actor_prioritario: true,
  recurrencia_critica: 12,
  fecha_hora: "2026-10-12T17:42:00",
  es_simulado: true,
  video_url: null,
  fuente: "f",
  periodo: "octubre 2026",
  criterio: "c",
  limitaciones: "l",
  estado_decision: null,
  decision_version: null,
  decision_resumen: null,
};

const indicadores = {
  eventos_criticos: 12,
  pet_minimo: 0.74,
  interseccion_mas_critica: { id: 1, nombre: "Carrera 56 - Calle 9", criticos: 12 },
  eventos_con_motociclista: 7,
  franja_critica: { franja: "tarde", rango: "12–18 h" },
};

/**
 * Simula la API completa (tablero + detalle): GET /api/eventos/45
 * (+ ?causa_id), catálogo de causas, personas, y los endpoints del tablero
 * para afirmar la navegación post-registro. Captura los POST de decisiones.
 */
function simularApi(opciones?: {
  detalle?: DetalleEvento;
  estadoDetalle?: number;
  causasEstado?: number;
  /** Fallo del POST de decisiones: "red" (fetch lanza TypeError) o un
   *  rechazo del backend con status + detail operable en español. */
  falloPost?: { status: number; detail: string } | "red";
}) {
  const urls: UrlRegistrada[] = [];
  const posts: Array<{ url: string; cuerpo: unknown }> = [];
  const detalle = opciones?.detalle ?? detalleSinDecision;
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string, opcionesPeticion?: RequestInit) => {
      urls.push(url);
      if (opcionesPeticion?.method === "POST") {
        // POST de cierre (Fase 4): JSON con cerrada_por_id — respuesta 200
        // con la decisión cerrada (contrato de 04-01).
        if (url.endsWith("/cierre")) {
          const cuerpo = JSON.parse(String(opcionesPeticion.body));
          posts.push({ url, cuerpo });
          return {
            ok: true,
            status: 200,
            json: async () => ({
              id: 101,
              evento_id: 45,
              version: 1,
              estado: "cerrada",
              estado_etiqueta: "Cerrada",
              cerrada_por_id: cuerpo.cerrada_por_id,
              cerrada_por_nombre: "Funcionaria de decisión (demo)",
              fecha_cierre: "2026-11-23T10:00:00",
              observaciones_cierre: cuerpo.observaciones ?? null,
            }),
            url,
          };
        }
        // POST de decisiones (201) — C-1 incluido. `falloPost` simula un
        // rechazo del backend (4xx con detail operable) o un fallo de red.
        const cuerpo = JSON.parse(String(opcionesPeticion.body));
        posts.push({ url, cuerpo });
        const fallo = opciones?.falloPost;
        if (fallo === "red") {
          throw new TypeError("Failed to fetch");
        }
        if (fallo) {
          return {
            ok: false,
            status: fallo.status,
            json: async () => ({ detail: fallo.detail }),
            url,
          };
        }
        return {
          ok: true,
          status: 201,
          json: async () => ({
            ...cuerpo,
            id: 200,
            version: 3,
            fecha_registro: "2026-11-22T10:00:00",
          }),
          url,
        };
      }
      // Detalle del evento: cualquier id numérico (99999 → 404 si se pide).
      if (/^\/api\/eventos\/\d+/.test(url)) {
        const es404 = opciones?.estadoDetalle === 404 || !url.startsWith("/api/eventos/45");
        const status = es404 ? 404 : (opciones?.estadoDetalle ?? 200);
        return {
          ok: status < 400,
          status,
          json: async () => (es404 ? { detail: "Evento no encontrado" } : detalle),
          url,
        };
      }
      // Fase 5 (ROLE-01): identidad del SesionProveedor — con sesión de
      // decisión el menú por rol renderiza y las acciones de decisión aparecen.
      if (url.startsWith("/api/auth/me")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            nombre: "Funcionaria de decisión (demo)",
            usuario: "funcionaria.d",
            rol: "decision",
          }),
          url,
        };
      }
      if (url.startsWith("/api/causas")) {
        return {
          ok: (opciones?.causasEstado ?? 200) === 200,
          status: opciones?.causasEstado ?? 200,
          json: async () => causas,
          url,
        };
      }
      if (url.startsWith("/api/personas")) {
        return { ok: true, status: 200, json: async () => personas, url };
      }
      // Tablero (navegación post-registro).
      if (url.startsWith("/api/prioridades")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({ total: 1, offset: 0, limit: 25, prioridades: [prioridadTablero] }),
          url,
        };
      }
      if (url.startsWith("/api/indicadores")) {
        return { ok: true, status: 200, json: async () => indicadores, url };
      }
      if (url.startsWith("/api/periodos")) {
        return {
          ok: true,
          status: 200,
          json: async () => [{ anio: 2026, mes: 10, etiqueta: "octubre 2026" }],
          url,
        };
      }
      if (url.startsWith("/api/intersecciones")) {
        return { ok: true, status: 200, json: async () => [{ id: 1, nombre: "Carrera 56 - Calle 9" }], url };
      }
      if (url.startsWith("/api/actores")) {
        return { ok: true, status: 200, json: async () => [{ id: 5, nombre: "Motocicleta", peso_relativo: 1 }], url };
      }
      return { ok: true, status: 200, json: async () => ({}), url };
    }),
  );
  return { urls, posts };
}

function montar(ruta = "/evento/45") {
  return render(
    <MemoryRouter initialEntries={[ruta]}>
      <App />
    </MemoryRouter>,
  );
}

describe("Entrada al flujo y pantalla del evento (D-01..D-04, VIDEO-01..03)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
  });
  afterEach(() => cleanup());

  test("Test 1: el pie del panel muestra 'Decidir este caso' y navega a /evento/{id} (D-01)", async () => {
    const usuario = userEvent.setup();
    simularApi(); // cubre tablero + detalle
    render(
      <MemoryRouter initialEntries={["/"]}>
        <App />
      </MemoryRouter>,
    );

    // El panel se abre al hacer clic en la fila.
    const fila = await screen.findByRole("row", { name: /Prioridad 1/i });
    await usuario.click(fila);
    const boton = await screen.findByRole("button", { name: "Decidir este caso" });
    expect(boton).toBeInTheDocument();

    await usuario.click(boton);
    // La navegación ocurrió: la pantalla dedicada renderiza el encabezado.
    expect(await screen.findByText("Carrera 56 - Calle 9")).toBeInTheDocument();
    expect(screen.getByText("Tablero / Detalle del evento")).toBeInTheDocument();
  });

  test("Test 2: encabezado con PET titular, pill simulada, metadatos y explicación completa (D-02/D-04)", async () => {
    simularApi();
    montar();

    // PET titular con coma (D-14) y banda.
    expect(await screen.findByText("0,74 s")).toBeInTheDocument();
    expect(screen.getByText("Crítico")).toBeInTheDocument();
    // Pill de honestidad (D-12).
    expect(screen.getByText("DATOS SIMULADOS")).toBeInTheDocument();
    // Metadatos del encabezado bloqueado (UI-SPEC 269/272) — servidos por el backend.
    expect(screen.getByText(/12 de oct de 2026 · 17:42/)).toBeInTheDocument();
    expect(screen.getAllByText(/tarde/i).length).toBeGreaterThan(0);
    expect(screen.getByText(/Motocicleta ↔ Automóvil/)).toBeInTheDocument();
    // Explicación completa repetida (D-04) — la fuente aparece en la
    // explicación y en el aviso al pie del layout.
    expect(screen.getAllByText(/Plataforma central CGM Cali y analítica de tráfico/).length).toBeGreaterThan(0);
    expect(screen.getByText("octubre 2026")).toBeInTheDocument();
    // Ajuste 2 (2026-11-26): rótulo con alcance exacto y valor sin repetirlo.
    expect(
      screen.getByText(/Casi-accidentes críticos de esta intersección en octubre 2026 \(PET < 1 s\)/),
    ).toBeInTheDocument();
    expect(screen.getByText(/12 eventos críticos/)).toBeInTheDocument();
    expect(screen.getByText(/Prioritario: peatón · PET 0,74 s/)).toBeInTheDocument();
  });

  test("Test 3: rótulo largo de demostración con video y aviso sin clip (VIDEO-02, D-07)", async () => {
    simularApi();
    montar();
    expect(
      await screen.findByText("CLIP DE DEMOSTRACIÓN — no corresponde al evento real"),
    ).toBeInTheDocument();
    expect(screen.getByText("Velocidad:")).toBeInTheDocument();

    // Sin clip → aviso en el marco; el flujo sigue.
    simularApi({ detalle: detalleBase({ video_url: null }) });
    cleanup();
    montar();
    expect(await screen.findByText("Video no disponible para este evento")).toBeInTheDocument();
  });

  test("Test 4: velocidad 0,5× aplica playbackRate vía ref (D-03, Pitfall 3)", async () => {
    const usuario = userEvent.setup();
    simularApi();
    montar();
    await screen.findByText("0,74 s");

    // jsdom 31 soporta playbackRate nativamente; el stub de setup.ts cubre
    // play() — superficies distintas (no "arreglar" un lado por el otro).
    const video = document.querySelector("video") as HTMLVideoElement;
    expect(video).not.toBeNull();
    expect(video.playbackRate).toBe(1);

    await usuario.click(screen.getByRole("button", { name: "0,5×" }));
    expect(video.playbackRate).toBe(0.5);
    expect(screen.getByRole("button", { name: "0,5×" })).toHaveAttribute("aria-pressed", "true");
    expect(screen.getByRole("button", { name: "1×" })).toHaveAttribute("aria-pressed", "false");
  });

  test("Test 5: id inválido o inexistente → 'Evento no encontrado' con enlace al tablero (Pitfall 6)", async () => {
    simularApi({ estadoDetalle: 404 });
    montar("/evento/99999");
    expect(await screen.findByText(/Evento no encontrado/)).toBeInTheDocument();
    // Fase 5 (sketch 011): el menú por rol añade "Tablero" en la barra —
    // el enlace del aviso y el del menú comparten nombre: usar getAllByRole.
    const enlacesTablero = screen.getAllByRole("link", { name: /tablero/i });
    expect(enlacesTablero.length).toBeGreaterThanOrEqual(1);

    // Id no numérico: ni siquiera llama a la API.
    const { urls } = simularApi();
    cleanup();
    montar("/evento/abc");
    expect(await screen.findByText(/Evento no encontrado/)).toBeInTheDocument();
    expect(urls.filter((u) => u.startsWith("/api/eventos/")).length).toBe(0);
  });

  test("Test 6: error de carga → Alert con 'Reintentar' y 'Volver al tablero'", async () => {
    const usuario = userEvent.setup();
    simularApi({ estadoDetalle: 500 });
    montar();
    expect(
      await screen.findByText(/No se pudo cargar el evento\. Compruebe su conexión e inténtelo de nuevo\./),
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Reintentar" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Volver al tablero" })).toBeInTheDocument();

    // Reintentar vuelve a llamar a la API (el stub sigue fallando).
    await usuario.click(screen.getByRole("button", { name: "Reintentar" }));
    await screen.findByText(/No se pudo cargar el evento/);
  });
});

describe("Causa probable, recomendaciones y registro (D-05, D-09..D-11, REC-01..03)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
  });
  afterEach(() => cleanup());

  test("Test 7: chips de causa con UN solo marcado; 'Sugerida' se mueve con el resaltado (sketch 006)", async () => {
    const usuario = userEvent.setup();
    const { urls } = simularApi();
    montar();
    await screen.findByText("¿Qué provocó el casi-accidente?");

    const chipSugerido = screen.getByRole("button", { name: /Semáforo/ });
    expect(chipSugerido).toHaveAttribute("aria-pressed", "true");
    expect(screen.getByText("Sugerida")).toBeInTheDocument();

    // Un solo marcado: los demás chips sin aria-pressed.
    expect(screen.getByRole("button", { name: /Señalización/ })).toHaveAttribute("aria-pressed", "false");

    // Marcar otra causa: re-consulta con ?causa_id y el marcado se mueve solo.
    await usuario.click(screen.getByRole("button", { name: /Velocidad/ }));
    await waitFor(() =>
      expect(urls.some((u) => u.includes("/api/eventos/45?causa_id=3"))).toBe(true),
    );
    await waitFor(() => {
      expect(screen.getByRole("button", { name: /Velocidad/ })).toHaveAttribute("aria-pressed", "true");
      expect(screen.getByRole("button", { name: /Semáforo/ })).toHaveAttribute("aria-pressed", "false");
    });
    // Nota de referencia con la segunda variante del copy bloqueado.
    expect(
      screen.getByText(/Marcaste Velocidad\. El sistema había sugerido Semáforo/),
    ).toBeInTheDocument();
  });

  test("Test 8: tarjetas REC-02 completas; 'Elegir esta recomendación' NO prellena (D-10)", async () => {
    const usuario = userEvent.setup();
    simularApi();
    montar();
    await screen.findByText("Ajustar el temporizador del semáforo");
    expect(screen.getAllByText(/Secretaría de Movilidad/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/2 semanas/).length).toBeGreaterThan(0);
    expect(screen.getByText(/Diagnóstico técnico del semáforo/)).toBeInTheDocument();
    expect(
      screen.getByText("Requiere apoyo externo — se registra nombre/cargo/institución al decidir"),
    ).toBeInTheDocument();

    await usuario.click(screen.getAllByRole("button", { name: "Elegir esta recomendación" })[0]);
    // D-10: los campos del formulario siguen vacíos.
    expect((screen.getByLabelText("Responsable de la ejecución") as HTMLInputElement).value).toBe("");
    expect((screen.getByLabelText("Fecha objetivo") as HTMLInputElement).value).toBe("");
    expect((screen.getByLabelText(/Ajustar la recomendación elegida/) as HTMLTextAreaElement).value).toBe("");
    // Hint del plazo típico de la recomendación elegida (referencia).
    expect(screen.getByText("Plazo típico de la recomendación elegida: 2 semanas.")).toBeInTheDocument();
  });

  test("Test 9: causa sin recomendaciones → vacío con invitación al texto libre", async () => {
    simularApi({
      detalle: detalleBase({ recomendaciones: [], causa_sugerida: null }),
    });
    montar();
    expect(
      await screen.findByText("No hay recomendaciones para esta causa en el catálogo."),
    ).toBeInTheDocument();
    expect(screen.getByText(/Escriba una recomendación libre en el campo de abajo\./)).toBeInTheDocument();
  });

  test("Test 10: envío válido → POST 201 → confirmación visible → tablero tras el temporizador (D-05)", async () => {
    const usuario = userEvent.setup();
    const { posts } = simularApi();
    montar();
    await screen.findByText("¿Qué provocó el casi-accidente?");

    await usuario.click(screen.getAllByRole("button", { name: "Elegir esta recomendación" })[0]);
    await usuario.selectOptions(screen.getByLabelText("Responsable de la ejecución"), "Agente de tránsito (demo)");
    await usuario.selectOptions(screen.getByLabelText("Decisión registrada por"), "Funcionaria de decisión (demo)");
    await usuario.click(screen.getByRole("button", { name: "Registrar decisión" }));

    // Confirmación visible DE INMEDIATO (antes del temporizador).
    expect(await screen.findByText("Decisión registrada ✓")).toBeInTheDocument();
    // Y la navegación aún NO ocurrió (temporizador ~1,5 s).
    expect(screen.getByText("¿Qué provocó el casi-accidente?")).toBeInTheDocument();

    // Tras el temporizador, regreso automático al tablero (D-05): la fila
    // del tablero vuelve a renderizar (el botón "Decidir este caso" solo
    // existe con el panel abierto).
    await waitFor(
      () => expect(screen.getByRole("row", { name: /Prioridad 1/i })).toBeTruthy(),
      { timeout: 3000 },
    );
    // El POST viajó con el cuerpo de D-06 — enmienda D-05 (Fase 4): nace
    // "en_curso" y JAMÁS "decidida" (el backend de 04-01 responde 422).
    expect(posts).toHaveLength(1);
    expect(posts[0].cuerpo).toMatchObject({
      estado: "en_curso",
      responsable_id: 1,
      registrado_por_id: 2,
    });
  }, 10000);

  test("Test 11: doble clic dispara UN solo POST (Pitfall 5)", async () => {
    const usuario = userEvent.setup();
    const { posts } = simularApi();
    montar();
    await screen.findByText("¿Qué provocó el casi-accidente?");
    await usuario.click(screen.getAllByRole("button", { name: "Elegir esta recomendación" })[0]);
    await usuario.selectOptions(screen.getByLabelText("Responsable de la ejecución"), "Agente de tránsito (demo)");
    await usuario.selectOptions(screen.getByLabelText("Decisión registrada por"), "Funcionaria de decisión (demo)");

    const boton = screen.getByRole("button", { name: "Registrar decisión" });
    await usuario.click(boton);
    await screen.findByText("Decisión registrada ✓");
    expect(boton).toBeDisabled();
    await usuario.click(boton).catch(() => undefined); // deshabilitado: no envía
    expect(posts).toHaveLength(1);
  });

  // Depuración UAT fase 03 (test 1): el catch enmascaraba el detail del
  // backend detrás del mensaje de conexión — el fallo real quedaba sin
  // diagnosticar. El detail operable (ya en español) debe verse tal cual.
  test("Test 11b: fallo 422 del backend muestra el detail operable, no el mensaje de conexión", async () => {
    const usuario = userEvent.setup();
    simularApi({
      falloPost: {
        status: 422,
        detail: "El responsable de ejecución no existe en el catálogo de personas.",
      },
    });
    montar();
    await screen.findByText("¿Qué provocó el casi-accidente?");
    await usuario.click(screen.getAllByRole("button", { name: "Elegir esta recomendación" })[0]);
    await usuario.selectOptions(screen.getByLabelText("Responsable de la ejecución"), "Agente de tránsito (demo)");
    await usuario.click(screen.getByRole("button", { name: "Registrar decisión" }));

    expect(
      await screen.findByText(/El responsable de ejecución no existe en el catálogo/),
    ).toBeInTheDocument();
    expect(screen.queryByText(/Compruebe su conexión/)).not.toBeInTheDocument();
  });

  test("Test 11c: fallo de red (sin backend) conserva el mensaje de conexión", async () => {
    const usuario = userEvent.setup();
    simularApi({ falloPost: "red" });
    montar();
    await screen.findByText("¿Qué provocó el casi-accidente?");
    await usuario.click(screen.getAllByRole("button", { name: "Elegir esta recomendación" })[0]);
    await usuario.selectOptions(screen.getByLabelText("Responsable de la ejecución"), "Agente de tránsito (demo)");
    await usuario.click(screen.getByRole("button", { name: "Registrar decisión" }));

    expect(
      await screen.findByText(/No se pudo registrar la decisión\. Compruebe su conexión/),
    ).toBeInTheDocument();
  });
});

describe("Historial y anulación (D-07/D-08, contrato C-1)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
  });
  afterEach(() => cleanup());

  test("Test 12: vigente + historial v1/v2 con nota de vigente (D-07)", async () => {
    simularApi({ detalle: detalleConHistorial });
    montar();
    expect(await screen.findByText("Historial de decisiones de este evento")).toBeInTheDocument();
    expect(screen.getByText(/v1 —/)).toBeInTheDocument();
    expect(screen.getByText(/v2 —/)).toBeInTheDocument();
    expect(screen.getByText("La decisión vigente es la última versión.")).toBeInTheDocument();
    // Pill de estado servida por el backend (D-08).
    expect(screen.getAllByText(/Anulada/).length).toBeGreaterThan(0);
  });

  test("Test 13: anular hace POST con cuerpo EXACTAMENTE {estado:'anulada'} (C-1) y regresa al tablero", async () => {
    const usuario = userEvent.setup();
    const { posts } = simularApi({
      detalle: detalleBase({ decisiones: detalleConHistorial.decisiones.slice(0, 1) }),
    });
    montar();
    await screen.findByText("Historial de decisiones de este evento");

    await usuario.click(screen.getByRole("button", { name: "Anular decisión" }));
    // Confirmación danger con el copy bloqueado.
    expect(screen.getByText(/¿Anular la decisión de este caso\?/)).toBeInTheDocument();
    await usuario.click(screen.getByRole("button", { name: /^Anular$/ }));

    await screen.findByText("Decisión registrada ✓");
    expect(posts).toHaveLength(1);
    expect(Object.keys(posts[0].cuerpo as object).sort()).toEqual(["estado"]);
    expect((posts[0].cuerpo as { estado: string }).estado).toBe("anulada");

    // Regreso automático al tablero tras el temporizador (la fila vuelve).
    await waitFor(
      () => expect(screen.getByRole("row", { name: /Prioridad 1/i })).toBeTruthy(),
      { timeout: 3000 },
    );
  }, 10000);

  test("Test 14: sin decisiones no hay bloque de historial", async () => {
    simularApi({ detalle: detalleSinDecision });
    montar();
    await screen.findByText("¿Qué provocó el casi-accidente?");
    expect(screen.queryByText("Historial de decisiones de este evento")).not.toBeInTheDocument();
  });

  test("Test 15: error del catálogo de causas → Alert con Reintentar y Volver al tablero", async () => {
    simularApi({ causasEstado: 500 });
    montar();
    expect(
      await screen.findByText(
        /No se pudo cargar el catálogo de recomendaciones\. Compruebe su conexión e inténtelo de nuevo\./,
      ),
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Reintentar" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Volver al tablero" })).toBeInTheDocument();
  });
});


describe("Fase 4: evidencia y cierre del caso (D-05..D-08, EXEC-02)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
  });
  afterEach(() => cleanup());

  const ejecucionDemo = {
    id: 300,
    decision_id: 101,
    nota: "Se instal\u00f3 reductor de velocidad y se pint\u00f3 la ceja de and\u00e9n.",
    fecha_real: "2026-11-20",
    proxima_revision: "2026-12-18",
    responsable_id: 1,
    responsable_nombre: "Agente de tr\u00e1nsito (demo)",
    evidencias: [
      {
        id: 1,
        ruta: "evidencias/demo.png",
        url_servida: "/media/evidencias/demo.png",
        tipo: "foto" as const,
        nombre_original: "demo.png",
      },
    ],
  };

  function detalleEnSeguimiento() {
    return detalleBase({
      ejecucion: ejecucionDemo,
      decisiones: [
        {
          id: 101,
          evento_id: 45,
          version: 1,
          estado: "seguimiento" as const,
          estado_etiqueta: "Seguimiento",
          recomendacion_id: 11,
          recomendacion_titulo: "Ajustar el temporizador del sem\u00e1foro",
          texto_final: null,
          responsable_id: 1,
          registrado_por_id: 2,
          apoyo_externo: null,
          fecha_objetivo: "2026-11-30",
          fecha_registro: "2026-11-20T10:00:00",
        },
      ],
    });
  }

  test("Test A: caso en seguimiento muestra bloque de evidencia y las 2 acciones del decisor", async () => {
    simularApi({ detalle: detalleEnSeguimiento() });
    montar();

    const bloque = await screen.findByTestId("bloque-evidencia");
    expect(bloque.textContent).toContain("Se instal\u00f3 reductor de velocidad");
    expect(bloque.textContent).toContain("Agente de tr\u00e1nsito (demo)");
    // Foto servida por el backend (URL /media/evidencias/...).
    expect(screen.getByAltText(/Evidencia de la intervenci\u00f3n/)).toHaveAttribute(
      "src",
      "/media/evidencias/demo.png",
    );
    expect(screen.getByRole("button", { name: "Cerrar caso" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Requiere nueva intervenci\u00f3n" })).toBeInTheDocument();
  });

  test("Test B: cerrar caso exige quien valida (D-06) y deja el caso Cerrada con confirmaci\u00f3n", { timeout: 15000 }, async () => {
    const usuario = userEvent.setup();
    const { posts } = simularApi({ detalle: detalleEnSeguimiento() });
    montar();
    await screen.findByTestId("acciones-decisor");

    await usuario.click(screen.getByRole("button", { name: "Cerrar caso" }));
    // D-06/D-08: quien valida del cat\u00e1logo de decisores (identidad separada
    // del ejecutor) + observaciones opcionales.
    await usuario.type(screen.getByLabelText(/Cierra \(quien valida\)/), "Funcionaria de decisi\u00f3n (demo)");
    await usuario.type(screen.getByLabelText(/Observaciones/), "La intervenci\u00f3n atac\u00f3 la causa.");
    await usuario.click(await screen.findByRole("button", { name: "Cerrar" }));

    await waitFor(() => expect(posts.length).toBeGreaterThanOrEqual(1), { timeout: 4000 });
    const envio = posts.find((p) => p.url.endsWith("/cierre"));
    expect(envio).toBeDefined();
    expect(envio?.url).toBe("/api/decisiones/101/cierre");
    expect(envio?.cuerpo).toEqual({
      cerrada_por_id: 2,
      observaciones: "La intervenci\u00f3n atac\u00f3 la causa.",
    });
    // Confirmaci\u00f3n visible tras el cierre.
    expect(await screen.findByText("Caso cerrado \u2713")).toBeInTheDocument();
  });
  test("Test C: el stub del POST de decisi\u00f3n afirma estado en_curso y JAM\u00c1S decidida (hallazgo HIGH)", async () => {
    const usuario = userEvent.setup();
    const { posts } = simularApi();
    montar();
    await screen.findByText("\u00bfQu\u00e9 provoc\u00f3 el casi-accidente?");
    await usuario.click(screen.getAllByRole("button", { name: "Elegir esta recomendaci\u00f3n" })[0]);
    await usuario.selectOptions(screen.getByLabelText("Responsable de la ejecuci\u00f3n"), "Agente de tr\u00e1nsito (demo)");
    await usuario.selectOptions(screen.getByLabelText("Decisi\u00f3n registrada por"), "Funcionaria de decisi\u00f3n (demo)");
    await usuario.click(screen.getByRole("button", { name: "Registrar decisi\u00f3n" }));

    await screen.findByText("Decisi\u00f3n registrada \u2713");
    expect(posts).toHaveLength(1);
    const cuerpo = posts[0].cuerpo as Record<string, unknown>;
    expect(cuerpo.estado).toBe("en_curso");
    expect(cuerpo.estado).not.toBe("decidida");
  });

  test("Test D: chip del tablero con el enum completo \u2014 texto + punto, nunca solo color", async () => {
    simularApi({
      detalle: detalleBase({
        decisiones: [
          {
            id: 102,
            evento_id: 45,
            version: 1,
            estado: "en_curso" as const,
            estado_etiqueta: "En curso",
            recomendacion_id: 11,
            recomendacion_titulo: "Ajustar el temporizador del sem\u00e1foro",
            texto_final: null,
            responsable_id: 1,
            registrado_por_id: 2,
            apoyo_externo: null,
            fecha_objetivo: "2026-11-30",
            fecha_registro: "2026-11-20T10:00:00",
          },
        ],
      }),
    });
    montar();

    // La pill de la vigente muestra el texto servido (En curso) \u2014 el punto
    // viene del CSS ::before (nunca solo color: el texto va siempre).
    await screen.findByText("Historial de decisiones de este evento");
    expect(screen.getAllByText("En curso").length).toBeGreaterThan(0);
  });
});
