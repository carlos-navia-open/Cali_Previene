import { Button, Modal } from "react-bootstrap";
import type { ReactNode } from "react";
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
  /** true deshabilita el botón confirmar mientras la acción está en curso. */
  ocupado?: boolean;
  /** Contenido extra del cuerpo (p. ej. campos del cierre — Fase 4, D-06/D-08). */
  children?: ReactNode;
}

/**
 * Componente de confirmación PROPIO con clases de modal de Bootstrap —
 * apertura y cierre controlados por estado de React, SIN depender del
 * bundle JS imperativo de Bootstrap (hallazgo de revisión del plan 01-03).
 * Cierra con Escape (el Modal de react-bootstrap lo maneja vía onHide) y
 * devuelve el foco al botón que lo abrió SOLO cuando el diálogo cierra de
 * verdad (WR-03: el efecto depende únicamente de `abierto`, así que un
 * re-render del padre con el modal abierto no roba el foco del diálogo).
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
  ocupado = false,
  children,
}: ConfirmacionAccionProps) {
  const botonQueAbrio = useRef<HTMLElement | null>(null);

  useEffect(() => {
    if (!abierto) return;
    botonQueAbrio.current = document.activeElement as HTMLElement;
    return () => {
      // Devolver el foco al botón que abrió el modal, solo al cerrar.
      botonQueAbrio.current?.focus();
    };
  }, [abierto]);

  return (
    <Modal show={abierto} onHide={enCancelar} centered aria-labelledby="titulo-confirmacion">
      <Modal.Header closeButton>
        <Modal.Title id="titulo-confirmacion">{titulo}</Modal.Title>
      </Modal.Header>
      <Modal.Body>
        {mensaje}
        {children}
      </Modal.Body>
      <Modal.Footer>
        <Button variant="outline-secondary" onClick={enCancelar}>
          {etiquetaCancelar}
        </Button>
        <Button variant={variante} onClick={enConfirmar} disabled={ocupado}>
          {etiquetaConfirmar}
        </Button>
      </Modal.Footer>
    </Modal>
  );
}
