/**
 * Pruebas del modal de recomendación del catálogo (Fase 5, D-04/D-13;
 * sketch 012 — patrón de ModalUsuario.test.tsx).
 *
 * Claves: la causa es OBLIGATORIA en alta y llega DESHABILITADA en edición
 * (no se reasigna), título y descripción son obligatorios (sin ellos el botón
 * "Guardar" no envía), y el checkbox de apoyo externo viaja al guardar.
 */
import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, test, vi } from "vitest";
import ModalCatalogo from "./ModalCatalogo";
import type { CausaProbable } from "../api/cliente";

const CAUSAS: CausaProbable[] = [
  { id: 1, nombre: "Distancia entre vehículos corta" },
  { id: 2, nombre: "Cruce peatonal repentino" },
];

function montar(props: Partial<Parameters<typeof ModalCatalogo>[0]> = {}) {
  const enGuardar = vi.fn();
  const enCancelar = vi.fn();
  const utils = render(
    <ModalCatalogo
      abierto
      modo="alta"
      causas={CAUSAS}
      datos={null}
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

describe("ModalCatalogo (sketch 012, D-04/D-13)", () => {
  test("Test 1: modo alta muestra selector de causa; modo edición lo muestra deshabilitado", () => {
    const { unmount } = montar({ modo: "alta" });
    const selector = screen.getByLabelText("Causa probable");
    expect(selector).toBeEnabled();
    unmount();
    montar({
      modo: "edicion",
      datos: {
        causa_probable_id: 2,
        titulo: "Ampliar el cruce",
        tipo_intervencion: "Señalización",
        riesgo_que_ataca: "Cruces precipitados",
        descripcion: "Descripción clara.",
        responsable_tipico: "Secretaría",
        plazo_tipico: "Corto plazo",
        prerrequisitos: "",
        requiere_apoyo_externo: false,
      },
    });
    expect(screen.getByLabelText("Causa probable")).toBeDisabled();
  });

  test("Test 2: sin título ni descripción el formulario NO envía (required)", async () => {
    const usuario = userEvent.setup();
    const { enGuardar } = montar({ modo: "alta" });
    await usuario.click(screen.getByRole("button", { name: "Guardar" }));
    // La validación HTML5 bloquea el submit sin título/descripción.
    expect(enGuardar).not.toHaveBeenCalled();
  });

  test("Test 3: alta guarda con la causa elegida y el checkbox de apoyo externo", async () => {
    const usuario = userEvent.setup();
    const { enGuardar } = montar({ modo: "alta" });
    await usuario.selectOptions(screen.getByLabelText("Causa probable"), "2");
    await usuario.type(screen.getByLabelText("Título"), "Ampliar el cruce peatonal");
    await usuario.type(
      screen.getByLabelText("Descripción"),
      "Aumentar el tiempo del semáforo peatonal.",
    );
    await usuario.click(
      screen.getByLabelText("Requiere apoyo de otra institución"),
    );
    await usuario.click(screen.getByRole("button", { name: "Guardar" }));
    expect(enGuardar).toHaveBeenCalledTimes(1);
    expect(enGuardar).toHaveBeenCalledWith(
      expect.objectContaining({
        causa_probable_id: 2,
        titulo: "Ampliar el cruce peatonal",
        requiere_apoyo_externo: true,
      }),
    );
  });

  test("Test 4: edición NO envía causa_probable_id (la causa no se reasigna)", async () => {
    const usuario = userEvent.setup();
    const { enGuardar } = montar({
      modo: "edicion",
      datos: {
        causa_probable_id: 1,
        titulo: "Ampliar el cruce",
        tipo_intervencion: "Señalización",
        riesgo_que_ataca: "Cruces precipitados",
        descripcion: "Descripción clara.",
        responsable_tipico: "Secretaría",
        plazo_tipico: "Corto plazo",
        prerrequisitos: "",
        requiere_apoyo_externo: false,
      },
    });
    await usuario.click(screen.getByRole("button", { name: "Guardar" }));
    expect(enGuardar).toHaveBeenCalledTimes(1);
    const datos = enGuardar.mock.calls[0][0] as Record<string, unknown>;
    expect("causa_probable_id" in datos).toBe(false);
  });

  test("Test 5: mensaje de error del backend visible dentro del modal", () => {
    montar({ mensajeError: "Ya existe una causa probable con ese nombre." });
    expect(screen.getByRole("alert").textContent).toContain("Ya existe");
  });
});
