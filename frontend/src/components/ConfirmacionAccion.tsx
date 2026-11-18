import { Button, Modal } from "react-bootstrap";
import { useEffect, useRef } from "react";

interface ConfirmacionAccionProps {
  titulo: string;
  mensaje: string;
  etiquetaConfirmar: string;
  etiquetaCancelar?: string;
  variante?: "danger" | "primary" | "warning";
  abierto: boolean;
  enConfirmar: () => void;
  enCancelar: () => void;
}

/**
 * Componente de confirmación PROPIO con clases de modal de Bootstrap —
 * apertura y cierre controlados por estado de React, SIN depender del
 * bundle JS imperativo de Bootstrap (hallazgo de revisión del plan 01-03).
 * Cierra con Escape y devuelve el foco al botón que lo abrió (accesibilidad).
 */
export default function ConfirmacionAccion({
  titulo,
  mensaje,
  etiquetaConfirmar,
  etiquetaCancelar = "Cancelar",
  variante = "danger",
  abierto,
  enConfirmar,
  enCancelar,
}: ConfirmacionAccionProps) {
  const botonQueAbrio = useRef<HTMLElement | null>(null);

  useEffect(() => {
    if (abierto) {
      botonQueAbrio.current = document.activeElement as HTMLElement;
      const alPresionar = (evento: KeyboardEvent) => {
        if (evento.key === "Escape") enCancelar();
      };
      document.addEventListener("keydown", alPresionar);
      return () => {
        document.removeEventListener("keydown", alPresionar);
        // Devolver el foco al botón que abrió el modal.
        botonQueAbrio.current?.focus();
      };
    }
  }, [abierto, enCancelar]);

  return (
    <Modal show={abierto} onHide={enCancelar} centered aria-labelledby="titulo-confirmacion">
      <Modal.Header closeButton>
        <Modal.Title id="titulo-confirmacion">{titulo}</Modal.Title>
      </Modal.Header>
      <Modal.Body>{mensaje}</Modal.Body>
      <Modal.Footer>
        <Button variant="outline-secondary" onClick={enCancelar}>
          {etiquetaCancelar}
        </Button>
        <Button variant={variante} onClick={enConfirmar}>
          {etiquetaConfirmar}
        </Button>
      </Modal.Footer>
    </Modal>
  );
}
