import { useState } from "react";
import type { Persona, Recomendacion } from "../api/cliente";

interface FormularioDecisionProps {
  ejecutores: Persona[];
  decisores: Persona[];
  recomendacionElegida: Recomendacion | null;
  enviando: boolean;
  enRegistrar: (datos: { responsableId: number; registradoPorId: number; textoFinal: string; apoyoExterno: string; fechaObjetivo: string | null }) => void;
  enVolverSinGuardar: () => void;
}

/**
 * Formulario de decisión (D-06/D-09/D-10, paso 3 del sketch 004): SIN
 * prellenado — los valores típicos del catálogo son solo referencia
 * informativa (hint del plazo). Hallazgo UAT fase 03 (test 1): ejecutores y
 * decisores son <select> nativos (las sugerencias del datalist salían fuera
 * de la pantalla) — enmienda el mecanismo de D-09 conservando su intención
 * (sin login, ADR-0002). Fecha objetivo tipo=date, apoyo externo opcional y
 * pill solo lectura del estado inicial (D-08). Validación: recomendación
 * (tarjeta o texto) y responsable requeridos; mensajes bajo el campo.
 */
export default function FormularioDecision({
  ejecutores,
  decisores,
  recomendacionElegida,
  enviando,
  enRegistrar,
  enVolverSinGuardar,
}: FormularioDecisionProps) {
  const [responsable, setResponsable] = useState("");
  const [registradoPor, setRegistradoPor] = useState("");
  const [fechaObjetivo, setFechaObjetivo] = useState("");
  const [textoFinal, setTextoFinal] = useState("");
  const [apoyoExterno, setApoyoExterno] = useState("");
  const [errores, setErrores] = useState<{
    responsable?: string;
    registradoPor?: string;
    contenido?: string;
  }>({});

  function registrar() {
    const nuevosErrores: typeof errores = {};
    // Hallazgo UAT fase 03 (test 1): los datalists nativos abrían sus
    // sugerencias FUERA de la pantalla (el navegador no las reposiciona) y
    // permitían texto libre que WR-05 luego rechazaba. Con <select> el
    // catálogo SIEMPRE se ve dentro del viewport y el valor siempre es
    // válido — enmienda el mecanismo de D-09 conservando su intención.
    const idResponsable = ejecutores.find((p) => p.nombre === responsable)?.id;
    const idRegistrador = decisores.find((p) => p.nombre === registradoPor)?.id;
    if (!idResponsable) nuevosErrores.responsable = "Indique quién ejecutará la decisión.";
    if (registradoPor.trim() !== "" && !idRegistrador) {
      nuevosErrores.registradoPor = "Quien registra debe ser una persona del catálogo.";
    }
    if (!recomendacionElegida && textoFinal.trim() === "") {
      nuevosErrores.contenido =
        "Elija una recomendación del catálogo o escriba una recomendación libre.";
    }
    setErrores(nuevosErrores);
    if (Object.keys(nuevosErrores).length > 0 || !idResponsable) return;

    enRegistrar({
      responsableId: idResponsable,
      registradoPorId: idRegistrador ?? idResponsable,
      textoFinal: textoFinal.trim(),
      apoyoExterno: apoyoExterno.trim(),
      fechaObjetivo: fechaObjetivo || null,
    });
  }

  return (
    <div className="cp-form-decision">
      <div className="cp-form-grid">
        <div>
          <label htmlFor="responsable-ejecucion">Responsable de la ejecución</label>
          <select
            id="responsable-ejecucion"
            value={responsable}
            onChange={(e) => setResponsable(e.target.value)}
            aria-invalid={Boolean(errores.responsable)}
          >
            <option value="">Seleccione…</option>
            {ejecutores.map((p) => (
              <option key={p.id} value={p.nombre}>
                {p.nombre}
              </option>
            ))}
          </select>
          {recomendacionElegida ? (
            <p className="cp-hint">Plazo típico de la recomendación elegida: {recomendacionElegida.plazo_tipico}.</p>
          ) : (
            <p className="cp-hint">Quien ejecutará la intervención en el caso.</p>
          )}
          {errores.responsable && <p className="cp-error-campo">{errores.responsable}</p>}
        </div>
        <div>
          <label htmlFor="fecha-objetivo">Fecha objetivo</label>
          <input
            id="fecha-objetivo"
            type="date"
            value={fechaObjetivo}
            onChange={(e) => setFechaObjetivo(e.target.value)}
          />
        </div>
        <div>
          <label htmlFor="registrado-por">Decisión registrada por</label>
          <select
            id="registrado-por"
            value={registradoPor}
            onChange={(e) => setRegistradoPor(e.target.value)}
            aria-invalid={Boolean(errores.registradoPor)}
          >
            <option value="">Seleccione… (opcional)</option>
            {decisores.map((p) => (
              <option key={p.id} value={p.nombre}>
                {p.nombre}
              </option>
            ))}
          </select>
          {/* Hint explícito del fallback si el campo queda vacío. */}
          {errores.registradoPor ? (
            <p className="cp-error-campo">{errores.registradoPor}</p>
          ) : (
            <p className="cp-hint">
              Si se deja vacío, se registrará a nombre del responsable de ejecución.
            </p>
          )}
        </div>
        <div>
          <label htmlFor="apoyo-externo">Apoyo externo (opcional)</label>
          <input
            id="apoyo-externo"
            value={apoyoExterno}
            onChange={(e) => setApoyoExterno(e.target.value)}
            placeholder="Nombre, cargo e institución — ej.: Secretaría de Infraestructura"
          />
          <p className="cp-hint">
            Institución o persona externa que apoya la ejecución, distinta del responsable principal.
          </p>
        </div>
      </div>

      <span className="cp-pill cp-estado-inicial">● Decidida — pendiente de ejecución</span>
      <p className="cp-hint">El seguimiento y el cierre del caso se registran en la fase de ejecución.</p>

      <label htmlFor="texto-final">Ajustar la recomendación elegida o escribir una libre</label>
      <textarea
        id="texto-final"
        rows={3}
        value={textoFinal}
        onChange={(e) => setTextoFinal(e.target.value)}
        aria-invalid={Boolean(errores.contenido)}
      />
      <p className="cp-hint">Puede ajustar la recomendación elegida o escribir una completamente nueva.</p>
      {errores.contenido && <p className="cp-error-campo">{errores.contenido}</p>}

      <div className="cp-form-acciones">
        <button type="button" className="btn btn-secondary" onClick={enVolverSinGuardar}>
          Volver sin guardar
        </button>
        <button type="button" className="cp-btn-registrar" disabled={enviando} onClick={registrar}>
          Registrar decisión
        </button>
      </div>
    </div>
  );
}
