import { CloseButton, Modal } from "react-bootstrap";
import { useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import type { Prioridad } from "../api/cliente";
import { claseBanda, formatoFechaHora, formatoPet, textoBanda } from "../utils/formato";

interface PanelExplicacionProps {
  prioridad: Prioridad | null;
  nombreInterseccion: string;
  nombreActorPrincipal: string;
  nombreActorSecundario: string | null;
  abierto: boolean;
  enCerrar: () => void;
}

/**
 * Panel de explicación (D-04, D-13/D-15, PRIOR-02): modal CENTRADO sobre
 * máscara (la usuaria descartó el panel lateral). ENMIENDA G-02-16/G-02-18
 * (2026-11-20, UAT): video centrado ARRIBA y explicación debajo en UNA
 * columna (antes: grilla 210px+1fr); sin Fuente ni Limitaciones por evento
 * (pasan al aviso único al pie del tablero); recurrencia como número puro.
 * Cierre triple (Esc / ✕ / clic en la capa) resuelto por `onHide` de
 * react-bootstrap. Devuelve el foco a la fila que lo abrió (patrón de
 * ConfirmacionAccion.tsx).
 */
export default function PanelExplicacion({
  prioridad,
  nombreInterseccion,
  nombreActorPrincipal,
  nombreActorSecundario,
  abierto,
  enCerrar,
}: PanelExplicacionProps) {
  const filaQueAbrio = useRef<HTMLElement | null>(null);
  const navegar = useNavigate();

  useEffect(() => {
    if (!abierto) return;
    filaQueAbrio.current = document.activeElement as HTMLElement;
    return () => {
      // Devolver el foco a la fila que abrió el panel, solo al cerrar.
      filaQueAbrio.current?.focus();
    };
  }, [abierto]);

  if (prioridad === null) return null;

  return (
    <Modal
      show={abierto}
      onHide={enCerrar}
      centered
      backdropClassName="cp-mascara"
      dialogClassName="cp-panel"
      contentClassName="cp-panel-contenido"
      aria-labelledby="panel-titulo"
    >
      <Modal.Header>
        <Modal.Title id="panel-titulo" className="d-flex align-items-center gap-2">
          <span>Prioridad #{prioridad.rank}</span>
          <span className="cp-pet-titular">{formatoPet(prioridad.pet_segundos)}</span>
          <span className={claseBanda(prioridad.banda)}>{textoBanda(prioridad.banda)}</span>
        </Modal.Title>
        {/* Pitfall 6: el aria-label por defecto es "Close" en inglés — SIEMPRE sobreescribir. */}
        <CloseButton aria-label="Cerrar" onClick={enCerrar} />
      </Modal.Header>
      <Modal.Body>
        <div className="cp-panel-grid">
          <div className="cp-panel-video">
            {prioridad.video_url ? (
              /* Vista previa del clip por referencia (D-22/D-23) con marca
                 demostrativa — no corresponde al evento real. */
              <div className="cp-video-marco" data-testid="video-demostracion">
                <video src={prioridad.video_url} controls preload="metadata" />
                <span className="cp-video-marca">CLIP DE DEMOSTRACIÓN</span>
              </div>
            ) : (
              /* D-07: evento sin clip asignado — el aviso ocupa el lugar del video. */
              <div className="cp-video-ausente" data-testid="video-ausente">
                Video no disponible para este evento
              </div>
            )}
          </div>
          <div className="cp-panel-explicacion">
            {/* D-12: la honestidad es el mensaje de datos simulados, por evento. */}
            {prioridad.es_simulado && (
              <span className="cp-pill cp-simulado" data-testid="marca-simulada">
                DATOS SIMULADOS
              </span>
            )}
            <dl className="mb-0">
              <dt>Intersección</dt>
              <dd>{nombreInterseccion}</dd>
              <dt>Fecha y hora</dt>
              <dd>{formatoFechaHora(prioridad.fecha_hora)}</dd>
              <dt>Actores</dt>
              <dd>
                {nombreActorPrincipal}
                {nombreActorSecundario ? ` · ${nombreActorSecundario}` : ""}
              </dd>
              <dt>Periodo</dt>
              <dd>{prioridad.periodo || "—"}</dd>
              <dt>Criterio aplicado</dt>
              <dd>{prioridad.criterio}</dd>
              {/* ENMIENDA G-02-16: recurrencia = SOLO el número — la palabra
                  que nombra la intersección ya está en el encabezado. */}
              <dt>Casi-accidentes críticos en el periodo</dt>
              <dd>{prioridad.recurrencia_critica}</dd>
            </dl>
            <p className="text-muted small mb-0 mt-2">
              Cierre con la ✕, la tecla Esc o haciendo clic sobre la capa.
            </p>
          </div>
        </div>
        {/* D-01: ÚNICO punto de entrada al flujo de decisión — pie con borde
            superior punteado; el panel queda intacto como vista previa rápida. */}
        <div className="cp-panel-pie">
          <span>¿Listo para decidir? El flujo completo se abre en una pantalla dedicada.</span>
          <button
            type="button"
            className="cp-btn-decidir"
            onClick={() => {
              enCerrar();
              navegar(`/evento/${prioridad.id}`);
            }}
          >
            Decidir este caso
          </button>
        </div>
      </Modal.Body>
    </Modal>
  );
}
