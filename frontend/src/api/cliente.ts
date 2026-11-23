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
  /** Chip de decisión embebido (D-16, 03-03) — decisión VIGENTE servida por el backend. */
  estado_decision: string | null;
  decision_version: number | null;
  decision_resumen: string | null;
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
  /** D-17 (03-03): filtro rápido de pendientes — aplicado a filas Y conteo. */
  solo_sin_decision?: boolean;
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
  if (parametros.solo_sin_decision !== undefined)
    consulta.set("solo_sin_decision", String(parametros.solo_sin_decision));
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

// ---------------------------------------------------------------- detalle del evento (03-02/03-04)

/** Estados del caso (D-08) — espejo del Literal del backend. */
export type EstadoDecision = "decidida" | "en_curso" | "seguimiento" | "cerrada" | "anulada";

/** Ítem del catálogo de recomendaciones (REC-02 + D-14) — espejo de RecomendacionDTO. */
export interface Recomendacion {
  id: number;
  causa_probable_id: number;
  titulo: string;
  tipo_intervencion: string;
  riesgo_que_ataca: string;
  descripcion: string;
  responsable_tipico: string;
  plazo_tipico: string;
  prerrequisitos: string;
  requiere_apoyo_externo: boolean;
}

/** Causa probable del catálogo (D-11). */
export interface CausaProbable {
  id: number;
  nombre: string;
}

/** Persona del catálogo (D-09): decisores y ejecutores sin login (ADR-0002). */
export interface Persona {
  id: number;
  nombre: string;
  rol: "decision" | "ejecucion";
}

/** Decisión registrada (D-06) — respuesta del POST (espejo de DecisionDTO). */
export interface Decision {
  id: number;
  evento_id: number;
  version: number;
  estado: EstadoDecision;
  estado_etiqueta: string;
  recomendacion_id: number | null;
  /** IN-04: título resuelto por el backend (C-2) para el historial. */
  recomendacion_titulo: string | null;
  texto_final: string | null;
  responsable_id: number;
  registrado_por_id: number;
  apoyo_externo: string | null;
  fecha_objetivo: string | null;
  fecha_registro: string;
}

/**
 * Fila de la memoria de decisión — ESPEJO EXACTO de DecisionListaDTO
 * (contrato C-2 de 03-01): interseccion_nombre, evento_fecha_hora,
 * responsable_nombre y registrado_por_nombre llegan RESUELTOS por el JOIN
 * del backend — el cliente NUNCA resuelve nombres ni fechas del evento.
 */
export interface DecisionFila {
  id: number;
  evento_id: number;
  version: number;
  estado: EstadoDecision;
  estado_etiqueta: string;
  interseccion_id: number;
  interseccion_nombre: string;
  evento_fecha_hora: string;
  recomendacion_id: number | null;
  recomendacion_titulo: string | null;
  texto_final: string | null;
  apoyo_externo: string | null;
  fecha_objetivo: string | null;
  fecha_registro: string;
  responsable_id: number;
  responsable_nombre: string;
  registrado_por_id: number;
  registrado_por_nombre: string;
}

/** Página de la memoria de decisión (filtros + paginación, C-2). */
export interface DecisionLista {
  total: number;
  offset: number;
  limit: number;
  decisiones: DecisionFila[];
}

/**
 * Estados VIGENTES en Fase 3 para el filtro de la memoria (D-08: el enum
 * completo se activa en Fase 4) — constante espejo documentada (patrón
 * FRANJAS): las opciones del select se construyen DESDE AQUÍ, no como
 * literales sueltos en la página (hallazgo de revisión de 03-05).
 */
export const ESTADOS_DECISION_FILTRO = [
  { valor: "decidida", etiqueta: "Decidida" },
  { valor: "anulada", etiqueta: "Anulada" },
] as const;

/**
 * Detalle completo de la pantalla /evento/:id (D-02/D-04) — espejo de
 * DetalleEventoDTO. Patrón C-2: interseccion_nombre, franja y nombres de
 * actores llegan YA RESUELTOS por el backend (el front NUNCA resuelve
 * nombres ni deriva franjas — encabezado bloqueado del UI-SPEC 269/272).
 */
export interface DetalleEvento {
  id: number;
  interseccion_id: number;
  interseccion_nombre: string;
  fecha_hora: string;
  franja: FranjaValor;
  pet_segundos: number;
  actor_principal_id: number;
  actor_principal_nombre: string;
  actor_secundario_id: number | null;
  actor_secundario_nombre: string | null;
  es_simulado: boolean;
  video_url: string | null;
  fuente: string;
  banda: Banda;
  criterio: string;
  recurrencia_critica: number;
  periodo: string;
  limitaciones: string;
  causa_sugerida: CausaProbable | null;
  recomendaciones: Recomendacion[];
  decisiones: Decision[];
}

/** Cuerpo del POST de decisiones (D-06; anulación C-1: solo estado). */
export interface DatosDecision {
  estado: EstadoDecision;
  recomendacion_id?: number | null;
  /** WR-02: causa marcada en la pantalla — el backend valida la coherencia. */
  causa_id?: number | null;
  texto_final?: string | null;
  responsable_id?: number | null;
  registrado_por_id?: number | null;
  apoyo_externo?: string | null;
  fecha_objetivo?: string | null;
}

/** GET /api/eventos/{id}[?causa_id=X] — detalle del evento (03-02). */
export async function obtenerDetalleEvento(id: number, causaId?: number): Promise<DetalleEvento> {
  const consulta = causaId !== undefined ? `?causa_id=${causaId}` : "";
  const respuesta = await pedir(`/api/eventos/${id}${consulta}`);
  return procesar<DetalleEvento>(respuesta);
}

/** GET /api/causas — catálogo completo de causas para los chips (03-02). */
export async function obtenerCausas(): Promise<CausaProbable[]> {
  const respuesta = await pedir("/api/causas");
  return procesar<CausaProbable[]>(respuesta);
}

/** GET /api/personas[?rol=] — decisores y ejecutores (D-09). */
export async function obtenerPersonas(rol?: Persona["rol"]): Promise<Persona[]> {
  const consulta = rol ? `?rol=${rol}` : "";
  const respuesta = await pedir(`/api/personas${consulta}`);
  return procesar<Persona[]>(respuesta);
}

/** POST /api/eventos/{id}/decisiones — registra la decisión (201; C-1: anulación = {estado:"anulada"}). */
export async function registrarDecision(eventoId: number, datos: DatosDecision): Promise<Decision> {
  const respuesta = await pedir(`/api/eventos/${eventoId}/decisiones`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(datos),
  });
  return procesar<Decision>(respuesta);
}

/** GET /api/decisiones — memoria de decisión con filtros (C-2, D-15). */
export interface FiltrosDecisiones {
  responsable_id?: number;
  estado?: EstadoDecision;
  interseccion_id?: number;
  offset?: number;
  limit?: number;
}

export async function listarDecisiones(filtros: FiltrosDecisiones = {}): Promise<DecisionLista> {
  const consulta = new URLSearchParams();
  if (filtros.responsable_id !== undefined)
    consulta.set("responsable_id", String(filtros.responsable_id));
  if (filtros.estado !== undefined) consulta.set("estado", filtros.estado);
  if (filtros.interseccion_id !== undefined)
    consulta.set("interseccion_id", String(filtros.interseccion_id));
  if (filtros.offset !== undefined) consulta.set("offset", String(filtros.offset));
  if (filtros.limit !== undefined) consulta.set("limit", String(filtros.limit));
  const cadena = consulta.toString();
  const respuesta = await pedir(`/api/decisiones${cadena ? `?${cadena}` : ""}`);
  return procesar<DecisionLista>(respuesta);
}
