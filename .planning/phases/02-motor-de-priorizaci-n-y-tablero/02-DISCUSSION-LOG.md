# Phase 2: Motor de priorización y tablero - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-11-18
**Phase:** 2-Motor de priorización y tablero
**Areas discussed:** Qué muestra el top del tablero, Ventana de análisis y 'periodo', Nivel de confianza y explicación, KPIs y fijar intersecciones, Entrada y eventos sin video

---

## Qué muestra el top del tablero

| Option | Description | Selected |
|--------|-------------|----------|
| Eventos individuales | Cada fila = un casi-accidente (PET, fecha/hora, intersección, actores) | ✓ |
| Intersecciones | Cada fila = una intersección con su peor evento como titular (como el PMV) | |
| Híbrido | Top de eventos + panel resumen por intersección | |

**User's choice:** Eventos individuales (tras pedir explicación con ejemplo: la fila es un casi-accidente concreto, no un lugar).
**Notes:** La usuaria pidió "explícame" dos veces en esta área; se re-explicó con ejemplos concretos antes de decidir.

| Option | Description | Selected |
|--------|-------------|----------|
| Una sola lista | Lista completa paginada ordenada por la cascada; el top es su inicio | ✓ |
| Top 10 + vista completa | Sección 'Top 10' arriba y 'Todos los eventos' abajo | |
| Dos pestañas | 'Top prioridades' y 'Vista completa' separadas | |

**User's choice:** Una sola lista (ejemplo: la BD tiene 900 eventos — al entrar se ven las primeras filas con paginación; los filtros re-filtran la misma lista).

| Option | Description | Selected |
|--------|-------------|----------|
| PET titular + bandas | PET como cifra titular grande con color por severidad; abajo intersección, fecha, actores, franja | ✓ |
| Lugar/fecha titular | Primero el lugar y la fecha; PET secundario | |
| Sobria, sin color | Solo número y orden, sin bandas de color | |

**User's choice:** PET titular + bandas.

| Option | Description | Selected |
|--------|-------------|----------|
| Sí, bandas desde Fase 2 | Mismo criterio 1/3/5 s en tablero y comparativo (Fase 4); umbrales configurables en F4 | ✓ |
| Color fijo, configurable en F4 | Color por bandas solo desde Fase 4 | |

**User's choice:** Sí, bandas 1/3/5 s desde Fase 2.
**Notes:** La usuaria pidió recordar de dónde salían los umbrales ("el indicador del casi accidente es 0.74 segundos, por debajo de eso es lo que será para nosotros crítico"). Se explicó: 1 s es el umbral propio de la plataforma CGM (el 0,74 s de la demo cae en Crítico); 3/5 s son gradaciones [POR VALIDAR] (COMP-01/COMP-03).

| Option | Description | Selected |
|--------|-------------|----------|
| Panel en la misma página | Clic en tarjeta abre panel de detalle (explicación + vista previa de video); decisión completa en Fase 3 | ✓ |
| No clicable aún | El detalle llega en Fase 3 | |
| Página de detalle | Ruta nueva mínima que Fase 3 completará | |

**User's choice:** Panel en la misma página.

| Option | Description | Selected |
|--------|-------------|----------|
| Tabla densa | Filas densas tipo PMV, muchos casos visibles | |
| Tarjetas grandes | Cada caso con más aire, PET prominente | |
| Tabla → tarjetas en móvil | Responsive con Bootstrap | |
| Sketch de todo el tablero | Decidir lo visual con sketches HTML de cada opción | ✓ |

**User's choice:** Sketch de todo el tablero.
**Notes:** La usuaria pidió explícitamente: "quiero que en la siguiente actividad se haga un sketch de cada una de ellas para poder tomar la decisión" — extendido a todo lo visual del tablero (lista, tarjeta, panel de explicación, KPIs).

| Option | Description | Selected |
|--------|-------------|----------|
| Mensaje + verificación + /admin | 'No se han presentado eventos en las intersecciones. Verifique que la base de datos esté correctamente enlazada y cargada.' + botón a /admin | ✓ |
| Solo mensaje | Sin nota de verificación ni botón | |

**User's choice:** Mensaje + verificación + /admin.
**Notes:** Texto aportado por la usuaria: "no se han presentado eventos en las intersecciones… verificar que la base de datos esté correctamente enlazada". Añadió: "aunque no creo que pase, eventos hay todo el tiempo".

| Option | Description | Selected |
|--------|-------------|----------|
| Cascada dentro del filtro | El resultado filtrado conserva el orden cascada (PET ascendente) | ✓ |
| Orden seleccionable | Selector de orden por el usuario | |
| Ambas | Cascada por defecto + selector | |

**User's choice:** Cascada dentro del filtro.
**Notes:** Palabra de la usuaria: "el filtro debería respetar lo que el usuario ha querido filtrar… si quiere filtrar por actor vial, que filtre por actor vial y que esa organización sea por PET".

---

## Ventana de análisis y 'periodo'

| Option | Description | Selected |
|--------|-------------|----------|
| Todo lo cargado | Ranking y recurrencia sobre feb–oct 2026 completo | |
| Ventana móvil | Últimos N días hacia atrás desde hoy | |
| Periodo seleccionable | Selector recalcula top y recurrencia | ✓ |

**User's choice:** Periodo seleccionable.

| Option | Description | Selected |
|--------|-------------|----------|
| Por mes | Selector de meses cargados (feb…oct) | ✓ |
| Rango de fechas | Desde/hasta con fechas manuales | |
| Mes + 'todo' | Mes u opción de histórico completo | |

**User's choice:** Por mes.

| Option | Description | Selected |
|--------|-------------|----------|
| Mes más reciente + selector visible | Entra al último mes con datos; selector siempre visible y destacado | ✓ |
| Selector + nota ayuda | Además, nota 'puede elegir otro periodo' | |
| Todo el histórico | Entra mostrando todo | |
| Obligatorio elegir | Mes vacío hasta elegir (descartado) | |

**User's choice:** Mes más reciente + selector visible.
**Notes:** "Me gusta la 1 pero que el usuario sepa que puede elegir el mes que quiera ver."

| Option | Description | Selected |
|--------|-------------|----------|
| Filtro de franja | Filtro mañana/tarde/noche; análisis viendo la lista filtrada | |
| Filtro + mini-resumen | Filtro + texto destacado con la franja más crítica | ✓ |

**User's choice:** Filtro + mini-resumen.
**Notes:** Motivación de la usuaria: "que se puedan sacar reportes sobre cuáles son las horas más críticas… para que la Secretaría decida generar operativos todos los días a tal hora en tal intersección para evitar los casi accidentes". El mini-resumen se presenta como texto destacado (descartó mini-barras).

---

## Nivel de confianza y explicación

| Option | Description | Selected |
|--------|-------------|----------|
| Según es_simulado | Insignia Media/Alta según origen del dato | |
| es_simulado + calidad | Suma señales de calidad de la fuente | |
| Solo limitaciones | Línea de limitaciones por evento | |
| Mensaje 'Datos simulados' | Simple mensaje en la explicación | ✓ |

**User's choice:** Mensaje 'Datos simulados' — sin insignias ni niveles calculados.
**Notes:** Varios intentos de explicación. La usuaria aclaró el contexto: "hoy los datos están simulados porque estamos apenas en el proceso de creación, pero luego va a estar conectado a la base de datos real que está tomando la plataforma de seguridad vial". Su decisión final: "simplemente iba a ver un mensaje que diga datos simulados y ya". PRIOR-02 se materializa como: fuente + periodo + criterio + mensaje 'Datos simulados'.

| Option | Description | Selected |
|--------|-------------|----------|
| Panel expandible | Botón '¿Por qué es prioritaria?' despliega fuente, periodo, criterio, mensaje | |
| Siempre visible | Explicación fija bajo cada tarjeta | |
| Solo en el detalle | La explicación completa vive en el panel de detalle | |
| Sketch | Decidir la ubicación con sketches | ✓ |

**User's choice:** Sketch — "para decidirlo quisiera ver primero un sketch".

| Option | Description | Selected |
|--------|-------------|----------|
| Lenguaje no técnico | 'Casi-accidente', PET con decimales, bandas crítico/alto/moderado | ✓ |
| Simple + tooltip técnico | Además, definición PET en tooltip para el Observatorio | |

**User's choice:** Lenguaje no técnico.

---

## KPIs y fijar intersecciones

| Option | Description | Selected |
|--------|-------------|----------|
| 3 KPIs esenciales | Críticos del mes, PET mínimo, intersección más crítica | |
| 4 KPIs con foco moto | Los 3 + eventos con motociclista | |
| 1–2 KPIs | Críticos y PET mínimo | |
| Sketch | KPIs concretos y forma visual en el sketch | ✓ |

**User's choice:** Sketch — con los candidatos documentados en CONTEXT.md como referencia.

| Option | Description | Selected |
|--------|-------------|----------|
| Fijar = filtrar | El tablero muestra solo la intersección fijada | ✓ |
| Fijar = destacar | Las fijadas suben destacadas sin ocultar las demás | |
| Destacar + filtrar | Ambas acciones | |

**User's choice:** Fijar = filtrar.

| Option | Description | Selected |
|--------|-------------|----------|
| En su navegador | localStorage por funcionario; sin login en Fase 2 | ✓ |
| En la BD (compartida) | Todos ven las mismas fijadas | |

**User's choice:** En su navegador (persiste entre visitas).

---

## Entrada y eventos sin video (áreas adicionales)

| Option | Description | Selected |
|--------|-------------|----------|
| Sí: '/' = tablero | Inicio se convierte en el tablero con encabezado breve | ✓ |
| Portada + /tablero | Portada de bienvenida separada y tablero en otra ruta | |

**User's choice:** Sí: '/' = tablero.
**Notes:** "Puede haber un encabezado de bienvenida, pero aquí lo relevante es que entre y vea lo realmente importante y dedique su tiempo al análisis."

| Option | Description | Selected |
|--------|-------------|----------|
| Aviso 'no disponible' | 'Video no disponible para este evento' en el lugar del video | ✓ |
| Clip por intersección | Asignar el clip de la intersección a todos sus eventos | |

**User's choice:** Aviso 'no disponible'.

---

## the agent's Discretion

- Diseño del endpoint del motor de priorización y ubicación de la lógica de cascada (backend, nunca en el navegador — decisión de stack).
- Interpretación práctica del desempate por recurrencia (empates de PET casi imposibles con decimales; la recurrencia puede quedar como dato explicativo).
- Paginación y cálculo del "mes más reciente con datos".

## Deferred Ideas

- Sketches HTML del tablero (lista, tarjeta, panel de explicación, KPIs) — siguiente actividad sugerida: `/gsd-sketch`.
- Mini-gráficas / análisis visual de franjas horarias — descartado por ahora (texto destacado).
- Reportes de horas más críticas como entregable propio — posible feature futura.
- Configurabilidad de umbrales de bandas (COMP-03) — Fase 4.
