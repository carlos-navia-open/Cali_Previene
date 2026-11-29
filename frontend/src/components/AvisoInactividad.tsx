/**
 * Aviso de inactividad (Fase 5, D-07) — modal NO bloqueante del patrón
 * ConfirmacionAccion: aparece a los 28 minutos de inactividad con los copies
 * bloqueados del UI-SPEC («¿Sigues ahí?…», «Seguir conectado», «Cerrar sesión
 * ahora»). Sin tokens CSS nuevos — reutiliza los estilos de modal existentes.
 *
 * El reloj autoritativo es ultima_actividad del SERVER (usuario_actual, D-07):
 * este aviso es solo la cortesía del front — «Seguir conectado» llama a
 * GET /api/auth/me para que el backend renueve la ventana deslizante.
 */
import { Button, Modal } from "react-bootstrap";
import { useEffect, useRef } from "react";

interface AvisoInactividadProps {
  abierto: boolean;
  ocupado: boolean;
  /** Renueva la sesión contra el backend (GET /api/auth/me) y reinicia. */
  enSeguirConectado: () => void;
  /** Cierra la sesión de inmediato (POST /api/auth/logout → /login). */
  enCerrarSesion: () => void;
}

export default function AvisoInactividad({
  abierto,
  ocupado,
  enSeguirConectado,
  enCerrarSesion,
}: AvisoInactividadProps) {
  const botonQueAbrio = useRef<HTMLElement | null>(null);

  useEffect(() => {
    if (!abierto) return;
    botonQueAbrio.current = document.activeElement as HTMLElement;
    return () => {
      // WR-03: el foco vuelve al disparador solo al cerrar de verdad —
      // un re-render del padre con el aviso abierto no roba el foco.
      botonQueAbrio.current?.focus();
    };
  }, [abierto]);

  return (
    <Modal
      show={abierto}
      centered
      aria-labelledby="titulo-aviso-inactividad"
      data-testid="aviso-inactividad"
    >
      <Modal.Header>
        <Modal.Title id="titulo-aviso-inactividad">¿Sigues ahí?</Modal.Title>
      </Modal.Header>
      <Modal.Body>
        Tu sesión se cerrará por inactividad en 2 minutos.
      </Modal.Body>
      <Modal.Footer>
        <Button variant="outline-secondary" onClick={enCerrarSesion} disabled={ocupado}>
          Cerrar sesión ahora
        </Button>
        <Button variant="primary" onClick={enSeguirConectado} disabled={ocupado}>
          Seguir conectado
        </Button>
      </Modal.Footer>
    </Modal>
  );
}
