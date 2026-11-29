/**
 * Pruebas de la tarjeta enfocada de registro de ejecución (Fase 4, sketch
 * 008; D-01..D-04, D-11; EXEC-01). Patrón de Evento.test.tsx: fetch global
 * simulado + MemoryRouter. El POST se afirma como FormData SIN header
 * Content-Type; archivos de prueba con new File.
 */
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import type { DetalleEvento, SeguimientoLista } from "../api/cliente";
import App from "../App";

function detalleBase(): DetalleEvento {
  return {
    id: 46,
    interseccion_id: 1,
    interseccion_nombre: "Calle 9 - Carrera 50",
    fecha_hora: "2026-10-13T08:15:00",
    franja: "manana",
    pet_segundos: 1.2,
    actor_principal_id: 5,
    actor_principal_nombre: "Motocicleta",
    actor_secundario_id: null,
    actor_secundario_nombre: null,
    es_simulado: true,
    video_url: null,
    fuente: "Plataforma central CGM Cali y analítica de tráfico (simulada)",
    banda: "alto",
    criterio: "Prioritario: peatón · PET 1,20 s",
    recurrencia_critica: 3,
    periodo: "octubre 2026",
    limitaciones: "Datos de demostración.",
    causa_sugerida: { id: 1, nombre: "Semáforo" },
    recomendaciones: [],
    decisiones: [
      {
        id: 51,
        evento_id: 46,
        version: 1,
        estado: "en_curso",
        estado_etiqueta: "En curso",
        recomendacion_id: 11,
        recomendacion_titulo: "Ajustar el temporizador del semáforo",
        texto_final: null,
        responsable_id: 1,
        registrado_por_id: 2,
        apoyo_externo: null,
        fecha_objetivo: "2026-11-01",
        fecha_registro: "2026-11-20T10:00:00",
      },
    ],
    ejecucion: null,
  };
}

const seguimiento: SeguimientoLista = {
  total: 1,
  offset: 0,
  limit: 25,
  conteos: { en_curso: 1, seguimiento: 0, vencidos: 0, cerrados: 0 },
  filas: [
    {
      decision_id: 51,
      evento_id: 46,
      version: 1,
      estado: "en_curso",
      estado_etiqueta: "En curso",
      interseccion_id: 1,
      interseccion_nombre: "Calle 9 - Carrera 50",
      recomendacion_titulo: "Ajustar el temporizador del semáforo",
      pet_segundos: 1.2,
      responsable_id: 1,
      responsable_nombre: "Agente de tránsito (demo)",
      fecha_objetivo: "2026-11-01",
      proxima_revision: null,
      fecha_real_ejecucion: null,
      es_vencida: false,
      dias_vencido: null,
    },
  ],
};

const personas = [
  { id: 1, nombre: "Agente de tránsito (demo)", rol: "ejecucion" },
  { id: 2, nombre: "Funcionaria de decisión (demo)", rol: "decision" },
];

function simularApi(opciones?: { falloPost?: boolean }) {
  const urls: string[] = [];
  const posts: Array<{ url: string; contentType: string | null; cuerpo: FormData | null }> = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string, opcionesPeticion?: RequestInit) => {
      urls.push(url);
      if (opcionesPeticion?.method === "POST" && url.endsWith("/ejecucion")) {
        posts.push({
          url,
          contentType:
            opcionesPeticion.headers instanceof Headers
              ? opcionesPeticion.headers.get("Content-Type")
              : ((opcionesPeticion.headers as Record<string, string> | undefined)?.["Content-Type"] ?? null),
          cuerpo: opcionesPeticion.body instanceof FormData ? opcionesPeticion.body : null,
        });
        if (opciones?.falloPost) {
          return { ok: false, status: 500, json: async () => ({ detail: "Error" }), url };
        }
        return {
          ok: true,
          status: 201,
          json: async () => ({ id: 300, decision_id: 51, estado: "seguimiento" }),
          url,
        };
      }
      if (/^\/api\/eventos\/\d+/.test(url)) {
        return { ok: true, status: 200, json: async () => detalleBase(), url };
      }
      // Fase 5 (ROLE-01): identidad del SesionProveedor — con sesión de
      // operación la ruta /ejecucion/:id es accesible (matriz de roles).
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
      if (url.startsWith("/api/seguimiento")) {
        return { ok: true, status: 200, json: async () => seguimiento, url };
      }
      if (url.startsWith("/api/personas")) {
        return { ok: true, status: 200, json: async () => personas, url };
      }
      return { ok: true, status: 200, json: async () => ({}), url };
    }),
  );
  return { urls, posts };
}

function montar(ruta = "/ejecucion/51") {
  return render(
    <MemoryRouter initialEntries={[ruta]}>
      <App />
    </MemoryRouter>,
  );
}

const foto = () => new File([new Uint8Array([0x89, 0x50, 0x4e, 0x47])], "foto.png", { type: "image/png" });

async function elegirFoto(usuario: ReturnType<typeof userEvent.setup>) {
  const input = document.querySelector('input[type="file"]') as HTMLInputElement;
  await usuario.upload(input, foto());
}

describe("Registro de ejecución (sketch 008, EXEC-01)", () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
    localStorage.clear();
  });
  afterEach(() => cleanup());

  test("Test 1: tarjeta con encabezado, dropzone y los 4 campos (D-01..D-04, D-11)", async () => {
    simularApi();
    montar();

    expect(await screen.findByRole("heading", { name: "Registrar ejecución" })).toBeInTheDocument();
    expect(screen.getByText(/Calle 9 - Carrera 50 · Ajustar el temporizador del semáforo · v1/)).toBeInTheDocument();
    expect(screen.getByText(/Arrastra aquí las fotos de la intervención/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Nota de ejecución \*/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Fecha real de ejecución \*/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Próxima revisión/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Responsable de ejecución/)).toBeInTheDocument();
    // D-04: responsable PRELLENADO con el de la decisión.
    expect(screen.getByLabelText(/Responsable de ejecución/)).toHaveValue("Agente de tránsito (demo)");
    // Pill de vista previa + botón primario teal.
    expect(screen.getByText("● Seguimiento al registrar")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Registrar ejecución" })).toBeInTheDocument();
  });

  test("Test 2: envío bloqueado sin foto/nota/fecha con los 3 mensajes bajo el campo", async () => {
    const usuario = userEvent.setup();
    simularApi();
    montar();
    await screen.findByRole("heading", { name: "Registrar ejecución" });

    await usuario.click(screen.getByRole("button", { name: "Registrar ejecución" }));

    expect(await screen.findByText("Adjunte al menos una fotografía de la intervención.")).toBeInTheDocument();
    expect(screen.getByText("Escriba la nota de ejecución: explique qué se hizo.")).toBeInTheDocument();
    expect(screen.getByText("Indique la fecha real de ejecución.")).toBeInTheDocument();
  });

  test("Test 3: POST como FormData SIN Content-Type y con los archivos (EXEC-01)", async () => {
    const usuario = userEvent.setup();
    const { posts } = simularApi();
    montar();
    await screen.findByRole("heading", { name: "Registrar ejecución" });

    await elegirFoto(usuario);
    await usuario.type(screen.getByLabelText(/Nota de ejecución \*/), "Se pintó la ceja de andén.");
    await usuario.type(screen.getByLabelText(/Fecha real de ejecución \*/), "2026-11-20");
    // D-11: la próxima revisión se sugiere sola a +28 días.
    expect(screen.getByLabelText(/Próxima revisión/)).toHaveValue("2026-12-18");

    await usuario.click(screen.getByRole("button", { name: "Registrar ejecución" }));

    await waitFor(() => expect(posts.length).toBe(1));
    const envio = posts[0];
    expect(envio.contentType).toBeNull(); // NUNCA Content-Type manual (boundary del navegador)
    expect(envio.cuerpo).toBeInstanceOf(FormData);
    const cuerpo = envio.cuerpo as FormData;
    expect(cuerpo.getAll("fotos")).toHaveLength(1);
    expect(cuerpo.get("nota")).toBe("Se pintó la ceja de andén.");
    expect(cuerpo.get("fecha_real")).toBe("2026-11-20");
    expect(cuerpo.get("proxima_revision")).toBe("2026-12-18");
    expect(cuerpo.get("responsable_id")).toBe("1");

    // Éxito: el bloque con el copy bloqueado PERMANECE visible (G-04-1 —
    // sin auto-navegación) y ofrece el botón "Volver al seguimiento".
    expect(await screen.findByText(/El caso pasó a ● Seguimiento/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Volver al seguimiento" })).toBeInTheDocument();
  });

  test("Test 4 (WR-03/Pitfall 8): el fallo del POST NO desmonta el formulario — nota y chips se conservan", async () => {
    const usuario = userEvent.setup();
    simularApi({ falloPost: true });
    montar();
    await screen.findByRole("heading", { name: "Registrar ejecución" });

    await elegirFoto(usuario);
    await usuario.type(screen.getByLabelText(/Nota de ejecución \*/), "Trabajo en campo importante.");
    await usuario.type(screen.getByLabelText(/Fecha real de ejecución \*/), "2026-11-20");
    await usuario.click(screen.getByRole("button", { name: "Registrar ejecución" }));

    expect(
      await screen.findByText(/No se pudo registrar la ejecución\. Compruebe su conexión e inténtelo de nuevo\. Las fotos y la nota se conservan\./),
    ).toBeInTheDocument();
    // El formulario permanece montado con el trabajo del ejecutor intacto.
    expect(screen.getByLabelText(/Nota de ejecución \*/)).toHaveValue("Trabajo en campo importante.");
    const input = document.querySelector('input[type="file"]') as HTMLInputElement;
    expect(input).toBeInTheDocument(); // el campo de archivos sigue presente
    expect(screen.getByRole("button", { name: "Registrar ejecución" })).toBeInTheDocument();
  });

  test("Test 5: archivo inválido muestra el copy bloqueado bajo la dropzone (validación UX)", async () => {
    const usuario = userEvent.setup();
    simularApi();
    montar();
    await screen.findByRole("heading", { name: "Registrar ejecución" });

    // El accept="image/*,.pdf" del input filtra los .exe en el navegador real
    // (UX); la validación cliente se ejercita con un PNG de tamaño excesivo
    // (> 10 MB — la regla real vive server-side, 04-01).
    const input = document.querySelector('input[type="file"]') as HTMLInputElement;
    const pesado = new File([new Uint8Array(10 * 1024 * 1024 + 1).fill(0x89)], "pesada.png", {
      type: "image/png",
    });
    await usuario.upload(input, pesado);

    expect(
      await screen.findByText("Ese archivo no es una foto válida (JPG, PNG o WebP) o supera el tamaño máximo."),
    ).toBeInTheDocument();
  });

  test("Test 6 (G-04-1): el éxito persiste sin navegar solo y «Volver al seguimiento» lleva a /seguimiento al clic", async () => {
    const usuario = userEvent.setup();
    simularApi();
    montar();
    await screen.findByRole("heading", { name: "Registrar ejecución" });

    await elegirFoto(usuario);
    await usuario.type(screen.getByLabelText(/Nota de ejecución \*/), "Se amplió la ceja de andén.");
    await usuario.type(screen.getByLabelText(/Fecha real de ejecución \*/), "2026-11-20");
    await usuario.click(screen.getByRole("button", { name: "Registrar ejecución" }));

    // El bloque de éxito sigue presente: la navegación NO ocurre sola.
    const bloqueExito = await screen.findByText(/El caso pasó a ● Seguimiento/);
    await waitFor(() => {
      expect(bloqueExito).toBeInTheDocument();
      expect(screen.getByRole("button", { name: "Volver al seguimiento" })).toBeInTheDocument();
    });

    // El ÚNICO camino a /seguimiento es el clic del usuario.
    await usuario.click(screen.getByRole("button", { name: "Volver al seguimiento" }));
    expect(
      await screen.findByRole("heading", { name: "Seguimiento", level: 1 }),
    ).toBeInTheDocument();
  });
});
