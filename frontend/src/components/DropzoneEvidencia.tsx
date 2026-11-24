import { useRef, useState } from "react";
import type { ChangeEvent, DragEvent } from "react";

interface DropzoneEvidenciaProps {
  /** Archivos actuales (los File objects viven en el PADRE — Pitfall 8). */
  archivos: File[];
  /** Callbacks props-only (patrón TarjetaRecomendacion). */
  enAgregar: (archivos: File[]) => void;
  enQuitar: (indice: number) => void;
  /** Mensaje de validación cliente (UX — la real es server-side). */
  error?: string | null;
}

/**
 * Dropzone de evidencia propia (sketch 008 bloqueado — SIN librería):
 * botón real accesible por teclado + drag&drop nativo + input file oculto
 * con aria-label. Los chips de archivos viven en el componente PADRE para
 * que un fallo de red no los pierda (WR-03/Pitfall 8).
 */
export default function DropzoneEvidencia({ archivos, enAgregar, enQuitar, error }: DropzoneEvidenciaProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [arrastrando, setArrastrando] = useState(false);

  function agregarDeLista(lista: FileList | null) {
    if (lista === null || lista.length === 0) return;
    enAgregar(Array.from(lista));
  }

  function alSoltar(evento: DragEvent<HTMLButtonElement>) {
    evento.preventDefault();
    setArrastrando(false);
    agregarDeLista(evento.dataTransfer?.files ?? null);
  }

  function alElegir(evento: ChangeEvent<HTMLInputElement>) {
    agregarDeLista(evento.target.files);
    evento.target.value = ""; // re-elegir el mismo archivo dispara change otra vez
  }

  return (
    <div>
      <button
        type="button"
        className={`dropzone w-100 ${arrastrando ? "dropzone-activa" : ""}`}
        onDragOver={(e) => {
          e.preventDefault();
          setArrastrando(true);
        }}
        onDragLeave={() => setArrastrando(false)}
        onDrop={alSoltar}
        onClick={() => inputRef.current?.click()}
        aria-label="Agregar fotos de la intervención y documento oficial"
      >
        <span aria-hidden="true" className="dropzone-ico">⬆</span>
        <span>
          Arrastra aquí las fotos de la intervención (mínimo 1) y el documento
          oficial si aplica
        </span>
      </button>
      <input
        ref={inputRef}
        type="file"
        multiple
        accept="image/*,.pdf"
        hidden
        aria-label="Agregar fotos de la intervención y documento oficial"
        onChange={alElegir}
      />
      {error && (
        <p className="cp-error-campo" role="alert">
          {error}
        </p>
      )}
      {archivos.length > 0 && (
        <ul className="chips-archivos d-flex flex-wrap gap-2 mt-2 ps-0">
          {archivos.map((archivo, indice) => (
            <li key={`${archivo.name}-${indice}`} className="archivo chip-archivo">
              {archivo.type.startsWith("image/") ? (
                <img
                  src={URL.createObjectURL(archivo)}
                  alt=""
                  width={28}
                  height={28}
                  className="rounded"
                  onLoad={(e) => {
                    // Revocar el object URL tras renderizar (sin fugas).
                    URL.revokeObjectURL((e.target as HTMLImageElement).src);
                  }}
                />
              ) : (
                <span aria-hidden="true">📄</span>
              )}
              <span className="chip-nombre" title={archivo.name}>
                {archivo.name}
              </span>
              <button
                type="button"
                className="chip-quitar"
                aria-label={archivo.type === "application/pdf" ? "Quitar documento" : "Quitar foto"}
                onClick={() => enQuitar(indice)}
              >
                ✕
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
