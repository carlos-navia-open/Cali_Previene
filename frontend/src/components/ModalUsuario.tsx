/**
 * Modal de alta/edición de usuario (Fase 5, D-04/D-08; sketch 012 —
 * tabla densa + formulario en modal, variante A ganadora).
 *
 * El selector de rol son TARJETAS-RADIO 2×2 con radios REALES agrupados
 * (name="rol"): las flechas del teclado cambian la selección y es imposible
 * enviar sin rol (D-08). Cada tarjeta lleva nombre + descripción de qué
 * puede hacer el rol — evita asignar el rol equivocado sin documentación.
 * Patrón de ConfirmacionAccion: modal controlado por props, aria-labelledby
 * y foco devuelto al cerrar (WR-03).
 */
import { Form } from "react-bootstrap";
import { Modal } from "react-bootstrap";
import { Button } from "react-bootstrap";
import { useEffect, useRef } from "react";
import type { RolUsuario } from "../api/cliente";

interface ModalUsuarioProps {
  abierto: boolean;
  /** "alta" crea; "edicion" edita (sin campo contraseña). */
  modo: "alta" | "edicion";
  nombre: string;
  usuario: string;
  rol: RolUsuario | null;
  ocupado: boolean;
  mensajeError: string | null;
  enGuardar: (nombre: string, usuario: string, rol: RolUsuario, contrasena: string) => void;
  enCancelar: () => void;
}

const ROLES: Array<{ valor: RolUsuario; nombre: string; descripcion: string }> = [
  {
    valor: "consulta",
    nombre: "Consulta",
    descripcion: "Ve el tablero, el detalle de los eventos y los comparativos.",
  },
  {
    valor: "decision",
    nombre: "Decisión",
    descripcion: "Registra y anula decisiones; cierra casos.",
  },
  {
    valor: "operacion",
    nombre: "Operación",
    descripcion: "Registra ejecución con evidencia en sus casos asignados.",
  },
  {
    valor: "administracion",
    nombre: "Administración",
    descripcion: "Gestiona usuarios, catálogos, parámetros y la ingesta de datos.",
  },
];

export default function ModalUsuario({
  abierto,
  modo,
  nombre,
  usuario,
  rol,
  ocupado,
  mensajeError,
  enGuardar,
  enCancelar,
}: ModalUsuarioProps) {
  const refNombre = useRef<HTMLInputElement | null>(null);
  const botonQueAbrio = useRef<HTMLElement | null>(null);

  // WR-03: foco al primer campo al abrir; devuelto al botón que abrió el
  // modal SOLO cuando cierra de verdad (el re-render del padre no roba foco).
  useEffect(() => {
    if (!abierto) return;
    botonQueAbrio.current = document.activeElement as HTMLElement;
    refNombre.current?.focus();
    return () => {
      botonQueAbrio.current?.focus();
    };
  }, [abierto]);

  function enviar(evento: React.FormEvent): void {
    evento.preventDefault();
    const formulario = evento.currentTarget as HTMLFormElement;
    const datos = new FormData(formulario);
    const rolElegido = String(datos.get("rol") ?? "") as RolUsuario;
    const contrasena = String(datos.get("contrasena") ?? "");
    enGuardar(
      String(datos.get("nombre") ?? "").trim(),
      String(datos.get("usuario") ?? "").trim(),
      rolElegido,
      contrasena,
    );
  }

  const titulo = modo === "alta" ? "Nuevo usuario" : "Editar usuario";

  return (
    <Modal show={abierto} onHide={enCancelar} centered aria-labelledby="titulo-modal-usuario">
      <form onSubmit={enviar}>
        <Modal.Header closeButton>
          <Modal.Title id="titulo-modal-usuario">{titulo}</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          <Form.Group controlId="modal-usuario-nombre" className="mb-3">
            <Form.Label>Nombre</Form.Label>
            <Form.Control
              ref={refNombre}
              name="nombre"
              type="text"
              defaultValue={nombre}
              required
              maxLength={120}
              autoComplete="off"
            />
          </Form.Group>
          <Form.Group controlId="modal-usuario-usuario" className="mb-3">
            <Form.Label>Usuario institucional</Form.Label>
            <Form.Control
              name="usuario"
              type="text"
              defaultValue={usuario}
              required
              maxLength={60}
              autoComplete="off"
            />
          </Form.Group>
          {modo === "alta" && (
            <Form.Group controlId="modal-usuario-contrasena" className="mb-3">
              <Form.Label>Contraseña</Form.Label>
              <Form.Control
                name="contrasena"
                type="password"
                required
                minLength={8}
                autoComplete="new-password"
              />
              <Form.Text className="text-body-secondary">
                Mínimo 8 caracteres. Entréguela personalmente a la persona usuaria.
              </Form.Text>
            </Form.Group>
          )}

          <fieldset>
            <legend className="fs-6 fw-semibold mb-2">Rol</legend>
            <div className="cp-roles-radio" role="radiogroup" aria-label="Rol del usuario">
              {ROLES.map((opcion) => (
                <label
                  key={opcion.valor}
                  className={`cp-rol-op ${rol === opcion.valor ? "on" : ""}`}
                >
                  <input
                    type="radio"
                    name="rol"
                    value={opcion.valor}
                    defaultChecked={rol === opcion.valor}
                    required
                  />
                  <span className="r-nombre">{opcion.nombre}</span>
                  <span className="r-desc">{opcion.descripcion}</span>
                </label>
              ))}
            </div>
          </fieldset>

          {mensajeError && (
            <div className="alert alert-danger mt-3 mb-0" role="alert">
              {mensajeError}
            </div>
          )}
        </Modal.Body>
        <Modal.Footer>
          <Button variant="outline-secondary" onClick={enCancelar} disabled={ocupado}>
            Cancelar
          </Button>
          <Button variant="primary" type="submit" disabled={ocupado}>
            {modo === "alta" ? "Crear usuario" : "Guardar cambios"}
          </Button>
        </Modal.Footer>
      </form>
    </Modal>
  );
}
