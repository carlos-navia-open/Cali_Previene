/**
 * Cliente fetch tipado (sin axios — retirado por RESEARCH, fetch nativo basta).
 * Contratos de `backend/app/schemas/api.py` con los códigos de éxito fijados
 * por el plan 01-02: POST cargar → 201 · DELETE purgar → 200 ·
 * POST recargar → 200 · GET estado → 200.
 */

export interface UltimaIngesta {
  fecha_ingesta: string;
  fuente: string;
  total_eventos: number;
  exito: boolean;
}

export interface EstadoIngesta {
  total_eventos: number;
  periodo_inicio: string | null;
  periodo_fin: string | null;
  fuente: string | null;
  es_simulado: boolean;
  ultima_ingesta: UltimaIngesta | null;
}

export class ErrorApi extends Error {
  readonly estado: number;

  constructor(mensaje: string, estado: number) {
    super(mensaje);
    this.name = "ErrorApi";
    this.estado = estado;
  }
}

async function procesar<T>(respuesta: Response): Promise<T> {
  if (!respuesta.ok) {
    let detalle = `Error ${respuesta.status}`;
    try {
      const cuerpo = (await respuesta.json()) as { detail?: string };
      if (cuerpo.detail) detalle = cuerpo.detail;
    } catch {
      // cuerpo sin JSON: usar el mensaje genérico
    }
    throw new ErrorApi(detalle, respuesta.status);
  }
  return (await respuesta.json()) as T;
}

/** GET /api/admin/ingesta/estado — resumen D-20. */
export async function obtenerEstadoIngesta(): Promise<EstadoIngesta> {
  const respuesta = await fetch("/api/admin/ingesta/estado");
  return procesar<EstadoIngesta>(respuesta);
}

/** POST /api/admin/ingesta — cargar datos de la fuente configurada (201). */
export async function cargarDatosDemostracion(): Promise<EstadoIngesta> {
  const respuesta = await fetch("/api/admin/ingesta", { method: "POST" });
  return procesar<EstadoIngesta>(respuesta);
}

/** DELETE /api/admin/ingesta — purgar datos simulados (200). */
export async function purgarDatosSimulados(): Promise<EstadoIngesta> {
  const respuesta = await fetch("/api/admin/ingesta", { method: "DELETE" });
  return procesar<EstadoIngesta>(respuesta);
}

/** POST /api/admin/ingesta/recargar — purgar + cargar en una llamada (200). */
export async function recargarDatosSimulados(): Promise<EstadoIngesta> {
  const respuesta = await fetch("/api/admin/ingesta/recargar", { method: "POST" });
  return procesar<EstadoIngesta>(respuesta);
}
