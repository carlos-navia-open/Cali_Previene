import { Alert, Container, Spinner } from "react-bootstrap";
import { useCallback, useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import BloqueComparativo from "../components/Comparativo";
import {
  Comparativo,
  ComparativoResumen,
  ErrorApi,
  obtenerComparativo,
  obtenerIntervenciones,
} from "../api/cliente";

/**
 * Vista del comparativo /comparativos (S-09 = "ambos": vista aparte + bloque
 * embebido en /evento/:id con el MISMO componente — sketch 009).
 *
 * Carga las intervenciones y el comparativo de la intersección activa.
 * Un 404 del comparativo (enlace viejo tras un reset — la intersección no
 * tiene intervenciones) se trata como EMPTY STATE con el copy bloqueado,
 * NO como error de red (hallazgo LOW de revisión).
 */
export default function Comparativos() {
  const [parametros] = useSearchParams();
  const interseccionContextual = parametros.get("interseccion_id");

  const [intervenciones, setIntervenciones] = useState<ComparativoResumen[] | null>(null);
  const [activa, setActiva] = useState<number | null>(null);
  const [datos, setDatos] = useState<Comparativo | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [sinIntervenciones, setSinIntervenciones] = useState(false);

  const cargarComparativo = useCallback(async (interseccionId: number) => {
    setError(null);
    setDatos(null);
    try {
      const comparativo = await obtenerComparativo(interseccionId);
      setDatos(comparativo);
    } catch (e) {
      if (e instanceof ErrorApi && e.estado === 404) {
        // Enlace viejo tras un reset: empty state, no error de red.
        setSinIntervenciones(true);
        return;
      }
      setError("No se pudo cargar el comparativo. Compruebe su conexión e inténtelo de nuevo.");
    }
  }, []);

  useEffect(() => {
    let cancelado = false;
    (async () => {
      setError(null);
      setSinIntervenciones(false);
      try {
        const lista = await obtenerIntervenciones();
        if (cancelado) return;
        setIntervenciones(lista);
        if (lista.length === 0) {
          setSinIntervenciones(true);
          return;
        }
        // Preselección: intersección contextual (entrada desde el caso) o la
        // única disponible (o la primera).
        const inicial =
          interseccionContextual !== null && lista.some((i) => i.interseccion_id === Number(interseccionContextual))
            ? Number(interseccionContextual)
            : lista.length === 1
              ? lista[0].interseccion_id
              : lista[0].interseccion_id;
        setActiva(inicial);
        await cargarComparativo(inicial);
      } catch {
        if (cancelado) return;
        setError("No se pudo cargar el comparativo. Compruebe su conexión e inténtelo de nuevo.");
      }
    })();
    return () => {
      cancelado = true;
    };
  }, [cargarComparativo, interseccionContextual]);

  function elegir(interseccionId: number) {
    setActiva(interseccionId);
    setSinIntervenciones(false);
    void cargarComparativo(interseccionId);
  }

  return (
    <Container fluid="lg">
      <h1 className="h4 mb-1">Comparativos</h1>
      <p className="text-body-secondary small">
        El antes/después de cada intersección intervenida: bandas de severidad y
        PET mínimo de las ventanas de 4 semanas.
      </p>

      {error && (
        <Alert variant="danger">
          {error}
          <div className="d-flex gap-2 mt-2">
            <button
              type="button"
              className="btn btn-outline-secondary btn-sm"
              onClick={() => activa !== null && void cargarComparativo(activa)}
            >
              Reintentar
            </button>
            <button type="button" className="btn btn-outline-secondary btn-sm" onClick={() => (window.location.href = "/")}>
              Volver al tablero
            </button>
          </div>
        </Alert>
      )}

      {!error && intervenciones === null && (
        <div>
          <Spinner animation="border" size="sm" aria-hidden="true" /> Cargando comparativo…
        </div>
      )}

      {!error && sinIntervenciones && (
        <Alert variant="info" data-testid="comparativo-empty">
          <strong>Todavía no hay intervenciones ejecutadas.</strong> El comparativo
          aparece cuando un caso pasa a seguimiento: la ventana “después” arranca
          con la fecha real de ejecución.
        </Alert>
      )}

      {!error && intervenciones !== null && intervenciones.length > 0 && !sinIntervenciones && (
        <BloqueComparativo
          intervenciones={intervenciones}
          activa={activa}
          enElegir={elegir}
          datos={datos}
        />
      )}
    </Container>
  );
}
