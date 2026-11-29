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

/** WR-01 de 05-REVIEW: el 204 real de FastAPI (≥ 0.163) viaja SIN cuerpo —
 * el objeto NO trae `json`, igual que el Response del navegador. */
function respuesta204(): { ok: boolean; status: number } {
  return { ok: true, status: 204 };
}

/**
 * Simula la API: GET estado y las tres operaciones del ciclo de ingesta.
 * `estadoActual` cambia con las llamadas, como el backend real.
 */
function simularApi(opciones?: {
  errorEn?: string;
  estado?: number;
  iniciaCon?: typeof estadoVacio;
  /** G-04-2: formato del detail del 422 de bandas — "array" (real de
   * FastAPI, por defecto) o "string" (patrón 409/500 del helper). */
  detalleBandas?: "array" | "string";
}) {
  let estado = { ...(opciones?.iniciaCon ?? estadoVacio) };
  const llamadas: string[] = [];

  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string, init?: { method?: string; body?: unknown }) => {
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
      // COMP-03 (Fase 4): umbrales de bandas — GET inicial y PUT con la
      // validación server-side 0 < crítico < alto (422 operable).
      if (url === "/api/parametros/bandas" && metodo === "GET") {
        return respuestaJson({ critico_max: 1, alto_max: 3 });
      }
      // Fase 5 (D-04): la sección "Usuarios y roles" consulta el listado al
      // montar — el stub devuelve dos filas de muestra.
      if (url === "/api/admin/usuarios" && metodo === "GET") {
        return respuestaJson([
          {
            id: 1,
            persona_id: 1,
            nombre: "Administrador del sistema",
            usuario: "admin",
            rol: "administracion",
            activo: true,
            ultimo_ingreso: "2026-11-27T10:00:00",
          },
          {
            id: 2,
            persona_id: 2,
            nombre: "Agente de tránsito Uno",
            usuario: "operador.c",
            rol: "operacion",
            activo: false,
            ultimo_ingreso: null,
          },
        ]);
      }
      // Fase 5 (D-04/D-13): CRUD del catálogo de recomendaciones/causas.
      if (url === "/api/causas" && metodo === "GET") {
        return respuestaJson([
          { id: 1, nombre: "Distancia entre vehículos corta" },
          { id: 2, nombre: "Cruce peatonal repentino" },
        ]);
      }
      if (url === "/api/admin/catalogo/recomendaciones" && metodo === "GET") {
        return respuestaJson([
          {
            id: 10,
            causa_probable_id: 1,
            causa_nombre: "Distancia entre vehículos corta",
            titulo: "Ampliar el tiempo de cruce peatonal",
            tipo_intervencion: "Señalización",
            riesgo_que_ataca: "Cruces precipitados",
            descripcion: "Aumentar el tiempo del semáforo peatonal.",
            responsable_tipico: "Secretaría de Movilidad",
            plazo_tipico: "Corto plazo",
            prerrequisitos: "Estudio de tiempos",
            requiere_apoyo_externo: false,
          },
        ]);
      }
      if (url.startsWith("/api/admin/catalogo/") && metodo === "POST") {
        if (url.endsWith("/causas")) {
          return respuestaJson({ id: 3, nombre: "Nueva causa" }, 201);
        }
        return respuestaJson(
          {
            id: 11,
            causa_probable_id: 1,
            causa_nombre: "Distancia entre vehículos corta",
            titulo: "Nueva recomendación",
            tipo_intervencion: "",
            riesgo_que_ataca: "",
            descripcion: "",
            responsable_tipico: "",
            plazo_tipico: "",
            prerrequisitos: "",
            requiere_apoyo_externo: false,
          },
          201,
        );
      }
      if (url.startsWith("/api/admin/catalogo/") && metodo === "DELETE") {
        if (url.includes("/causas/")) {
          return respuestaJson(
            { detail: "No se puede eliminar la causa: tiene recomendaciones asociadas." },
            409,
          );
        }
        // WR-01 de 05-REVIEW: 204 SIN cuerpo (sin `json`) — ejercita el
        // contrato real del borrado que antes se interpretaba como error.
        return respuesta204();
      }
      if (url === "/api/parametros/bandas" && metodo === "PUT") {
        const cuerpo = JSON.parse(String(init?.body)) as { critico_max: number; alto_max: number };
        if (cuerpo.critico_max <= 0 || cuerpo.alto_max <= cuerpo.critico_max) {
          const mensaje = "El umbral alto debe ser mayor que el crítico (0 < crítico < alto).";
          // G-04-2: el formato REAL de FastAPI para 422 es detail como ARRAY
          // de objetos de validación (el .msg es el texto del assert del
          // backend); U4 ejercita el detail string del patrón 409/500.
          const detail = opciones?.detalleBandas === "string" ? mensaje : [{ msg: mensaje }];
          return respuestaJson({ detail }, 422);
        }
        return respuestaJson(cuerpo);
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


describe("Bandas de severidad (PET) � COMP-03 (Fase 4, D-16/D-17/D-18)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
  });

  test("Test U1: carga los valores vigentes y formatea las etiquetas con coma decimal", async () => {
    simularApi({ iniciaCon: estadoCargado });
    montar();

    const card = await screen.findByTestId("card-umbrales");
    // Etiquetas con los valores del GET (1/3) formateados con coma.
    expect(card.textContent).toContain("Cr\u00edtico: menos de 1,00 s");
    expect(card.textContent).toContain("Alto: de 1,00 a 3,00 s");
    expect(card.textContent).toContain("Moderado: 3,00 s o m\u00e1s");
    // Notas bloqueadas: D-18 (congelaci\u00f3n + rec\u00e1lculo) y tope 5 s POR VALIDAR.
    expect(screen.getByTestId("nota-congelacion").textContent).toContain("conservan su banda original");
    expect(screen.getByTestId("nota-congelacion").textContent).toContain("misma vara");
    expect(screen.getByTestId("nota-tope").textContent).toContain("por validar");
  });

  test("Test U2: guardar hace PUT con los valores editados y muestra 'Umbrales guardados \u2713'", async () => {
    const usuario = userEvent.setup();
    simularApi({ iniciaCon: estadoCargado });
    montar();

    const critico = await screen.findByLabelText(/Cr\u00edtico: menos de/);
    await usuario.clear(critico);
    await usuario.type(critico, "1.2");
    const alto = screen.getByLabelText(/Alto: de/);
    await usuario.clear(alto);
    await usuario.type(alto, "3.5");

    await usuario.click(screen.getByRole("button", { name: "Guardar umbrales" }));

    expect(await screen.findByTestId("exito-umbrales")).toHaveTextContent("Umbrales guardados \u2713");
    // La etiqueta del campo cr\u00edtico se reformatea con el valor guardado.
    expect(screen.getByText(/Cr\u00edtico: menos de 1,20 s/)).toBeInTheDocument();
  });

  test("Test U3: PUT rechazado (0 < X < Y) muestra el mensaje operable SIN perder los valores escritos", async () => {
    const usuario = userEvent.setup();
    simularApi({ iniciaCon: estadoCargado });
    montar();

    const critico = await screen.findByLabelText(/Cr\u00edtico: menos de/);
    await usuario.clear(critico);
    await usuario.type(critico, "5");
    const alto = screen.getByLabelText(/Alto: de/);
    await usuario.clear(alto);
    await usuario.type(alto, "3");

    await usuario.click(screen.getByRole("button", { name: "Guardar umbrales" }));

    expect(await screen.findByTestId("error-umbrales")).toHaveTextContent(
      "El umbral alto debe ser mayor que el cr\u00edtico (0 < cr\u00edtico < alto).",
    );
    // Los valores escritos permanecen en los campos (la sección no se
    // desmonta): con el borrador de texto (WR-03) el campo muestra
    // EXACTAMENTE lo tecleado — "5" en crítico (≠ el valor del GET) y "3"
    // en alto tal como lo escribió la usuaria (coincide con el GET por el
    // caso de prueba, no por reversión).
    expect((screen.getByLabelText(/Crítico: menos de/) as HTMLInputElement).value).toBe("5");
    expect((screen.getByLabelText(/Alto: de/) as HTMLInputElement).value).toBe("3");
  });

  test("Test U4: un 422 con detail STRING sigue mostrándose textual — la normalización del array no degradó los errores string", async () => {
    const usuario = userEvent.setup();
    simularApi({ iniciaCon: estadoCargado, detalleBandas: "string" });
    montar();

    const critico = await screen.findByLabelText(/Cr\u00edtico: menos de/);
    await usuario.clear(critico);
    await usuario.type(critico, "5");
    const alto = screen.getByLabelText(/Alto: de/);
    await usuario.clear(alto);
    await usuario.type(alto, "3");

    await usuario.click(screen.getByRole("button", { name: "Guardar umbrales" }));

    expect(await screen.findByTestId("error-umbrales")).toHaveTextContent(
      "El umbral alto debe ser mayor que el cr\u00edtico (0 < cr\u00edtico < alto).",
    );
  });
});

describe("Usuarios y roles (Fase 5, D-04/D-05/D-08 — sketch 012)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
  });

  test("Test V1: la tabla lista usuarios con nombre, cuenta, rol y estado", async () => {
    simularApi({ iniciaCon: estadoCargado });
    montar();

    const filaAdmin = await screen.findByTestId("fila-usuario-admin");
    expect(filaAdmin.textContent).toContain("Administrador del sistema");
    expect(filaAdmin.textContent).toContain("admin");
    expect(filaAdmin.textContent).toContain("Administración");
    expect(filaAdmin.textContent).toContain("Activo");
    // Último ingreso servido con formato es-CO de formatoFechaHora.
    expect(filaAdmin.textContent).toContain("27 de nov de 2026 · 10:00");
  });

  test("Test V2: el inactivo se ve tachado/gris con acción Reactivar (D-05)", async () => {
    simularApi({ iniciaCon: estadoCargado });
    montar();

    const filaInactiva = await screen.findByTestId("fila-usuario-operador.c");
    expect(filaInactiva.textContent).toContain("Inactivo");
    expect(screen.getByTestId("boton-reactivar-operador.c")).toBeInTheDocument();
    expect(screen.queryByTestId("boton-desactivar-operador.c")).not.toBeInTheDocument();
  });

  test("Test V3: Nuevo usuario abre el modal de alta con radios de rol (D-08)", async () => {
    const usuario = userEvent.setup();
    simularApi({ iniciaCon: estadoCargado });
    montar();

    await usuario.click(await screen.findByTestId("boton-nuevo-usuario"));
    // El modal de alta se identifica por sus CAMPOS (el dump del DOM se
    // trunca antes del diálogo — body con class modal-open ya lo delata).
    expect(await screen.findByLabelText("Nombre")).toBeInTheDocument();
    expect(screen.getByLabelText("Contraseña")).toBeInTheDocument();
    // Radios reales agrupados con nombre "rol".
    const radios = screen.getAllByRole("radio");
    expect(radios).toHaveLength(4);
    for (const radio of radios) expect(radio).toHaveAttribute("name", "rol");
  });

  test("Test V4: desactivar pide confirmación con el copy bloqueado y llama a la API (D-05)", async () => {
    const usuario = userEvent.setup();
    const api = simularApi({ iniciaCon: estadoCargado });
    montar();

    await usuario.click(await screen.findByTestId("boton-desactivar-admin"));
    const dialogo = await screen.findByRole("dialog");
    expect(dialogo.textContent).toContain("¿Desactivar a Administrador del sistema?");
    expect(dialogo.textContent).toContain("su historial de decisiones y ejecuciones se conserva");
    await usuario.click(screen.getByRole("button", { name: /sí, desactivar/i }));
    await waitFor(() => {
      expect(api.llamadas.some((l) => l.includes("/desactivar"))).toBe(true);
    });
  });
});

describe("Sección Catálogo de recomendaciones (Fase 5, D-04/D-13 — sketch 012)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
  });

  test("Test C1: la tarjeta 📋 abre la sección con tabla densa y filtro por causa", async () => {
    const usuario = userEvent.setup();
    simularApi({ iniciaCon: estadoCargado });
    montar();

    await usuario.click(await screen.findByRole("button", { name: "Administrar catálogo" }));
    // La sección reemplaza el landing: tabla + filtro + botón de regreso.
    expect(await screen.findByTestId("seccion-catalogo")).toBeInTheDocument();
    expect(await screen.findByTestId("tabla-catalogo")).toBeInTheDocument();
    expect(screen.getByTestId("filtro-causa")).toBeInTheDocument();
    expect(screen.getByTestId("boton-regreso-catalogo")).toBeInTheDocument();
    // La fila sembrada por el stub con su causa como tag.
    expect(screen.getByTestId("tabla-catalogo").textContent).toContain(
      "Ampliar el tiempo de cruce peatonal",
    );
    expect(screen.getByTestId("tabla-catalogo").textContent).toContain(
      "Distancia entre vehículos corta",
    );
    // Bloque compacto de causas con chips.
    expect(screen.getByTestId("seccion-causas")).toBeInTheDocument();
  });

  test("Test C2: eliminar una recomendación pide confirmación y llama a la API", async () => {
    const usuario = userEvent.setup();
    const api = simularApi({ iniciaCon: estadoCargado });
    montar();

    await usuario.click(await screen.findByRole("button", { name: "Administrar catálogo" }));
    await usuario.click(await screen.findByTestId("boton-eliminar-recomendacion-10"));
    const dialogo = await screen.findByRole("dialog");
    expect(dialogo.textContent).toContain("¿Eliminar la recomendación");
    await usuario.click(screen.getByRole("button", { name: /sí, eliminar/i }));
    await waitFor(() => {
      expect(
        api.llamadas.some((l) => l.includes("DELETE") && l.includes("/recomendaciones/10")),
      ).toBe(true);
    });
    // WR-01 de 05-REVIEW: el 204 sin cuerpo ya no se interpreta como error —
    // éxito en español y el catálogo se recarga (GET tras el DELETE).
    expect(await screen.findByTestId("exito-catalogo")).toHaveTextContent(
      "Recomendación eliminada.",
    );
    const indiceDelete = api.llamadas.findIndex(
      (l) => l.includes("DELETE") && l.includes("/recomendaciones/10"),
    );
    expect(api.llamadas.slice(indiceDelete + 1)).toContain(
      "GET /api/admin/catalogo/recomendaciones",
    );
  });

  test("Test C3: eliminar una causa en uso muestra el 409 del backend en español", async () => {
    const usuario = userEvent.setup();
    simularApi({ iniciaCon: estadoCargado });
    montar();

    await usuario.click(await screen.findByRole("button", { name: "Administrar catálogo" }));
    await usuario.click(await screen.findByLabelText("Eliminar causa Distancia entre vehículos corta"));
    const dialogo = await screen.findByRole("dialog");
    expect(dialogo.textContent).toContain("¿Eliminar la causa");
    await usuario.click(screen.getByRole("button", { name: /sí, eliminar/i }));
    // El 409 del guard de referencias llega como alerta operable.
    expect(await screen.findByTestId("error-catalogo")).toBeInTheDocument();
    expect(screen.getByTestId("error-catalogo").textContent).toContain(
      "No se puede eliminar la causa: tiene recomendaciones asociadas.",
    );
  });

  test("Test C4: regreso al panel del administrador", async () => {
    const usuario = userEvent.setup();
    simularApi({ iniciaCon: estadoCargado });
    montar();

    await usuario.click(await screen.findByRole("button", { name: "Administrar catálogo" }));
    expect(await screen.findByTestId("seccion-catalogo")).toBeInTheDocument();
    await usuario.click(screen.getByTestId("boton-regreso-catalogo"));
    // El landing vuelve: tarjetas de ingesta y usuarios.
    expect(screen.getByRole("button", { name: "Administrar catálogo" })).toBeInTheDocument();
    expect(screen.getByText("Usuarios y roles")).toBeInTheDocument();
  });
});
