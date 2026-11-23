# Phase 4: Ejecución, seguimiento y comparativo antes/después - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-11-22
**Phase:** 4-Ejecución, seguimiento y comparativo antes/después
**Areas discussed:** Evidencia y registro de ejecución; Estados y cierre; Comparativo antes/después; Umbrales de bandas; Datos demo

**Mode:** `--all` (todas las áreas auto-seleccionadas; discusión interactiva)

---

## Evidencia y registro de ejecución

| Option | Description | Selected |
|--------|-------------|----------|
| Fotos + PDF + nota | JPG/PNG, PDF oficial y nota | |
| Cualquier archivo | Adjunto genérico sin restricción | |
| Solo nota en piloto | Diferir archivos a Fase 5 | |

**User's choice:** (free text) "puede ser una fotografía donde se logre ver el cambio de la situación puntual, más un texto hecho por quien la ejecutó quizá explicando qué fue lo que se hizo"
**Notes:** La visión es foto + nota; no se menciona documento PDF. → D-01.

| Option | Description | Selected |
|--------|-------------|----------|
| Varias fotos | Una o varias, foto opcional si no hay cámara | |
| Una sola foto | Exactamente 1 + nota | |
| Ambas obligatorias | Nota y foto obligatorias | |

**User's choice:** (free text) "pueden ser la cantidad que el ejecutor estime conveniente para poder demostrar lo que se hizo, pero al menos de ser una como obligatorio mas el texto escrito"
**Notes:** Varias fotos, mínimo 1 obligatoria; nota obligatoria. → D-02.

| Option | Description | Selected |
|--------|-------------|----------|
| Disco + ruta en BD | Patrón video_url (D-23 Fase 1) | ✓ |
| Dentro de la BD | BLOB en SQLite | |
| Disco + endpoint | Fuera de static/, endpoint dedicado | |

**User's choice:** Disco + ruta en BD
**Notes:** → D-03.

| Option | Description | Selected |
|--------|-------------|----------|
| Sugerido + editable | Prefill responsable de la decisión, editable | ✓ |
| Elegir cada vez | Selección explícita del catálogo (coherente con D-10 Fase 3) | |
| Texto libre | Campo abierto | |

**User's choice:** Sugerido + editable
**Notes:** Sin login (ADR-0002). → D-04.

---

## Estados y cierre

| Option | Description | Selected |
|--------|-------------|----------|
| Automático tras decisión | Decidida → En curso → Seguimiento (ejecución) → Cerrado | ✓ (con matiz) |
| Marcado por ejecutor | Ejecutor marca "inicié la intervención" | |
| Sin "en curso" | El estado queda sin transición | |

**User's choice:** (free text) "me gusta la 1, pero para quedar claros en algo: cuando la persona sube la foto y el texto la actividad debería quedar como ejecutada, pero solo debería cerrarla una persona con otro rol, para que no sea juez y parte, ya que se puede determinar que lo que se hizo no es suficiente para atacar la causa"
**Notes:** Transición automática confirmada + separación de funciones (no juez y parte). → D-05/D-06.

| Option | Description | Selected |
|--------|-------------|----------|
| Vista computada | Fecha objetivo pasada + sin ejecución; no es estado en BD | ✓ |
| Estado en BD | Job periódico marca "Vencido" | |

**User's choice:** Vista computada
**Notes:** → D-09.

| Option | Description | Selected |
|--------|-------------|----------|
| Cerrar o re-decidir | Si no bastó, nueva decisión (versión nueva) y vuelve a En curso | |
| Cierre simple | Lo insuficiente se maneja fuera del sistema | |
| Veredicto guiado | Pregunta veredicto y sugiere nueva decisión | |

**User's choice:** (free text) "debería salir dos opciones cerrar o 'requiere nueva intervención' y pasar a que el sistema sugiera una nueva decisión"
**Notes:** Dos opciones explícitas + guía a nueva decisión. → D-07.

| Option | Description | Selected |
|--------|-------------|----------|
| Al ejecutar, editable | Se pide al pasar a seguimiento, sugerida +4 semanas | ✓ |
| Automática fija | Siempre +4 semanas sin preguntar | |
| Sin fecha de revisión | EXEC-03 quedaría parcial | |

**User's choice:** Al ejecutar, editable
**Notes:** → D-11.

| Option | Description | Selected |
|--------|-------------|----------|
| Contador + filtro | Patrón del filtro "solo sin decisión" (D-17 Fase 3) | ✓ |
| Solo filtro | Sin tratamiento visual especial | |
| Vencidos primero | Suben al inicio de la lista | |

**User's choice:** Contador + filtro
**Notes:** → D-10.

| Option | Description | Selected |
|--------|-------------|----------|
| Nota opcional | Confirmación + observaciones opcionales | ✓ (free text) |
| Nota obligatoria | Justificación exigida | |
| Sin nota | Solo quién y cuándo | |

**User's choice:** (free text) "quien ejecutó ya dejó un mensaje y una foto explicando lo que se hizo, el rol de quien cierra puede hacerlo sin necesidad de escribir más cosas, pues está validando lo que el funcionario puso, sin embargo puede existir un campo para observaciones pero que no sea obligatorio en caso de que quien cierra considere dejar algo"
**Notes:** → D-08.

| Option | Description | Selected |
|--------|-------------|----------|
| Email sí; alerta al backlog | Email en catálogo; envío a backlog | |
| Alerta en Fase 4 | Chequeo + SMTP/scheduler en esta fase | |
| Todo a V2 | Email + alerta juntos a V2 | ✓ |

**User's choice:** Todo a V2
**Notes:** (free text) "revisemos el tema de alertas, quiero que cuando se define el responsable de ejecutar la tarea, se ponga en los datos además del nombre y el cargo su email, y que le pueda llegar una alerta en caso de que la tarea esté a menos de una semana de vencerse" — resuelto como V2 completa (coherente con V2-03). → Deferred.

---

## Comparativo antes/después

| Option | Description | Selected |
|--------|-------------|----------|
| 4 semanas fijas | Antes = 4 sem previas; Después = 4 sem posteriores a la ejecución real | ✓ |
| Duración por caso | Ventana definida por caso al pasar a seguimiento | |
| Mes antes vs mes después | Meses calendario alrededor de la ejecución | |

**User's choice:** 4 semanas fijas
**Notes:** → D-12.

| Option | Description | Selected |
|--------|-------------|----------|
| Parcial con aviso | Dato parcial + aviso "X de 4 semanas" | ✓ (free text) |
| Solo ventana completa | Mensaje de espera hasta completar | |
| Completa o vacío | Aviso estándar de sin eventos | |

**User's choice:** (free text) "puede ir un aviso que diga que aun no se cumple el tiempo estimado de comparación"
**Notes:** → D-13.

| Option | Description | Selected |
|--------|-------------|----------|
| Bandas + PET mín. | Conteo por banda antes/después + PET mínimo titular | ✓ |
| + Desglose por actor | Añade desglose por actor vial | |
| Solo titulares | PET mínimo y total de eventos | |

**User's choice:** Bandas + PET mín.
**Notes:** → D-14.

| Option | Description | Selected |
|--------|-------------|----------|
| Dentro del caso | Comparativo en el caso en seguimiento | |
| Vista aparte | Vista "Comparativos" por intersección | |
| Ambos | En el caso + resumen en seguimiento | |

**User's choice:** (free text) "quiero ver las opciones en un sketch para decidir"
**Notes:** → S-09, decisión pendiente de sketch (proceso `/gsd-sketch`).

---

## Umbrales de bandas

| Option | Description | Selected |
|--------|-------------|----------|
| BD + formulario admin | Tabla de parámetros + UI en /admin | ✓ |
| Archivo de config | Variable de entorno / archivo backend | |
| BD sin UI | Cambio por script/CLI | |

**User's choice:** BD + formulario admin
**Notes:** → D-16.

| Option | Description | Selected |
|--------|-------------|----------|
| Global | Un set de umbrales para toda la app | ✓ |
| Por intersección | Umbrales propios por intersección | |

**User's choice:** Global
**Notes:** → D-17.

| Option | Description | Selected |
|--------|-------------|----------|
| Reclasifica todo | Banda calculada al vuelo con umbrales vigentes | |
| Congela histórico | Banda congelada al momento del evento | ✓ (free text) |

**User's choice:** (free text) "la respuesta es 2, porque se debe dejar trazabilidad del porqué en algún momento eso había sido considerado como crítico"
**Notes:** En la confirmación de la implicación (mezcla de clasificaciones en el tablero tras el cambio), la usuaria eligió "Comparativo recalcula": evento conserva su banda, PERO el comparativo recalcula ambas ventanas con los umbrales vigentes (misma vara antes/después). → D-18.

---

## Datos demo

| Option | Description | Selected |
|--------|-------------|----------|
| Escenario demo sembrado | 1–2 ejecuciones pasadas con mejora visible, marcadas simuladas | ✓ |
| Solo mecánica real | Sin siembra; comparativo solo con ejecuciones manuales | |
| Script opcional | Siembra fuera de la carga normal | |

**User's choice:** Escenario demo sembrado
**Notes:** → D-19.

| Option | Description | Selected |
|--------|-------------|----------|
| Fecha pasada | Ventanas 4+4 completas dentro del rango feb–oct 2026 | ✓ |
| + Un caso en curso | Añade un caso con ventana después incompleta | |
| Fechas recientes | Solo muestra el aviso de espera | |

**User's choice:** Fecha pasada (tras aclaración de la pregunta)
**Notes:** La usuaria pidió aclaración ("no entiendo bien la pregunta"); se explicó con ejemplo de fecha y ventanas. → D-20.

---

## the agent's Discretion

- Mecánica de archivos (nombres, validación, errores de subida).
- Modelo de datos exacto (ejecución/evidencias/parámetros), endpoints, DTOs.
- Cálculo de ventanas y del recalculo de bandas del comparativo.
- Sugerencia de próxima revisión (+4 semanas) y su edición.
- Estructura de la lista de seguimiento (columnas, orden, paginación).
- Integración del caso demo con la ingesta normal.

## Deferred Ideas

- Email en catálogo de ejecutores + alerta de vencimiento < 1 semana → V2 (V2-03; decisión explícita "Todo a V2").
- S-09: ubicación del comparativo y detalle visual de la pantalla 6 → `/gsd-sketch`.
- Cuentas/roles reales y seguridad de evidencias (Ley 1581) → Fase 5.
- Exportación del comparativo (PDF/Excel) → Fase 5.
