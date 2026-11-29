/**
 * Modal de alta/edición de recomendación del catálogo (Fase 5, D-04/D-13;
 * sketch 012 — patrón EXACTO de ModalUsuario: modal controlado por props,
 * aria-labelledby, foco al primer campo al abrir y devuelto al cerrar, WR-03).
 *
 * La causa llega deshabilitada en edición: la causa de una recomendación
 * existente NO se reasigna (se crea una nueva) — evita romper el patrón de
 * sugerencias REC-01. Título y descripción obligatorios: sin ellos el botón
 * "Guardar" no envía (validación nativa required del formulario).
 */
import { Button, Form, Modal } from "react-bootstrap";
import { useEffect, useRef } from "react";
import type { CausaProbable, DatosRecomendacion } from "../api/cliente";

interface ModalCatalogoProps {
  abierto: boolean;
  /** "alta" crea (con selector de causa); "edicion" edita (causa fija). */
  modo: "alta" | "edicion";
  causas: CausaProbable[];
  datos: DatosRecomendacion | null;
  ocupado: boolean;
  mensajeError: string | null;
  enGuardar: (datos: DatosRecomendacion) => void;
  enCancelar: () => void;
}

export default function ModalCatalogo({
  abierto,
  modo,
  causas,
  datos,
  ocupado,
  mensajeError,
  enGuardar,
  enCancelar,
}: ModalCatalogoProps) {
  const refTitulo = useRef<HTMLInputElement | null>(null);
  const botonQueAbrio = useRef<HTMLElement | null>(null);

  // WR-03: foco al primer campo al abrir; devuelto al botón que abrió el
  // modal SOLO cuando cierra de verdad (el re-render del padre no roba foco).
  useEffect(() => {
    if (!abierto) return;
    botonQueAbrio.current = document.activeElement as HTMLElement;
    refTitulo.current?.focus();
    return () => {
      botonQueAbrio.current?.focus();
    };
  }, [abierto]);

  function enviar(evento: React.FormEvent): void {
    evento.preventDefault();
    const formulario = evento.currentTarget as HTMLFormElement;
    const cuerpo = new FormData(formulario);
    const causaId = Number(cuerpo.get("causa_probable_id") ?? 0);
    enGuardar({
      // En edición la causa no viaja: el backend no la reasigna.
      ...(modo === "alta" ? { causa_probable_id: causaId } : {}),
      titulo: String(cuerpo.get("titulo") ?? "").trim(),
      tipo_intervencion: String(cuerpo.get("tipo_intervencion") ?? "").trim(),
      riesgo_que_ataca: String(cuerpo.get("riesgo_que_ataca") ?? "").trim(),
      descripcion: String(cuerpo.get("descripcion") ?? "").trim(),
      responsable_tipico: String(cuerpo.get("responsable_tipico") ?? "").trim(),
      plazo_tipico: String(cuerpo.get("plazo_tipico") ?? "").trim(),
      prerrequisitos: String(cuerpo.get("prerrequisitos") ?? "").trim(),
      requiere_apoyo_externo: cuerpo.get("requiere_apoyo_externo") === "on",
    });
  }

  const titulo = modo === "alta" ? "Nueva recomendación" : "Editar recomendación";

  return (
    <Modal
      show={abierto}
      onHide={enCancelar}
      centered
      aria-labelledby="titulo-modal-catalogo"
    >
      <form onSubmit={enviar}>
        <Modal.Header closeButton>
          <Modal.Title id="titulo-modal-catalogo">{titulo}</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          {modo === "alta" && (
            <Form.Group controlId="modal-catalogo-causa" className="mb-3">
              <Form.Label>Causa probable</Form.Label>
              <Form.Select
                name="causa_probable_id"
                defaultValue={datos?.causa_probable_id ?? causas[0]?.id ?? ""}
                required
              >
                {causas.map((causa) => (
                  <option key={causa.id} value={causa.id}>
                    {causa.nombre}
                  </option>
                ))}
              </Form.Select>
              <Form.Text className="text-body-secondary">
                Las sugerencias del evento usan la causa marcada: la
                recomendación se muestra solo en los casos con esta causa.
              </Form.Text>
            </Form.Group>
          )}
          {modo === "edicion" && (
            <Form.Group controlId="modal-catalogo-causa-fija" className="mb-3">
              <Form.Label>Causa probable</Form.Label>
              <Form.Select
                defaultValue={datos?.causa_probable_id ?? ""}
                disabled
              >
                <option value={datos?.causa_probable_id ?? ""}>
                  {causas.find((c) => c.id === datos?.causa_probable_id)?.nombre ?? "—"}
                </option>
              </Form.Select>
              <Form.Text className="text-body-secondary">
                La causa no se cambia: si corresponde a otra, cree una
                recomendación nueva.
              </Form.Text>
            </Form.Group>
          )}
          <Form.Group controlId="modal-catalogo-titulo" className="mb-3">
            <Form.Label>Título</Form.Label>
            <Form.Control
              ref={refTitulo}
              name="titulo"
              type="text"
              defaultValue={datos?.titulo ?? ""}
              required
              maxLength={150}
              autoComplete="off"
            />
          </Form.Group>
          <Form.Group controlId="modal-catalogo-tipo" className="mb-3">
            <Form.Label>Tipo de intervención</Form.Label>
            <Form.Control
              name="tipo_intervencion"
              type="text"
              defaultValue={datos?.tipo_intervencion ?? ""}
              maxLength={80}
              autoComplete="off"
            />
          </Form.Group>
          <Form.Group controlId="modal-catalogo-riesgo" className="mb-3">
            <Form.Label>Riesgo que ataca</Form.Label>
            <Form.Control
              name="riesgo_que_ataca"
              type="text"
              defaultValue={datos?.riesgo_que_ataca ?? ""}
              maxLength={300}
              autoComplete="off"
            />
          </Form.Group>
          <Form.Group controlId="modal-catalogo-descripcion" className="mb-3">
            <Form.Label>Descripción</Form.Label>
            <Form.Control
              as="textarea"
              name="descripcion"
              rows={3}
              defaultValue={datos?.descripcion ?? ""}
              required
              maxLength={1000}
            />
            <Form.Text className="text-body-secondary">
              En lenguaje claro, sin términos técnicos: la leerá la funcionaria
              que atiende el caso.
            </Form.Text>
          </Form.Group>
          <Form.Group controlId="modal-catalogo-responsable" className="mb-3">
            <Form.Label>Responsable típico</Form.Label>
            <Form.Control
              name="responsable_tipico"
              type="text"
              defaultValue={datos?.responsable_tipico ?? ""}
              maxLength={150}
              autoComplete="off"
            />
          </Form.Group>
          <Form.Group controlId="modal-catalogo-plazo" className="mb-3">
            <Form.Label>Plazo típico</Form.Label>
            <Form.Control
              name="plazo_tipico"
              type="text"
              defaultValue={datos?.plazo_tipico ?? ""}
              maxLength={80}
              autoComplete="off"
            />
          </Form.Group>
          <Form.Group controlId="modal-catalogo-prerrequisitos" className="mb-3">
            <Form.Label>Prerrequisitos</Form.Label>
            <Form.Control
              name="prerrequisitos"
              type="text"
              defaultValue={datos?.prerrequisitos ?? ""}
              maxLength={300}
              autoComplete="off"
            />
          </Form.Group>
          <Form.Check
            id="modal-catalogo-apoyo"
            name="requiere_apoyo_externo"
            type="checkbox"
            label="Requiere apoyo de otra institución"
            defaultChecked={datos?.requiere_apoyo_externo ?? false}
          />
          {mensajeError && (
            <div className="alert alert-danger mt-3 mb-0" role="alert">
              {mensajeError}
            </div>
          )}
        </Modal.Body>
        <Modal.Footer>
          <Button variant="outline-secondary" onClick={enCancelar} disabled={ocupado}>
            Cancelar
          </Button>
          <Button variant="primary" type="submit" disabled={ocupado}>
            Guardar
          </Button>
        </Modal.Footer>
      </form>
    </Modal>
  );
}
