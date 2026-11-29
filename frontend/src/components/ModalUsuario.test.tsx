/**
 * Pruebas del modal de usuario (Fase 5, D-04/D-08; sketch 012).
 *
 * Claves: el rol es OBLIGATORIO con radios REALES agrupados (sin rol no se
 * envía), el campo contraseña SOLO existe en modo alta, y el foco vuelve al
 * cerrar (patrón ConfirmacionAccion, WR-03).
 */
import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, test, vi } from "vitest";
import ModalUsuario from "./ModalUsuario";

function montar(props: Partial<Parameters<typeof ModalUsuario>[0]> = {}) {
  const enGuardar = vi.fn();
  const enCancelar = vi.fn();
  const utils = render(
    <ModalUsuario
      abierto
      modo="alta"
      nombre=""
      usuario=""
      rol={null}
      ocupado={false}
      mensajeError={null}
      enGuardar={enGuardar}
      enCancelar={enCancelar}
      {...props}
    />,
  );
  return { enGuardar, enCancelar, unmount: utils.unmount };
}

afterEach(() => cleanup());

describe("ModalUsuario (sketch 012, D-08)", () => {
  test("Test 1: modo alta muestra contraseña; modo edición no", () => {
    const { unmount } = montar({ modo: "alta" });
    expect(screen.getByLabelText("Contraseña")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Crear usuario" })).toBeInTheDocument();
    unmount();
    montar({ modo: "edicion", nombre: "Ana", usuario: "ana.p", rol: "consulta" });
    expect(screen.queryByLabelText("Contraseña")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Guardar cambios" })).toBeInTheDocument();
  });

  test("Test 2: sin rol elegido el formulario NO envía (radios required, D-08)", async () => {
    const usuario = userEvent.setup();
    const { enGuardar } = montar({ modo: "alta" });
    await usuario.type(screen.getByLabelText("Nombre"), "Ana Pérez");
    await usuario.type(screen.getByLabelText("Usuario institucional"), "ana.p");
    await usuario.type(screen.getByLabelText("Contraseña"), "Contrasena8");
    await usuario.click(screen.getByRole("button", { name: "Crear usuario" }));
    // El HTML5 validation bloquea el submit sin rol.
    expect(enGuardar).not.toHaveBeenCalled();
  });

  test("Test 3: los 4 roles son radios reales agrupados (flechas cambian)", () => {
    montar({ modo: "alta" });
    const radios = screen.getAllByRole("radio", { name: /Consulta|Decisión|Operación|Administración/ });
    expect(radios).toHaveLength(4);
    for (const radio of radios) {
      expect(radio).toHaveAttribute("name", "rol");
    }
  });

  test("Test 4: elegir rol y enviar llama enGuardar con los datos (alta)", async () => {
    const usuario = userEvent.setup();
    const { enGuardar } = montar({ modo: "alta" });
    await usuario.type(screen.getByLabelText("Nombre"), "Ana Pérez");
    await usuario.type(screen.getByLabelText("Usuario institucional"), "ana.p");
    await usuario.type(screen.getByLabelText("Contraseña"), "Contrasena8");
    await usuario.click(screen.getByRole("radio", { name: /Operación/ }));
    await usuario.click(screen.getByRole("button", { name: "Crear usuario" }));
    expect(enGuardar).toHaveBeenCalledWith("Ana Pérez", "ana.p", "operacion", "Contrasena8");
  });

  test("Test 5: edición llama enGuardar SIN contraseña", async () => {
    const usuario = userEvent.setup();
    const { enGuardar } = montar({ modo: "edicion", nombre: "Ana", usuario: "ana.p", rol: "consulta" });
    await usuario.type(screen.getByLabelText("Nombre"), " Ana Editada");
    await usuario.click(screen.getByRole("radio", { name: /Decisión/ }));
    await usuario.click(screen.getByRole("button", { name: "Guardar cambios" }));
    expect(enGuardar).toHaveBeenCalledWith(
      "Ana Ana Editada",
      "ana.p",
      "decision",
      "",
    );
  });

  test("Test 6: tarjeta de rol con nombre y descripción (qué puede hacer)", () => {
    montar({ modo: "alta" });
    // Cada tarjeta describe qué puede hacer el rol — evita el rol equivocado
    // sin documentación externa (sketch 012).
    expect(screen.getByText("Registra ejecución con evidencia en sus casos asignados.")).toBeInTheDocument();
    expect(screen.getByText("Ve el tablero, el detalle de los eventos y los comparativos.")).toBeInTheDocument();
  });
});
