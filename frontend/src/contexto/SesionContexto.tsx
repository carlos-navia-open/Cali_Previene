/**
 * Contexto de sesión (Fase 5, ROLE-01) — primer Context del proyecto.
 *
 * SesionProveedor resuelve la identidad al arrancar con GET /api/auth/me
 * (estado "verificando" mientras carga) y expone las tres acciones de
 * sesión. El temporizador de inactividad del cliente lo añade el plan 05-06;
 * la expiración server-side llega como 401 → el manejo central de
 * cliente.ts (setManejadorSesionExpirado) limpia la sesión y RutaProtegida
 * redirige a /login conservando la ruta.
 */
import { ReactNode, createContext, useContext, useEffect, useMemo, useState } from "react";
import {
  SesionActiva,
  cambiarContrasena as cambiarContrasenaApi,
  cerrarSesion as cerrarSesionApi,
  iniciarSesion as iniciarSesionApi,
  obtenerUsuarioActual,
  setManejadorSesionExpirado,
} from "../api/cliente";

interface SesionContextoValor {
  sesion: SesionActiva | null;
  /** true mientras se resuelve la identidad inicial (GET /api/auth/me). */
  cargando: boolean;
  iniciarSesion: (usuario: string, contrasena: string) => Promise<SesionActiva>;
  cerrarSesion: () => Promise<void>;
  cambiarContrasena: (contrasenaActual: string, contrasenaNueva: string) => Promise<SesionActiva>;
}

export const SesionContexto = createContext<SesionContextoValor | null>(null);

export function SesionProveedor({ children }: { children: ReactNode }) {
  const [sesion, setSesion] = useState<SesionActiva | null>(null);
  const [cargando, setCargando] = useState(true);

  useEffect(() => {
    let vigente = true;
    // Identidad al arrancar: 200 → sesión activa; 401 → sin sesión.
    obtenerUsuarioActual()
      .then((identidad) => {
        if (vigente) setSesion(identidad);
      })
      .catch(() => {
        if (vigente) setSesion(null);
      })
      .finally(() => {
        if (vigente) setCargando(false);
      });
    // 401 central (cliente.ts): cualquier respuesta 401 fuera del login
    // limpia la sesión — RutaProtegida redirige a /login (D-07).
    setManejadorSesionExpirado(() => {
      if (vigente) setSesion(null);
    });
    return () => {
      vigente = false;
    };
  }, []);

  const valor = useMemo<SesionContextoValor>(
    () => ({
      sesion,
      cargando,
      iniciarSesion: iniciarSesionApi,
      cerrarSesion: async () => {
        try {
          await cerrarSesionApi();
        } finally {
          setSesion(null);
        }
      },
      cambiarContrasena: cambiarContrasenaApi,
    }),
    [sesion, cargando],
  );

  return <SesionContexto.Provider value={valor}>{children}</SesionContexto.Provider>;
}

/** Hook de acceso a la sesión — exige estar bajo SesionProveedor. */
export function useSesion(): SesionContextoValor {
  const contexto = useContext(SesionContexto);
  if (contexto === null) {
    throw new Error("useSesion debe usarse dentro de SesionProveedor.");
  }
  return contexto;
}
