import { OverlayTrigger, Tooltip } from "react-bootstrap";
import type { Comparativo, ComparativoResumen } from "../api/cliente";
import { claseBanda, formatoFechaHora, formatoPet, textoBanda } from "../utils/formato";

interface ComparativoProps {
  /** Intersecciones intervenidas (chips del selector). */
  intervenciones: ComparativoResumen[];
  /** Intersección activa y su cambio (el estado vive en la página — S-09). */
  activa: number | null;
  enElegir: (interseccionId: number) => void;
  /** Comparativo de la intersección activa (null mientras carga). */
  datos: Comparativo | null;
}

const BANDAS: Array<{ clave: keyof Comparativo["conteos_antes"]; etiqueta: string; rango: string }> = [
  { clave: "critico", etiqueta: "Crítico", rango: "< 1 s" },
  { clave: "alto", etiqueta: "Alto", rango: "1–3 s" },
  { clave: "moderado", etiqueta: "Moderado", rango: "3–5 s" },
];

/**
 * Bloque autocontenido del comparativo antes/después (sketch 009 variante A
 * — S-09 = "ambos": vista aparte Y embebido en /evento/:id).
 *
 * Props-only y SIN configurador: el único lugar de edición de umbrales es
 * /admin (COMP-03 — regla bloqueada del UI-SPEC). JAMÁS un gráfico semanal
 * (variante B rechazada por la usuaria). El cliente SOLO mapea: conteos,
 * PET mínimo y parcialidad llegan servidos por 04-02.
 */
export default function Comparativo({ intervenciones, activa, enElegir, datos }: ComparativoProps) {
  if (datos === null || activa === null) return null;

  // Ajuste 3 (2026-11-26): gating de PRESENTACIÓN — con la ventana después
  // incompleta ningún parcial se presenta como final (T-261126-h14-01): la
  // tabla muestra "Pendiente", el duelo muestra "Pendiente", la tendencia es
  // "—" y la frase de impacto se reemplaza por el texto neutro. Los datos
  // SIGUEN viajando del backend (D-13 a nivel API se mantiene).
  const ventanaIncompleta = !datos.ventana_completa;

  const mejora =
    datos.pet_minimo_despues !== null &&
    datos.pet_minimo_antes !== null &&
    datos.pet_minimo_despues > datos.pet_minimo_antes;

  // Frase de impacto con la variante según la banda destino (copy bloqueado):
  // el teal jamás comunica una mejora que no ocurrió — la frase lo dice en llano.
  function fraseImpacto(): string {
    if (datos!.pet_minimo_antes === null || datos!.pet_minimo_despues === null) return "";
    const antes = formatoPet(datos!.pet_minimo_antes);
    const despues = formatoPet(datos!.pet_minimo_despues as number);
    // Bandas con los umbrales VIGENTES servidos implícitamente en los conteos:
    // la banda destino se deriva del conteo dominante después (mapeo, no cálculo).
    const bandaDestino =
      (datos!.conteos_despues.critico ?? 0) > 0
        ? "critico"
        : (datos!.conteos_despues.alto ?? 0) > 0
          ? "alto"
          : "moderado";
    const salioDeCritico =
      (datos!.conteos_antes.critico ?? 0) > 0 && (datos!.conteos_despues.critico ?? 0) === 0;
    if (salioDeCritico) {
      return `El evento más peligroso pasó de ${antes} a ${despues} — salió de la banda crítica.`;
    }
    if (mejora) {
      return `El evento más peligroso pasó de ${antes} a ${despues} — subió a la banda ${textoBanda(bandaDestino).toLowerCase()}.`;
    }
    return `El evento más peligroso pasó de ${antes} a ${despues} — sigue en la banda ${textoBanda(bandaDestino).toLowerCase()}.`;
  }

  function tendencia(clave: keyof Comparativo["conteos_antes"]): string {
    const antes = datos!.conteos_antes[clave] ?? 0;
    const despues = datos!.conteos_despues[clave] ?? 0;
    if (despues < antes) return "▼";
    if (despues > antes) return "▲";
    return "=";
  }

  return (
    <div className="cp-comparativo" data-testid="comparativo-bloque">
      {/* (a) Selector de intersección intervenida por chips (una a la vez). */}
      <div className="d-flex flex-wrap gap-2 mb-2" role="group" aria-label="Elegir intersección intervenida">
        {intervenciones.map((intervencion) => (
          <button
            key={intervencion.interseccion_id}
            type="button"
            className={`ichip ${activa === intervencion.interseccion_id ? "on" : ""}`}
            aria-pressed={activa === intervencion.interseccion_id}
            onClick={() => enElegir(intervencion.interseccion_id)}
          >
            {intervencion.interseccion_nombre}
          </button>
        ))}
      </div>

      {/* (b) Chips-leyenda de bandas — el semáforo, único color portador. */}
      <div className="d-flex flex-wrap gap-2 mb-3" aria-label="Bandas de severidad">
        {BANDAS.map((banda) => (
          <span key={banda.clave} className={claseBanda(banda.clave)}>
            {textoBanda(banda.clave)} · {banda.rango}
          </span>
        ))}
      </div>

      <div className="d-flex align-items-baseline gap-2 mb-2">
        <h3 className="h6 mb-0">Comparativo de la intervención</h3>
        <span className="cp-pill cp-pill-simulado">DATOS SIMULADOS</span>
      </div>

      {/* (c) DUELO de cifras titulares — sin gráfico (sketch 009). WR-06:
          la cifra después en teal SOLO con mejora; sin banda derivada en
          el cliente. */}
      <div className="duelo d-flex flex-wrap align-items-center justify-content-center gap-3">
        <div className="lado text-center">
          <div className="etq">PET mínimo · 4 semanas antes</div>
          {/* WR-06: SIN banda derivada en el cliente — los umbrales viven en
              BD (D-16) y derivar 1/3 aquí colorearía contra la configuración
              vigente del admin (regla IN-04/C-2). El color de banda vive en
              los chips-leyenda y la tabla de conteos, ambos SERVIDOS. */}
          <div className="pet">
            {datos.pet_minimo_antes === null ? "—" : formatoPet(datos.pet_minimo_antes)}
          </div>
        </div>
        <span className="flecha" aria-hidden="true">
          →
        </span>
        <div className="lado text-center">
          <div className="etq">PET mínimo · 4 semanas después</div>
          {/* WR-06: la única regla de color del duelo es la del sketch
              bloqueado — teal SOLO con mejora real entre cifras SERVIDAS;
              sin mejora, la cifra no lleva color de banda (el color de banda
              nunca indica si el cambio es bueno). */}
          <div className={`pet ${!ventanaIncompleta && mejora ? "pet-mejora" : ""}`}>
            {ventanaIncompleta
              ? "Pendiente"
              : datos.pet_minimo_despues === null
                ? "—"
                : formatoPet(datos.pet_minimo_despues)}
          </div>
        </div>
        <OverlayTrigger
          placement="top"
          trigger={["hover", "focus"]}
          overlay={
            <Tooltip id="tooltip-duelo">
              PET mínimo de cada ventana: el evento más peligroso. Más segundos = más margen de
              reacción; más alejado de 0 es mejor.
            </Tooltip>
          }
        >
          <button type="button" className="cp-ayuda" aria-label="Qué significa el PET mínimo">
            ?
          </button>
        </OverlayTrigger>
      </div>

      {/* (d) Frase llana del impacto (banda success-soft). Ajuste 3: con la
          ventana después incompleta se reemplaza por el texto neutro — los
          parciales nunca se presentan como finales. */}
      <p className="frase-impacto mx-auto" data-testid="frase-impacto">
        {ventanaIncompleta && datos.dias_restantes !== null
          ? `El comparativo se completa cuando la ventana después cumpla 4 semanas; faltan ${datos.dias_restantes} días.`
          : fraseImpacto()}
      </p>

      {/* (d-bis) Ajuste 3: línea destacada de críticos — la cifra titular
          servida por el backend (el cliente nunca deriva conteos). Con la
          ventana incompleta: "Pendiente"; sin % computable (null), sin el
          paréntesis porcentual. */}
      <p className="linea-criticos mx-auto" data-testid="linea-criticos">
        {ventanaIncompleta
          ? "Eventos críticos: Pendiente"
          : datos.disminucion_criticos_pct === null
            ? `Eventos críticos: ${datos.criticos_antes} → ${datos.criticos_despues}`
            : `Eventos críticos: ${datos.criticos_antes} → ${datos.criticos_despues} (−${datos.disminucion_criticos_pct} %)`}
      </p>

      {/* (e) Aviso honesto D-13 — el dato parcial se muestra, nunca se oculta. */}
      {!datos.ventana_completa && datos.dias_restantes !== null && (
        <div className="aviso-parcial mx-auto" role="status" data-testid="aviso-parcial">
          La ventana “después” aún no cumple las 4 semanas (faltan{" "}
          {datos.dias_restantes} días desde la fecha real de ejecución,{" "}
          {datos.fecha_real}): los datos parciales se muestran con honestidad.
        </div>
      )}

      {/* (f) Tabla de conteos por banda con tendencia NEUTRA. */}
      <div className="table-responsive mx-auto conteos-wrap">
        <table className="cp-tabla w-100" data-testid="tabla-conteos">
          <thead>
            <tr>
              <th scope="col">Banda</th>
              <th scope="col">4 sem antes</th>
              <th scope="col">4 sem después</th>
              <th scope="col">Tendencia</th>
            </tr>
          </thead>
          <tbody>
            {BANDAS.map((banda) => (
              <tr key={banda.clave}>
                <td>
                  <span className={claseBanda(banda.clave)}>{textoBanda(banda.clave)}</span>
                </td>
                <td>{datos.conteos_antes[banda.clave] ?? 0}</td>
                <td>{ventanaIncompleta ? "Pendiente" : (datos.conteos_despues[banda.clave] ?? 0)}</td>
                <td className="tendencia">{ventanaIncompleta ? "—" : tendencia(banda.clave)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <p className="cp-hint">
          La tendencia compara el número de eventos por banda entre las dos
          ventanas — el color de la banda NUNCA indica si el cambio es bueno.
        </p>
      </div>

      {/* (g) Notas al pie SIEMPRE presentes. */}
      <p className="cp-hint text-center mb-0" data-testid="notas-pie">
        {/* IN-08: las 4 fechas de ventana se formatean es-CO con el util
            central — no ISO crudo, igual que todas las demás fechas. */}
        {formatoFechaHora(`${datos.ventana_antes_inicio}T00:00:00`)} –{" "}
        {formatoFechaHora(`${datos.ventana_antes_fin}T00:00:00`)} (antes) vs.{" "}
        {formatoFechaHora(`${datos.ventana_despues_inicio}T00:00:00`)} –{" "}
        {formatoFechaHora(`${datos.ventana_despues_fin}T00:00:00`)} (después),
        alrededor de la fecha real de ejecución.
        <br />
        Umbrales de bandas configurables por administración.{" "}
        <span className="cp-pill cp-pill-simulado">DATOS SIMULADOS</span>
      </p>
    </div>
  );
}
