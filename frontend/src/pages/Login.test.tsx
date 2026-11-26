/**
 * Pruebas del login (Fase 5, ROLE-01; sketch 010) — copies bloqueados del
 * Copywriting Contract: alerta genérica en credenciales incorrectas (sin
 * revelar si el usuario existe), éxito con redirección y pie con la nota de
 * Ley 1581 de 2012 (D-11).
 */
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { beforeEach, describe, expect, test, vi } from "vitest";
import { SesionProveedor } from "../contexto/SesionContexto";
import Login from "./Login";

/** Respuesta fetch mínima con el cuerpo JSON pedido. */
function respuesta(ok: boolean, status: number, cuerpo: unknown) {
  return { ok, status, json: async () => cuerpo };
}

/** Fetch base: sin sesión previa (/api/auth/me → 401). */
function fetchSinSesion(): ReturnType<typeof vi.fn> {
  return vi.fn(async (url: string) =>
    url.startsWith("/api/auth/me")
      ? respuesta(false, 401, { detail: "Debe iniciar sesión." })
      : respuesta(false, 404, { detail: "Recurso no encontrado" }),
  );
}

function montar(rutaInicial = "/login", estado?: { from?: string }) {
  return render(
    <MemoryRouter initialEntries={[{ pathname: rutaInicial, state: estado }]}>
      <SesionProveedor>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<div>Tablero protegido</div>} />
          <Route path="/decisiones" element={<div>Decisiones protegido</div>} />
        </Routes>
      </SesionProveedor>
    </MemoryRouter>,
  );
}

describe("Login institucional (sketch 010)", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", fetchSinSesion());
  });

  test("muestra la marca, los campos con copy bloqueado y el pie de Ley 1581", () => {
    montar();
    expect(screen.getByText("Cali Previene")).toBeInTheDocument();
    expect(screen.getByText("Usuario institucional")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Ingresar" })).toBeInTheDocument();
    // D-11: el pie bajo la tarjeta con la nota de habeas data.
    expect(screen.getByText(/Ley 1581 de 2012 \(habeas data\)/)).toBeInTheDocument();
    expect(screen.getByText("DATOS SIMULADOS · PILOTO")).toBeInTheDocument();
    // Nota de roles dentro de la tarjeta.
    expect(
      screen.getByText(/Su rol \(consulta, decisión, operación o administración\)/),
    ).toBeInTheDocument();
  });

  test("campos vacíos muestran los mensajes bajo el campo sin llamar a la API", async () => {
    const fetchSimulado = fetchSinSesion();
    vi.stubGlobal("fetch", fetchSimulado);
    montar();

    await userEvent.click(screen.getByRole("button", { name: "Ingresar" }));
    expect(screen.getByText("Escriba su usuario institucional.")).toBeInTheDocument();
    expect(screen.getByText("Escriba su contraseña.")).toBeInTheDocument();
    // Ningún POST de login salió del navegador.
    expect(
      fetchSimulado.mock.calls.filter(([url]) => url === "/api/auth/login"),
    ).toHaveLength(0);
  });

  test("credenciales incorrectas muestran la alerta genérica (401, anti-enumeración)", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: string) =>
        url === "/api/auth/login"
          ? respuesta(false, 401, { detail: "Usuario o contraseña incorrectos." })
          : respuesta(false, 401, { detail: "Debe iniciar sesión." }),
      ),
    );
    montar();

    await userEvent.type(screen.getByTestId("campo-usuario"), "funcionaria.d");
    await userEvent.type(screen.getByTestId("campo-contrasena"), "clave-mala");
    await userEvent.click(screen.getByRole("button", { name: "Ingresar" }));

    // Copy bloqueado del UI-SPEC — la alerta NUNCA revela si el usuario existe.
    expect(
      await screen.findByText(
        "Usuario o contraseña incorrectos. Compruebe e inténtelo de nuevo.",
      ),
    ).toBeInTheDocument();
    // La respuesta 401 del login NO dispara la redirección de sesión expirada.
    expect(screen.queryByText("Tablero protegido")).not.toBeInTheDocument();
  });

  test("ingreso correcto redirige a la ruta solicitada (state.from)", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: string) =>
        url === "/api/auth/login"
          ? respuesta(true, 200, {
              nombre: "Funcionaria de decisión",
              usuario: "funcionaria.d",
              rol: "decision",
            })
          : respuesta(false, 401, { detail: "Debe iniciar sesión." }),
      ),
    );
    montar("/login", { from: "/decisiones" });

    await userEvent.type(screen.getByTestId("campo-usuario"), "funcionaria.d");
    await userEvent.type(screen.getByTestId("campo-contrasena"), "ClaveSegura8");
    await userEvent.click(screen.getByRole("button", { name: "Ingresar" }));

    // Éxito: redirección a la ruta conservada por el guardián.
    expect(await screen.findByText("Decisiones protegido")).toBeInTheDocument();
  });
});
