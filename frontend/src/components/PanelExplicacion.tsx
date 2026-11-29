import { CloseButton, Modal } from "react-bootstrap";
import { useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import type { Prioridad } from "../api/cliente";
import { claseBanda, formatoFechaHora, formatoPet, textoBanda } from "../utils/formato";
import { useSesion } from "../contexto/SesionContexto";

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
  // Fase 5 (sketch 011): «Decidir este caso» solo para decisión/
  // administración — consulta y operación ven el panel en solo lectura
  // (el backend rechaza el POST con 403; ocultar el botón es UX).
  const { sesion } = useSesion();
  const puedeDecidir = sesion?.rol === "decision" || sesion?.rol === "administracion";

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
            {/* Hallazgo UAT fase 03 (test 1): el panel debe caber SIN scroll —
                el dl pasa a grilla compacta de 2 columnas (etiqueta corta +
                valor) para bajar la altura total y dejar el pie con el botón
                "Decidir este caso" visible. */}
            <dl className="cp-panel-datos">
              <div className="cp-dato">
                <dt>Intersección</dt>
                <dd>{nombreInterseccion}</dd>
              </div>
              <div className="cp-dato">
                <dt>Fecha y hora</dt>
                <dd>{formatoFechaHora(prioridad.fecha_hora)}</dd>
              </div>
              <div className="cp-dato">
                <dt>Actores</dt>
                <dd>
                  {nombreActorPrincipal}
                  {nombreActorSecundario ? ` · ${nombreActorSecundario}` : ""}
                </dd>
              </div>
              <div className="cp-dato">
                <dt>Periodo</dt>
                <dd>{prioridad.periodo || "—"}</dd>
              </div>
              <div className="cp-dato cp-dato-ancho">
                <dt>Criterio aplicado</dt>
                <dd>{prioridad.criterio}</dd>
              </div>
              {/* ENMIENDA G-02-16: recurrencia = SOLO el número — la palabra
                  que nombra la intersección ya está en el encabezado. */}
              <div className="cp-dato">
                <dt>Casi-accidentes críticos</dt>
                <dd>{prioridad.recurrencia_critica}</dd>
              </div>
            </dl>
          </div>
        </div>
        {/* D-01: ÚNICO punto de entrada al flujo de decisión — pie con borde
            superior punteado; el panel queda intacto como vista previa rápida.
            Fase 5: solo visible para decisión/administración (sketch 011). */}
        <div className="cp-panel-pie">
          {puedeDecidir ? (
            <>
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
            </>
          ) : (
            <span>Solo los roles de decisión pueden registrar decisiones sobre este caso.</span>
          )}
        </div>
      </Modal.Body>
    </Modal>
  );
}
