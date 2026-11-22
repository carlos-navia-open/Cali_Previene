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

import type { Banda } from "../utils/formato";

/** Franjas horarias del contrato (D-10) — espejo del Literal del backend. */
export const FRANJAS = ["manana", "tarde", "noche"] as const;

export type FranjaValor = (typeof FRANJAS)[number];

/** Una fila del tablero: el evento + los datos que calcula el motor (D-01). */
export interface Prioridad {
  id: number;
  rank: number;
  pet_segundos: number;
  /** Banda calculada en el BACKEND (nunca derivada en el navegador, IN-04). */
  banda: Banda;
  interseccion_id: number;
  actor_principal_id: number;
  actor_secundario_id: number | null;
  es_actor_prioritario: boolean;
  recurrencia_critica: number;
  fecha_hora: string;
  es_simulado: boolean;
  video_url: string | null;
  /** Explicación auditable (PRIOR-02, D-13) — sin confianza calculada (D-12). */
  fuente: string;
  periodo: string;
  criterio: string;
  limitaciones: string;
}

/** Mismo contrato total/offset/limit de la API de eventos. */
export interface PaginaPrioridades {
  total: number;
  offset: number;
  limit: number;
  prioridades: Prioridad[];
}

/** Mes con eventos para el selector (D-09); etiqueta es-CO servida por el backend. */
export interface Periodo {
  anio: number;
  mes: number;
  etiqueta: string;
}

/** Intersección del catálogo (D-15) para filtros y resolución de nombres. */
export interface InterseccionCatalogo {
  id: number;
  nombre: string;
}

/** Actor vial del catálogo (D-15) para filtros y resolución de nombres. */
export interface ActorVialCatalogo {
  id: number;
  nombre: string;
  peso_relativo: number;
}

/** Indicadores del mes (D-16): medidas nullable — sin datos ≠ cero (D-12). */
export interface Indicadores {
  eventos_criticos: number | null;
  pet_minimo: number | null;
  interseccion_mas_critica: { id: number; nombre: string; criticos: number } | null;
  eventos_con_motociclista: number | null;
  franja_critica: { franja: string; rango: string } | null;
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

/**
 * IN-09: un fallo de red (backend caído, sin conexión) hace que `fetch`
 * lance `TypeError: Failed to fetch` — en inglés. Se envuelve para que la
 * interfaz solo muestre mensajes en español (regla de literales del proyecto).
 */
async function pedir(url: string, opciones?: RequestInit): Promise<Response> {
  try {
    return await fetch(url, opciones);
  } catch {
    throw new ErrorApi("No se pudo conectar con el servidor.", 0);
  }
}

/** GET /api/admin/ingesta/estado — resumen D-20. */
export async function obtenerEstadoIngesta(): Promise<EstadoIngesta> {
  const respuesta = await pedir("/api/admin/ingesta/estado");
  return procesar<EstadoIngesta>(respuesta);
}

/** POST /api/admin/ingesta — cargar datos de la fuente configurada (201). */
export async function cargarDatosDemostracion(): Promise<EstadoIngesta> {
  const respuesta = await pedir("/api/admin/ingesta", { method: "POST" });
  return procesar<EstadoIngesta>(respuesta);
}

/** DELETE /api/admin/ingesta — purgar datos simulados (200). */
export async function purgarDatosSimulados(): Promise<EstadoIngesta> {
  const respuesta = await pedir("/api/admin/ingesta", { method: "DELETE" });
  return procesar<EstadoIngesta>(respuesta);
}

/** POST /api/admin/ingesta/recargar — purgar + cargar en una llamada (200). */
export async function recargarDatosSimulados(): Promise<EstadoIngesta> {
  const respuesta = await pedir("/api/admin/ingesta/recargar", { method: "POST" });
  return procesar<EstadoIngesta>(respuesta);
}

/** GET /api/prioridades — prioridades del periodo ordenadas por la cascada (PRIOR-01). */
export interface ParametrosPrioridades {
  anio?: number;
  mes?: number;
  interseccion_id?: number;
  actor_id?: number;
  /** IN-04: unión de las tres franjas válidas — el backend responde 422 a otra cosa. */
  franja?: FranjaValor;
  offset?: number;
  limit?: number;
}

function construirConsulta(parametros: ParametrosPrioridades): string {
  const consulta = new URLSearchParams();
  if (parametros.anio !== undefined) consulta.set("anio", String(parametros.anio));
  if (parametros.mes !== undefined) consulta.set("mes", String(parametros.mes));
  if (parametros.interseccion_id !== undefined)
    consulta.set("interseccion_id", String(parametros.interseccion_id));
  if (parametros.actor_id !== undefined) consulta.set("actor_id", String(parametros.actor_id));
  if (parametros.franja !== undefined) consulta.set("franja", parametros.franja);
  if (parametros.offset !== undefined) consulta.set("offset", String(parametros.offset));
  if (parametros.limit !== undefined) consulta.set("limit", String(parametros.limit));
  const cadena = consulta.toString();
  return cadena ? `?${cadena}` : "";
}

export async function obtenerPrioridades(
  parametros: ParametrosPrioridades = {},
): Promise<PaginaPrioridades> {
  const respuesta = await pedir(`/api/prioridades${construirConsulta(parametros)}`);
  return procesar<PaginaPrioridades>(respuesta);
}

/** GET /api/periodos — meses con eventos, descendente (D-09). */
export async function obtenerPeriodos(): Promise<Periodo[]> {
  const respuesta = await pedir("/api/periodos");
  return procesar<Periodo[]>(respuesta);
}

/** GET /api/indicadores — resumen del mes con los MISMOS filtros de la lista (D-11). */
export async function obtenerIndicadores(
  parametros: ParametrosPrioridades = {},
): Promise<Indicadores> {
  const respuesta = await pedir(`/api/indicadores${construirConsulta(parametros)}`);
  return procesar<Indicadores>(respuesta);
}

/** GET /api/intersecciones — catálogo para filtros (D-15), sin cambios backend. */
export async function obtenerIntersecciones(): Promise<InterseccionCatalogo[]> {
  const respuesta = await pedir("/api/intersecciones");
  return procesar<InterseccionCatalogo[]>(respuesta);
}

/** GET /api/actores — catálogo para filtros (D-15), sin cambios backend. */
export async function obtenerActores(): Promise<ActorVialCatalogo[]> {
  const respuesta = await pedir("/api/actores");
  return procesar<ActorVialCatalogo[]>(respuesta);
}
