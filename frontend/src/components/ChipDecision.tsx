import { OverlayTrigger, Tooltip } from "react-bootstrap";

interface ChipDecisionProps {
  estado: string | null;
  version?: number | null;
  /** Identificador del evento — estabiliza el data-testid de la prueba. */
  eventoId?: number;
}

/**
 * Chip "icono + palabra" del tablero (D-16, sketch 005; enum completo en
 * Fase 4 — sketch 007): SOLO mapea el estado SERVIDO por el backend a su
 * chip (patrón claseBanda — NUNCA deriva estados en el navegador).
 * "✓ Decidida" teal suave, "● En curso" azul, "● Seguimiento" teal,
 * "● Cerrada" gris, "✕ Anulada" gris y "○ Sin decisión" con borde punteado
 * — estado normal de trabajo, NUNCA alerta. SIEMPRE texto + punto (el
 * naranja de vencido se comparte con la banda Alto — desambiguación por
 * texto). Informativo: no es botón ni navega (la entrada al flujo es el
 * panel — D-01).
 */
export default function ChipDecision({ estado, version, eventoId }: ChipDecisionProps) {
  const clase =
    estado === "decidida"
      ? "dec"
      : estado === "en_curso"
        ? "enc"
        : estado === "seguimiento"
          ? "seg"
          : estado === "cerrada"
            ? "cer"
            : estado === "anulada"
              ? "anu"
              : "sin";
  const texto =
    estado === "decidida"
      ? "✓ Decidida"
      : estado === "en_curso"
        ? "● En curso"
        : estado === "seguimiento"
          ? "● Seguimiento"
          : estado === "cerrada"
            ? "● Cerrada"
            : estado === "anulada"
              ? "✕ Anulada"
              : "○ Sin decisión";
  return (
    <OverlayTrigger
      placement="top"
      trigger={["hover", "focus"]}
      // IN-05: el id incluye el evento — sin ids de tooltip duplicados
      // entre las ~25 filas del tablero (HTML válido para lectores de pantalla).
      overlay={
        <Tooltip id={`tooltip-chip-${eventoId ?? "x"}-${estado ?? "sin"}`}>
          Estado de la decisión de este evento. Se registra desde el detalle del evento.
        </Tooltip>
      }
    >
      <span className={`cp-chip ${clase}`} data-testid={`chip-decision-evento-${eventoId ?? "x"}`} tabIndex={0}>
        {texto}
        {version !== undefined && version !== null && (
          <span className="visually-hidden"> — versión {version}</span>
        )}
      </span>
    </OverlayTrigger>
  );
}
