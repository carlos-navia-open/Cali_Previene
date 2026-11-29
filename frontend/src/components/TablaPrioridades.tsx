import { OverlayTrigger, Table, Tooltip } from "react-bootstrap";
import type { Prioridad } from "../api/cliente";
import ChipDecision from "./ChipDecision";
import { claseBanda, formatoFechaHora, formatoPet, textoBanda } from "../utils/formato";

interface TablaPrioridadesProps {
  prioridades: Prioridad[];
  nombresIntersecciones: Record<number, string>;
  nombresActores: Record<number, string>;
  fijadas: number[];
  enAbrirDetalle: (prioridad: Prioridad) => void;
  enAlternarFijado: (interseccionId: number) => void;
}

/** Tooltips educativos de encabezados — textos EXACTOS bloqueados (UI-SPEC). */
const TOOLTIP = {
  // Ajuste 1 (2026-11-26): la regla se describe con el actor prioritario
  // genérico (lo resuelve el backend del catálogo; hoy Peatón).
  posicion: "Posición según la regla de priorización: actor prioritario primero, luego PET de menor a mayor.",
  pet: "PET — tiempo en segundos que faltó para una colisión. Entre más pequeño el número, más cerca estuvo el accidente. Ej.: 0,74 s.",
  severidad: "Bandas según el PET — Crítico: menos de 1 s · Alto: 1 a 3 s · Moderado: 3 s o más.",
  ver: "Haga clic en la fila para ver la explicación completa y el video.",
  fijar: "Fijar: el tablero muestra solo esta intersección. La fijación se guarda en este navegador.",
} as const;

function EncabezadoConTooltip({ id, texto, children }: { id: string; texto: string; children: React.ReactNode }) {
  return (
    <OverlayTrigger
      placement="top"
      trigger={["hover", "focus"]}
      overlay={<Tooltip id={id}>{texto}</Tooltip>}
    >
      <span tabIndex={0}>{children}</span>
    </OverlayTrigger>
  );
}

/**
 * Tabla densa estilo PMV (sketch 001, UI-SPEC paso 7). Orden de columnas
 * BLOQUEADO: `# · PET · Severidad · Intersección · Actores · Fecha · hora →
 * Ver → Fijar` — Fijar SIEMPRE última (corrección doble de la usuaria).
 * Fila = un evento nearness (D-01); la mini-frase de criterio va SIEMPRE
 * visible bajo la intersección. La banda la calcula el backend: aquí solo
 * se pinta (nunca se deriva del PET).
 */
export default function TablaPrioridades({
  prioridades,
  nombresIntersecciones,
  nombresActores,
  fijadas,
  enAbrirDetalle,
  enAlternarFijado,
}: TablaPrioridadesProps) {
  return (
    <div className="table-responsive" data-testid="tabla-prioridades">
      <Table hover className="cp-tabla mb-0 align-middle">
        <thead>
          <tr>
            <th scope="col">
              <EncabezadoConTooltip id="tooltip-posicion" texto={TOOLTIP.posicion}>
                #
              </EncabezadoConTooltip>
            </th>
            <th scope="col">
              <EncabezadoConTooltip id="tooltip-pet" texto={TOOLTIP.pet}>
                PET
              </EncabezadoConTooltip>
            </th>
            <th scope="col">
              <EncabezadoConTooltip id="tooltip-severidad" texto={TOOLTIP.severidad}>
                Severidad
              </EncabezadoConTooltip>
            </th>
            <th scope="col">Intersección</th>
            <th scope="col">Actores</th>
            <th scope="col">Fecha · hora</th>
            <th scope="col">
              <EncabezadoConTooltip id="tooltip-ver" texto={TOOLTIP.ver}>
                Ver
              </EncabezadoConTooltip>
            </th>
            <th scope="col" className="text-end">
              <EncabezadoConTooltip id="tooltip-fijar" texto={TOOLTIP.fijar}>
                Fijar
              </EncabezadoConTooltip>
            </th>
          </tr>
        </thead>
        <tbody>
          {prioridades.map((p) => {
            const fijada = fijadas.includes(p.interseccion_id);
            const nombreInterseccion = nombresIntersecciones[p.interseccion_id] ?? `Intersección ${p.interseccion_id}`;
            return (
              <tr
                key={p.id}
                data-testid="prioridad-fila"
                tabIndex={0}
                onClick={() => enAbrirDetalle(p)}
                onKeyDown={(e) => {
                  // Navegación por teclado: Enter abre el panel (UI-SPEC).
                  if (e.key === "Enter") enAbrirDetalle(p);
                }}
                className="cp-fila"
                aria-label={`Prioridad ${p.rank}: PET ${formatoPet(p.pet_segundos)} en ${nombreInterseccion}`}
              >
                <td className="cp-celda-posicion">{p.rank}</td>
                <td className="cp-pet-titular">{formatoPet(p.pet_segundos)}</td>
                <td>
                  <span className={claseBanda(p.banda)}>
                    <span className="cp-punto" aria-hidden="true" /> {textoBanda(p.banda)}
                  </span>
                </td>
                <td>
                  {/* D-16 (sketch 005): chip ANTES del nombre, MISMA celda —
                      sin columnas nuevas; la leyenda al pie refuerza. */}
                  <ChipDecision estado={p.estado_decision} version={p.decision_version} eventoId={p.id} />
                  <div className="fw-semibold">{nombreInterseccion}</div>
                  {/* PRIOR-02: mini-frase de criterio SIEMPRE visible. */}
                  <div className="text-muted small">{p.criterio}</div>
                  {/* Sub-línea de la decisión vigente (D-16/D-07): resumen ·
                      v{n}; truncado con elipsis + title (backstop long-text). */}
                  {p.estado_decision !== null && p.decision_resumen !== null && (
                    <div
                      className="cp-sublinea text-muted small"
                      title={`${p.decision_resumen} · v${p.decision_version}`}
                    >
                      {p.decision_resumen} · v{p.decision_version}
                    </div>
                  )}
                </td>
                <td>
                  {nombresActores[p.actor_principal_id] ?? `Actor ${p.actor_principal_id}`}
                  {p.actor_secundario_id !== null
                    ? ` · ${nombresActores[p.actor_secundario_id] ?? `Actor ${p.actor_secundario_id}`}`
                    : ""}
                </td>
                <td>{formatoFechaHora(p.fecha_hora)}</td>
                <td aria-hidden="true" className="cp-ver">
                  {/* Ajuste 26-nov-2026: ojo en vez de "›" — el botón real es
                      la fila entera (abre el detalle); esto solo lo sugiere.
                      SVG bi-eye de Bootstrap Icons, decorativo. */}
                  <svg
                    aria-hidden="true"
                    width="16"
                    height="16"
                    viewBox="0 0 16 16"
                    fill="currentColor"
                    focusable="false"
                  >
                    <path d="M16 8s-3-5.5-8-5.5S0 8 0 8s3 5.5 8 5.5S16 8 16 8ZM1.173 8a13.133 13.133 0 0 1 1.66-2.043C4.12 4.668 5.88 3.5 8 3.5c2.12 0 3.879 1.168 5.168 2.457A13.133 13.133 0 0 1 14.828 8c-.058.087-.122.183-.195.288-.335.48-.83 1.12-1.465 1.755C11.879 11.332 10.119 12.5 8 12.5c-2.12 0-3.879-1.168-5.168-2.457A13.134 13.134 0 0 1 1.172 8Z" />
                    <path d="M8 5.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5ZM4.5 8a3.5 3.5 0 1 1 7 0 3.5 3.5 0 0 1-7 0Z" />
                  </svg>
                </td>
                <td className="text-end">
                  <button
                    type="button"
                    className="cp-estrella btn btn-link p-0"
                    aria-label={
                      fijada ? `Quitar fijación de ${nombreInterseccion}` : `Fijar intersección ${nombreInterseccion}`
                    }
                    aria-pressed={fijada}
                    onClick={(e) => {
                      e.stopPropagation();
                      enAlternarFijado(p.interseccion_id);
                    }}
                    onKeyDown={(e) => e.stopPropagation()}
                  >
                    {fijada ? "★" : "☆"}
                  </button>
                </td>
              </tr>
            );
          })}
        </tbody>
      </Table>
    </div>
  );
}
