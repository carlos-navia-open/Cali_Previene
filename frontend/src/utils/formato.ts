/**
 * Formateadores es-CO centralizados (D-14, Pitfall 5): cifras con coma
 * decimal y unidad, fechas "12 oct 2026 · 17:42". Nada de
 * `String(pet).replace(".", ",")` ad-hoc — Intl maneja los separadores.
 */

const cifras = new Intl.NumberFormat("es-CO", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

/** PET con coma decimal y unidad: 0.74 → "0,74 s". */
export function formatoPet(pet: number): string {
  return `${cifras.format(pet)} s`;
}

/** Fecha y hora: "12 oct 2026 · 17:42" (24 h). */
export function formatoFechaHora(iso: string): string {
  const fecha = new Date(iso);
  const dia = new Intl.DateTimeFormat("es-CO", {
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(fecha);
  const hora = new Intl.DateTimeFormat("es-CO", {
    hour: "2-digit",
    minute: "2-digit",
    // IN-06: h23 explícito — la medianoche es "00:xx" en todos los motores
    // (la franja noche incluye 00:00–05:59, así que la hora 0 existe).
    hourCycle: "h23",
  }).format(fecha);
  return `${dia} · ${hora}`;
}

export type Banda = "critico" | "alto" | "moderado";

/**
 * Mapea el campo `banda` recibido del BACKEND a su clase CSS de pill.
 * SOLO mapea — NUNCA deriva una banda desde el PET en el navegador: la
 * regla de severidad vive únicamente en el backend (decisión de stack).
 */
export function claseBanda(banda: Banda): string {
  switch (banda) {
    case "critico":
      return "cp-pill cp-pill-critico";
    case "alto":
      return "cp-pill cp-pill-alto";
    default:
      return "cp-pill cp-pill-moderado";
  }
}

/** Texto de la pill de severidad (D-14: crítico/alto/moderado). */
export function textoBanda(banda: Banda): string {
  switch (banda) {
    case "critico":
      return "Crítico";
    case "alto":
      return "Alto";
    default:
      return "Moderado";
  }
}

/** Etiqueta en español del valor de franja servido por el backend. */
export function etiquetaFranja(franja: string): string {
  switch (franja) {
    case "manana":
      return "mañana";
    case "tarde":
      return "tarde";
    default:
      return "noche";
  }
}
