/**
 * Preferencias locales del funcionario (D-17/D-18, T-02-05): fijación de
 * intersecciones y coach-mark de primera visita, en localStorage con
 * DEGRADACIÓN SILENCIOSA — JSON malformado, storage denegado o modo privado
 * degradan al estado sin preferencia SIN excepción visible (criterio de
 * aceptación explícito para AMBAS claves).
 *
 * La fijación es un filtro rápido del navegador: NUNCA un valor de
 * autorización (T-02-05) — solo contiene IDs de intersección.
 */

const CLAVE_FIJADAS = "cp:intersecciones-fijadas";
const CLAVE_COACH = "cp:coach-visto";

/** Lee los IDs fijados; devuelve [] ante corrupto/denegado/ausente. */
export function leerFijadas(): number[] {
  try {
    const bruto = localStorage.getItem(CLAVE_FIJADAS);
    if (bruto === null) return [];
    const datos: unknown = JSON.parse(bruto);
    // T-02-05: validar que sea un array de IDs numéricos.
    if (!Array.isArray(datos)) return [];
    return datos.filter((id): id is number => typeof id === "number" && Number.isInteger(id));
  } catch {
    return [];
  }
}

/** Guarda los IDs fijados; los errores de storage se ignoran en silencio. */
export function guardarFijadas(ids: number[]): void {
  try {
    localStorage.setItem(CLAVE_FIJADAS, JSON.stringify(ids));
  } catch {
    // Storage denegado o lleno: la fijación no persiste, sin romper la vista.
  }
}

/** ¿Ya vio el coach-mark? Storage denegado/corrupto → no visto (se muestra). */
export function leerCoachVisto(): boolean {
  try {
    return localStorage.getItem(CLAVE_COACH) === "true";
  } catch {
    return false;
  }
}

/** Marca el coach-mark como visto; los errores de storage se ignoran. */
export function guardarCoachVisto(): void {
  try {
    localStorage.setItem(CLAVE_COACH, "true");
  } catch {
    // Sin persistencia: el coach-mark volverá a mostrarse, sin romper la vista.
  }
}

const CLAVE_SOLO_VENCIDOS = "cp:solo-vencidos";

/**
 * Filtro rápido "Solo vencidos" (D-10, Fase 4): persistencia con la MISMA
 * degradación silenciosa del resto de preferencias — corrupto/denegado/
 * privado degrada a false (el filtro desactivado) sin excepción visible.
 */
export function leerSoloVencidos(): boolean {
  try {
    return localStorage.getItem(CLAVE_SOLO_VENCIDOS) === "true";
  } catch {
    return false;
  }
}

/** Guarda el filtro "Solo vencidos"; los errores de storage se ignoran. */
export function guardarSoloVencidos(valor: boolean): void {
  try {
    localStorage.setItem(CLAVE_SOLO_VENCIDOS, valor ? "true" : "false");
  } catch {
    // Sin persistencia: el filtro no sobrevive a la recarga, sin romper la vista.
  }
}
