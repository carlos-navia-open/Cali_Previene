import { Alert, Button } from "react-bootstrap";
import { useEffect, useState } from "react";
import { guardarCoachVisto, leerCoachVisto } from "../utils/preferencias";

/**
 * Coach-mark de primera visita (UI-SPEC paso 1, D-17/D-18): aviso teal con
 * el copy bloqueado, UNA sola vez por navegador (clave `cp:coach-visto`).
 * Storage denegado o corrupto degrada a "no visto" sin excepción.
 */
export default function CoachMark() {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    setVisible(!leerCoachVisto());
  }, []);

  if (!visible) return null;

  function entender() {
    guardarCoachVisto();
    setVisible(false);
  }

  return (
    <Alert variant="light" className="cp-coach border d-flex justify-content-between align-items-center">
      <span>💡 Haga clic en cualquier evento para ver por qué es prioritaria y el video</span>
      <Button variant="primary" size="sm" onClick={entender}>
        Entendido
      </Button>
    </Alert>
  );
}
