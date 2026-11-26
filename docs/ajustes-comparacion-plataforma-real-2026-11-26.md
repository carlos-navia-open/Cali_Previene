# Cali Previene — Plan de ajustes tras la comparación con la plataforma real

**Fecha:** 26 de noviembre de 2026
**Fuente:** acceso a la Plataforma central CGM Cali y analítica de tráfico (25-nov-2026) y comparación contra Cali Previene; evidencia nueva de casi-accidentes con peatón (PET promedio ≈ 0,59 s en Calle 25 con Av. 2N, semana 19–25 de noviembre).
**Alcance:** 4 ajustes acordados tras la comparación. Los datos siguen siendo simulados y rotulados como tales; en la interfaz la fuente se llama "Plataforma central CGM Cali y analítica de tráfico" (sin marcas comerciales de terceros).
**Estado:** plan propuesto — pendiente de aprobación antes de cambiar código.

---

## Ajuste 1 — Peatón en la regla de priorización

**Evidencia nueva.** La plataforma real sí registra casi-accidentes con PEATÓN como actor invadido (PET promedio ≈ 0,59 s en Calle 25 con Av. 2N, semana 19–25 nov). Hoy la regla prioriza al motociclista (decisión de piloto del 16-nov, tomada porque el Excel agregado no traía peatones) y los datos simulados solo generan eventos de actores vehiculares.

**Plan propuesto.**

1. **Datos simulados:** agregar "Peatón" al proveedor simulado (no editando el JSON original, que documenta la extracción jun–ago sin peatones). Por cada intersección y periodo se genera una fila sintética con:
   - PET medio de 0,59 s para Calle 25 con Av. 2N (evidencia real) y 0,90 s para las demás intersecciones (supuesto documentado mientras llegan más datos).
   - Volumen ≈ 8 % del volumen vehicular total de la intersección (supuesto documentado).
   - Peso de severidad 0,8 con sustento "actor vulnerable sin carrocería" (parámetro por confirmar).
2. **Regla de priorización:** el actor prioritario pasa de "Motocicleta" a "Peatón". La cascada (actor prioritario primero → PET ascendente → recurrencia crítica → id) y el chip de actor prioritario quedan intactos: solo cambia el actor.
3. **Textos coherentes:** el criterio mostrado ("Prioritario: motociclista · PET …") pasa a derivarse del actor real ("Prioritario: peatón · …"); la tarjeta "Eventos con motociclista" pasa a "Eventos con actor prioritario" (el backend ya la calcula con el actor prioritario dinámico).
4. **Causa probable:** Peatón como actor principal → "Prioridad de vía" (no cedió el paso), misma regla demostrativa actual (por confirmar).
5. **Pruebas:** actualizar los tests que asumen motociclista primero (incluido el de actor prioritario ausente) y los de calibración.
6. **Verificación del cambio de orden:** con la misma semilla se regenera la carga y se presenta el top 10 de octubre 2026 antes vs. después (evento, intersección, actor principal, PET) para ver cómo los eventos con peatón suben a la cima.

---

## Ajuste 2 — Cifras de eventos críticos que no coinciden

**Diagnóstico (de dónde sale cada cifra).**

| Cifra | Dónde se calcula | Umbral | Alcance | Filtros |
|---|---|---|---|---|
| 241 — Inicio, "Eventos críticos del mes (PET < 1 s)" | Indicadores del tablero | PET < 1 s en vivo (constante, no el parámetro de BD) | Todas las intersecciones | Mes seleccionado (octubre 2026) + filtros activos |
| 696 — Detalle de EV-2026-9387, "696 eventos críticos en el periodo" | Recurrencia crítica del detalle | Banda congelada "crítico" (PET < 1 s al momento de la ingesta) | Solo la intersección del evento | Sin acotar periodo (cuenta feb–oct 2026 completo) |

No es un error de cálculo: son dos criterios y dos alcances distintos, y el rótulo "en el periodo" del detalle resulta engañoso junto a "Periodo: octubre 2026".

**Plan propuesto.**

1. **Criterio único:** ambas cifras cuentan la banda congelada "crítico" (coherencia tablero ↔ ranking; elimina la divergencia si alguien cambia el umbral en Administración).
2. **Alcance del detalle acotado al mes:** la recurrencia del detalle se calcula con el mes del evento, igual que la fila del tablero con filtro de mes; el rótulo "Periodo" queda honesto.
3. **Rótulos exactos:** Inicio → "Eventos críticos del mes (banda crítica, PET < 1 s) · todas las intersecciones" (con "(según filtros)" cuando haya filtros activos). Detalle → "Casi-accidentes críticos de esta intersección en {mes} (PET < 1 s)".
4. **Pruebas:** ajustar las aserciones de indicadores y recurrencia (backend y frontend).

---

## Ajuste 3 — Comparativo con ventana "después" incompleta y caso demo completo

**Diagnóstico.** El backend ya sirve ventana_completa y días restantes con un aviso de parcialidad, pero la tabla muestra los conteos parciales (0) y flechas de tendencia, y el duelo de PET mínimo "después" se muestra igual: parece una mejora que no existe.

**Plan propuesto.**

1. **Ventana incompleta (cambio solo en el frontend):** mientras la ventana "después" no cumpla 4 semanas, la columna "4 sem después" muestra "Pendiente" en lugar de conteos, la tendencia muestra "—" (sin flechas), el PET mínimo "después" del duelo muestra "Pendiente" y la frase de impacto se reemplaza por un texto neutro ("El comparativo se completa cuando la ventana después cumpla 4 semanas; faltan N días"). Se conserva el aviso de parcialidad. Esto enmienda el comportamiento acordado en Fase 4 ("los datos parciales se muestran"): los datos siguen viajando del backend, pero la interfaz deja de presentar parciales como si fueran finales.
2. **Caso de demostración con ventana completa (para el pitch):** el escenario demo (Carrera 56 con Calle 9, ejecución del 15-ago-2026) ya nace con las dos ventanas de 4 semanas completas, pero la mejora visible no está garantizada porque el generador no modela efecto de intervención. Se agrega al generador un efecto de intervención simulado y documentado para la intersección intervenida a partir de la fecha real: menos eventos (≈ −35 %) y PET medio más alto (×≈ 2) en la ventana "después", calibrado para mostrar la historia esperada ("el evento más peligroso pasó de 0,74 s a 1,8 s"). Queda documentado como supuesto nuevo en docs/datos/generador.md, con marca de datos simulados.
3. **Nueva cifra "% de disminución de eventos críticos":** calculada en el backend (el cliente no deriva conteos): críticos antes, críticos después y porcentaje de disminución, mostrados como línea destacada "Eventos críticos: X → Y (−Z %)" solo con ventana completa ("Pendiente" en caso contrario). El duelo PET mínimo antes → después ya existe; se refuerza el copy "más alejado de 0 es mejor" en el tooltip.
4. **Pruebas:** backend del nuevo campo y del efecto de intervención; frontend del estado "Pendiente".

---

## Ajuste 4 — Caso de demostración sin nombre de decisión

**Diagnóstico.** El caso de Carrera 56 con Calle 9 (PET 3,30 s) con decisión "—" es el "caso vencido" que siembra el escenario demo a propósito (decisión en curso vencida, para demostrar el estado "Vencida" validado en el sketch 007). La decisión existe, pero se siembra sin recomendación del catálogo, y todas las pantallas derivan el rótulo de decisión del título de la recomendación → muestran "—".

**Plan propuesto (recomendado).** Darle un nombre de decisión válido en lugar de retirarlo: la siembra le asigna una recomendación real del catálogo (coherente con la causa del evento) y se agrega un parche de idempotencia para las bases ya cargadas (la decisión vencida existente sin recomendación se actualiza al recargar). Alternativa descartada: retirarlo del demo (perdería la demostración del estado "Vencida").

---

## Registro de decisiones en .planning/ (patrón de la revisión del 16-nov)

Tras la aprobación, antes de tocar código:

1. Nuevo memo .planning/decisions/2026-11-26-ajustes-comparacion-plataforma-real.md con las 4 decisiones: fecha (2026-11-26), fuente (acceso a la plataforma, 25-nov-2026), rationale, archivos afectados y alternativas descartadas.
2. PROJECT.md → Key Decisions: la fila "Priorización de piloto: motociclista primero" pasa a "Revertida a peatón primero — 2026-11-26" y se agregan filas por los otros 3 ajustes con fecha, fuente y rationale.
3. Notas en línea igual que el 16-nov: research/ARCHITECTURE.md, research/FEATURES.md y research/STACK.md (peatón primero) y docs/datos/generador.md (supuestos del peatón y del efecto de intervención).

## Ruta de ejecución propuesta

Lote de 4 tareas rápidas GSD (una por ajuste), decisión primero, cada una con sus pruebas, sin mezclar con la onda de Fase 5 pausada (roles y exportación). El ajuste 4 toca Seguimiento, donde hay un test rojo pendiente de Fase 5; se deja intacto salvo indicación contraria.

**Decisiones abiertas por confirmar:** peso de severidad del peatón (0,8 propuesto), causa probable para eventos con peatón ("Prioridad de vía" propuesta) y nombrar vs. retirar el caso vencido (se recomienda nombrar).
