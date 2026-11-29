/**
 * Contexto de sesión (Fase 5, ROLE-01) — primer Context del proyecto.
 *
 * SesionProveedor resuelve la identidad al arrancar con GET /api/auth/me
 * (estado "verificando" mientras carga) y expone las tres acciones de
 * sesión. Fase 5/05-06 (D-07): lleva la marca de última actividad
 * (interacción del usuario + respuestas de la API) y monta AvisoInactividad —
 * el aviso a los 28 min es la CORTESÍA del front; el reloj autoritativo es
 * ultima_actividad del server (usuario_actual renueva la ventana deslizante
 * en cada request). La expiración server-side llega como 401 → el manejo
 * central de cliente.ts (setManejadorSesionExpirado) limpia la sesión y
 * RutaProtegida redirige a /login conservando la ruta.
 */
import { ReactNode, createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  ErrorApi,
  SesionActiva,
  cambiarContrasena as cambiarContrasenaApi,
  cerrarSesion as cerrarSesionApi,
  iniciarSesion as iniciarSesionApi,
  obtenerUsuarioActual,
  setManejadorSesionExpirado,
} from "../api/cliente";
import AvisoInactividad from "../components/AvisoInactividad";

// D-07: el aviso aparece a los 28 min de inactividad; a los 30 el front
// cede — la sesión muere por la ventana deslizante server-side. Los minutos
// viven aquí (no en tokens CSS): son mecánica, no estilo.
const MINUTOS_AVISO = 28;
const MINUTOS_CIERRE = 30;
const MS_AVISO = MINUTOS_AVISO * 60 * 1000;
const MS_CIERRE = MINUTOS_CIERRE * 60 * 1000;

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
  const [avisoAbierto, setAvisoAbierto] = useState(false);
  const navigate = useNavigate();

  // Marca de última actividad (05-06): interacción del usuario + respuestas
  // de la API. El reloj autoritativo sigue siendo el SERVER (D-07).
  const ultimaActividad = useRef(Date.now());
  const marcarActividad = useCallback(() => {
    ultimaActividad.current = Date.now();
  }, []);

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
    // limpia la sesión — RutaProtegida redirige a /login (D-07). El flag de
    // expiración viaja por sessionStorage (el reloj autoritativo es el
    // server: un 401 de inactividad muestra la misma alerta informativa).
    setManejadorSesionExpirado(() => {
      if (vigente) {
        setSesion(null);
        setAvisoAbierto(false);
        sessionStorage.setItem("cp:sesion-expirada", "1");
      }
    });
    return () => {
      vigente = false;
    };
  }, []);

  /** Cierra la sesión por inactividad (30 min) y redirige con la alerta
   * informativa de copy bloqueado (D-07).
   *
   * El flag viaja por sessionStorage: RutaProtegida también redirige al ver
   * la sesión nula (con su propio state) y sobrescribiría un state de
   * navigate — el storage sobrevive a esa carrera. Login lo lee y lo limpia. */
  const cerrarPorInactividad = useCallback(() => {
    setAvisoAbierto(false);
    setSesion(null);
    sessionStorage.setItem("cp:sesion-expirada", "1");
    cerrarSesionApi().catch(() => {
      // Sin sesión que cerrar server-side: la redirección manda igual.
    });
    navigate("/login", { replace: true });
  }, [navigate]);

  /** «Seguir conectado» (D-07): GET /api/auth/me renueva la ventana
   * deslizante del BACKEND (usuario_actual actualiza ultima_actividad) y
   * reinicia el temporizador local. */
  const seguirConectado = useCallback(async () => {
    try {
      const identidad = await obtenerUsuarioActual();
      setSesion(identidad);
      marcarActividad();
      setAvisoAbierto(false);
    } catch (error) {
      // IN-01 de 05-REVIEW: fallo de RED (backend caído, estado 0) ≠ sesión
      // expirada — la sesión del server puede seguir viva y el flag
      // «finalizó por inactividad» sería engañoso. Se reabre el aviso para
      // reintentar «Seguir conectado» sin cerrar la sesión.
      if (error instanceof ErrorApi && error.estado === 0) {
        setAvisoAbierto(true);
        return;
      }
      // 401 server-side: la sesión ya murió — mismo flujo de cierre.
      cerrarPorInactividad();
    }
  }, [cerrarPorInactividad, marcarActividad]);

  // Temporizador de inactividad (SOLO cuando hay sesión): el intervalo
  // consulta la marca — nada decide por el backend (D-07, Don't Hand-Roll).
  useEffect(() => {
    if (!sesion) {
      setAvisoAbierto(false);
      return;
    }
    marcarActividad();
    const eventos = ["click", "keydown", "mousemove", "scroll"] as const;
    eventos.forEach((evento) => document.addEventListener(evento, marcarActividad, { passive: true }));
    const intervalo = window.setInterval(() => {
      const silencio = Date.now() - ultimaActividad.current;
      if (silencio >= MS_CIERRE) {
        cerrarPorInactividad();
      } else if (silencio >= MS_AVISO) {
        setAvisoAbierto(true);
      }
    }, 15_000);
    return () => {
      window.clearInterval(intervalo);
      eventos.forEach((evento) => document.removeEventListener(evento, marcarActividad));
    };
  }, [sesion, marcarActividad, cerrarPorInactividad]);

  const valor = useMemo<SesionContextoValor>(
    () => ({
      sesion,
      cargando,
      // Fix bug de login (26-nov-2026): iniciarSesion era un passthrough —
      // el 200 del login no actualizaba el estado del contexto, RutaProtegida
      // seguía viendo sesion=null y redirigía de vuelta a /login (bucle tras
      // credenciales válidas). Ahora la sesión activa queda en el contexto.
      iniciarSesion: async (usuario, contrasena) => {
        const sesionActiva = await iniciarSesionApi(usuario, contrasena);
        setSesion(sesionActiva);
        return sesionActiva;
      },
      cerrarSesion: async () => {
        try {
          await cerrarSesionApi();
        } finally {
          setSesion(null);
          setAvisoAbierto(false);
        }
      },
      cambiarContrasena: cambiarContrasenaApi,
    }),
    [sesion, cargando],
  );

  return (
    <SesionContexto.Provider value={valor}>
      {children}
      {/* D-07: aviso NO bloqueante a los 28 min — «Seguir conectado» renueva
          contra el backend; «Cerrar sesión ahora» sale de inmediato. */}
      <AvisoInactividad
        abierto={avisoAbierto}
        ocupado={false}
        minutosRestantes={MINUTOS_CIERRE - MINUTOS_AVISO}
        enSeguirConectado={() => void seguirConectado()}
        enCerrarSesion={cerrarPorInactividad}
      />
    </SesionContexto.Provider>
  );
}

/** Hook de acceso a la sesión — exige estar bajo SesionProveedor. */
export function useSesion(): SesionContextoValor {
  const contexto = useContext(SesionContexto);
  if (contexto === null) {
    throw new Error("useSesion debe usarse dentro de SesionProveedor.");
  }
  return contexto;
}
