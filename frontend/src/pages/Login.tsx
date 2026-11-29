/**
 * Pantalla de ingreso (Fase 5, ROLE-01; sketch 010 — tarjeta centrada B).
 *
 * Copies BLOQUEADOS del Copywriting Contract (05-UI-SPEC): "Usuario
 * institucional", "Ingresar", "Verificando…", nota de roles, "¿Olvidó su
 * contraseña?" con el copy de D-06, y el pie bajo la tarjeta con el badge
 * "DATOS SIMULADOS · PILOTO" y la nota de Ley 1581 de 2012 (D-11). Los
 * avisos viven como pie — nunca dentro del formulario; jamás los términos
 * "credenciales" ni "autenticación" en la interfaz.
 */
import { FormEvent, useEffect, useState } from "react";
import { Alert, Button, Form, InputGroup } from "react-bootstrap";
import Toast from "react-bootstrap/Toast";
import ToastContainer from "react-bootstrap/ToastContainer";
import { useLocation, useNavigate } from "react-router-dom";
import { useSesion } from "../contexto/SesionContexto";

/** Escudo institucional inline: contorno + 3 puntos del semáforo de severidad. */
function Escudo() {
  return (
    <svg
      aria-hidden="true"
      width="44"
      height="44"
      viewBox="0 0 44 44"
      fill="none"
      focusable="false"
    >
      <path
        d="M22 3 38 9v12c0 10-6.7 17.1-16 20C12.7 38.1 6 31 6 21V9l16-6Z"
        stroke="var(--cp-tinta)"
        strokeWidth="2.4"
        strokeLinejoin="round"
        fill="var(--cp-superficie)"
      />
      <circle cx="22" cy="14" r="3" fill="var(--cp-critico)" />
      <circle cx="22" cy="22" r="3" fill="var(--cp-alto)" />
      <circle cx="22" cy="30" r="3" fill="var(--cp-moderado)" />
    </svg>
  );
}

/**
 * Ojo de la contraseña (ajuste 26-nov-2026): SVG de Bootstrap Icons en lugar
 * de emoji — el ojo abierto (bi-eye) muestra la contraseña y el ojo con raya
 * (bi-eye-slash) la oculta, la convención estándar que la usuaria pidió
 * (el mono 🙈 se ve distinto en cada sistema operativo). Decorativos: el
 * aria-label del botón ya comunica la acción.
 */
function OjoAbierto() {
  return (
    <svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" fill="currentColor" focusable="false">
      <path d="M16 8s-3-5.5-8-5.5S0 8 0 8s3 5.5 8 5.5S16 8 16 8ZM1.173 8a13.133 13.133 0 0 1 1.66-2.043C4.12 4.668 5.88 3.5 8 3.5c2.12 0 3.879 1.168 5.168 2.457A13.133 13.133 0 0 1 14.828 8c-.058.087-.122.183-.195.288-.335.48-.83 1.12-1.465 1.755C11.879 11.332 10.119 12.5 8 12.5c-2.12 0-3.879-1.168-5.168-2.457A13.134 13.134 0 0 1 1.172 8Z" />
      <path d="M8 5.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5ZM4.5 8a3.5 3.5 0 1 1 7 0 3.5 3.5 0 0 1-7 0Z" />
    </svg>
  );
}

function OjoTachado() {
  return (
    <svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" fill="currentColor" focusable="false">
      {/* El MISMO ojo abierto con una raya encima (ajuste 26-nov-2026):
          simple y convencional — no un icono distinto. */}
      <path d="M16 8s-3-5.5-8-5.5S0 8 0 8s3 5.5 8 5.5S16 8 16 8ZM1.173 8a13.133 13.133 0 0 1 1.66-2.043C4.12 4.668 5.88 3.5 8 3.5c2.12 0 3.879 1.168 5.168 2.457A13.133 13.133 0 0 1 14.828 8c-.058.087-.122.183-.195.288-.335.48-.83 1.12-1.465 1.755C11.879 11.332 10.119 12.5 8 12.5c-2.12 0-3.879-1.168-5.168-2.457A13.134 13.134 0 0 1 1.172 8Z" />
      <path d="M8 5.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5ZM4.5 8a3.5 3.5 0 1 1 7 0 3.5 3.5 0 0 1-7 0Z" />
      <path d="M2.5 14.5 14.5 2.5" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" fill="none" />
    </svg>
  );
}

type EstadoIngreso = "inactivo" | "verificando" | "exito";

export default function Login() {
  const { sesion, cargando, iniciarSesion } = useSesion();
  const navigate = useNavigate();
  const location = useLocation();

  const [usuario, setUsuario] = useState("");
  const [contrasena, setContrasena] = useState("");
  const [mostrar, setMostrar] = useState(false);
  const [estado, setEstado] = useState<EstadoIngreso>("inactivo");
  const [errorUsuario, setErrorUsuario] = useState(false);
  const [errorContrasena, setErrorContrasena] = useState(false);
  const [mensajeError, setMensajeError] = useState<string | null>(null);
  const [toastOlvido, setToastOlvido] = useState(false);

  // D-07: el cierre por inactividad deja el flag en sessionStorage (sobrevive
  // a la carrera de redirecciones con RutaProtegida) — alerta INFORMATIVA (no
  // de error) con el copy bloqueado del UI-SPEC. Se lee UNA vez y se limpia:
  // recargar el login de nuevo no vuelve a mostrarla.
  const [sesionExpirada] = useState(() => {
    const expirada = sessionStorage.getItem("cp:sesion-expirada") === "1";
    if (expirada) sessionStorage.removeItem("cp:sesion-expirada");
    return expirada;
  });

  // Ruta solicitada antes del guardián: al ingresar se vuelve a ella.
  const desde = (location.state as { from?: string } | null)?.from ?? "/";

  // Ya en sesión → directo a la ruta solicitada (o al tablero).
  useEffect(() => {
    if (!cargando && sesion) {
      navigate(desde, { replace: true });
    }
  }, [cargando, sesion, desde, navigate]);

  async function enviar(evento: FormEvent): Promise<void> {
    evento.preventDefault();
    const faltaUsuario = usuario.trim() === "";
    const faltaContrasena = contrasena === "";
    setErrorUsuario(faltaUsuario);
    setErrorContrasena(faltaContrasena);
    if (faltaUsuario || faltaContrasena) return;

    setEstado("verificando");
    setMensajeError(null);
    try {
      await iniciarSesion(usuario.trim(), contrasena);
      setEstado("exito");
      navigate(desde, { replace: true });
    } catch (error) {
      setEstado("inactivo");
      const fallo = error as { estado?: number; message: string };
      if (fallo.estado === 0) {
        setMensajeError(
          "No se pudo conectar con el sistema. Compruebe su conexión e inténtelo de nuevo.",
        );
      } else {
        // Mensaje genérico para cualquier rechazo del login — jamás se
        // revela si el usuario existe (D-09, anti-enumeración).
        setMensajeError("Usuario o contraseña incorrectos. Compruebe e inténtelo de nuevo.");
      }
    }
  }

  return (
    <div className="cp-login">
      <div className="cp-login-tarjeta" data-testid="tarjeta-login">
        <div className="cp-login-marca">
          <Escudo />
          <span className="cp-login-institucion">
            Secretaría de Movilidad · Santiago de Cali
          </span>
          <h1 className="cp-login-titulo">Cali Previene</h1>
        </div>

        {sesionExpirada && !mensajeError && (
          <Alert variant="info" role="status" data-testid="alerta-sesion-expirada" className="mb-3">
            Tu sesión se cerró por inactividad. Vuelve a ingresar.
          </Alert>
        )}

        {mensajeError && (
          <Alert variant="danger" role="alert" data-testid="alerta-login" className="mb-3">
            {mensajeError}
          </Alert>
        )}

        <Form onSubmit={enviar} noValidate className="cp-login-form">
          <Form.Group controlId="campo-usuario">
            <Form.Label>Usuario institucional</Form.Label>
            <Form.Control
              type="text"
              value={usuario}
              onChange={(e) => setUsuario(e.target.value)}
              placeholder="Usuario"
              autoComplete="username"
              isInvalid={errorUsuario}
              data-testid="campo-usuario"
            />
            {/* Ajuste 26-nov-2026: sin hint bajo el campo — solo dice
                "Usuario" (el placeholder); el error solo cuando falta. */}
            {errorUsuario && (
              <Form.Text className="cp-error-campo">Escriba su usuario institucional.</Form.Text>
            )}
          </Form.Group>

          <Form.Group controlId="campo-contrasena">
            <Form.Label>Contraseña</Form.Label>
            <InputGroup>
              <Form.Control
                type={mostrar ? "text" : "password"}
                value={contrasena}
                onChange={(e) => setContrasena(e.target.value)}
                autoComplete="current-password"
                isInvalid={errorContrasena}
                data-testid="campo-contrasena"
              />
              <Button
                type="button"
                variant="outline-secondary"
                onClick={() => setMostrar((m) => !m)}
                aria-label={mostrar ? "Ocultar contraseña" : "Mostrar contraseña"}
                aria-pressed={mostrar}
                data-testid="toggle-contrasena"
              >
                {/* Convención correcta (ajuste 26-nov-2026): contraseña
                    OCULTA → ojo abierto (clic para verla); VISIBLE → ojo
                    con raya (clic para ocultarla). */}
                {mostrar ? <OjoTachado /> : <OjoAbierto />}
              </Button>
            </InputGroup>
            {errorContrasena && (
              <Form.Text className="cp-error-campo">Escriba su contraseña.</Form.Text>
            )}
          </Form.Group>

          <Button
            type="submit"
            className="cp-btn-primario w-100"
            disabled={estado === "verificando"}
            data-testid="boton-ingresar"
          >
            {estado === "verificando" ? (
              <>
                <span
                  className="spinner-border spinner-border-sm me-2"
                  role="status"
                  aria-hidden="true"
                />
                Verificando…
              </>
            ) : (
              "Ingresar"
            )}
          </Button>
        </Form>

        <button
          type="button"
          className="cp-olvido"
          onClick={() => setToastOlvido(true)}
          data-testid="boton-olvido"
        >
          ¿Olvidó su contraseña?
        </button>

        <p className="cp-nota-roles">
          Su rol (consulta, decisión, operación o administración) determina lo
          que puede hacer en el sistema.
        </p>

        {estado === "exito" && (
          <p className="cp-nota-exito" role="status" data-testid="nota-exito">
            Ingresando al tablero…
          </p>
        )}
      </div>

      {/* Pie bajo la tarjeta (D-11) — jamás dentro del formulario. */}
      <div className="cp-login-pie">
        <span className="cp-pill cp-pill-simulado">DATOS SIMULADOS · PILOTO</span>
        <p className="cp-login-ley">
          Los videos y datos de personas se tratan conforme a la Ley 1581 de
          2012 (habeas data) — uso institucional.
        </p>
      </div>

      <ToastContainer position="top-center" containerPosition="fixed">
        <Toast show={toastOlvido} onClose={() => setToastOlvido(false)} delay={6000} autohide>
          <Toast.Header closeButton>
            <strong className="me-auto">Contraseña olvidada</strong>
          </Toast.Header>
          <Toast.Body>
            El administrador del sistema puede asignarle una contraseña
            temporal desde la pantalla de usuarios.
          </Toast.Body>
        </Toast>
      </ToastContainer>
    </div>
  );
}
