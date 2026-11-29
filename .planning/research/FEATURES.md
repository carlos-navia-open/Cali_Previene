# Research: Funcionalidades (Features) — Cali Previene

**Researched:** 2026-11-14
**Domain:** Producto de decisión para autoridad de tránsito (usuarios no técnicos)
**Confidence:** HIGH — derivado del alcance confirmado, las hipótesis H1–H6 y las 12 decisiones de /gsd-explore

<user_constraints>
## User Constraints

### Locked Decisions
- Flujo de 6 pantallas validado por el PMV (estructura confirmada)
- Priorización: actor vulnerable primero → PET ascendente → recurrencia de desempate (revisada 2026-11-16: en el piloto es **motociclista primero** — el Excel CGM no incluye peatones; revisada 2026-11-26: vuelve a ser **peatón primero** tras el acceso a la plataforma real — evidencia de casi-accidentes con peatón; ver PROJECT.md y .planning/decisions/2026-11-26-ajustes-comparacion-plataforma-real.md)
- Recomendaciones: catálogo por patrón + texto libre, nunca automáticas
- Video embebido con clips demo marcados
- Evidencia de ejecución la registra el ejecutor (rol operación)
- Exportación: ficha PDF, informe de decisiones, comparativo PDF, Excel crudo

### Deferred (v2 — no investigar ni planear ahora)
- Cruce con IPAT como lente de mediano plazo
- Alertas/notificaciones, más corredores, integración DATIC, medición causal
</user_constraints>

## Resumen ejecutivo

Las funcionalidades se organizan alrededor del **recorrido del usuario de decisión** (las 6 pantallas) más 4 capacidades transversales (roles, exportación, ingesta, configuración). Cada feature se mapea a la hipótesis que valida y al requisito de `REQUIREMENTS.md` que la materializa. La regla de oro del producto: **menos es más** — solo lo que sirve para decidir.

## Catálogo de features

### F1. Tablero de prioridades (Pantalla 1) — H1
| Aspecto | Detalle |
|---|---|
| Qué es | Vista completa de las intersecciones piloto, priorizada con la regla cascada; KPIs de cabecera; filtros grandes y simples (intersección, actor vial, periodo); opción de "fijar" intersecciones de interés |
| No es | Un tablero exhaustivo de indicadores; no muestra todo lo que la plataforma entrega |
| Requisitos | PRIOR-01..04 · Fase 2 |
| Señal de éxito | El usuario identifica la prioridad principal sin ayuda y explica por qué |

### F2. Detalle del evento (Pantalla 2) — H1/H3
| Aspecto | Detalle |
|---|---|
| Qué es | Ficha del evento nearness: qué ocurrió, dónde (intersección), cuándo, actores involucrados, PET con lectura en lenguaje claro ("estuvieron a 0,74 segundos de chocar") |
| No es | Un reproductor de streaming en vivo |
| Requisitos | DATA-02, PRIOR-02 · Fase 2/3 |

### F3. Evidencia y trazabilidad (Pantalla 3, panel desplegable) — H3
| Aspecto | Detalle |
|---|---|
| Qué es | Reproductor de video embebido (clip del evento, con banda "CLIP DE DEMOSTRACIÓN" mientras no hay API) + trazabilidad completa: fuente, periodo, criterio de priorización, nivel de confianza con explicación, limitaciones |
| No es | Opcional: la trazabilidad es obligatoria en toda prioridad y recomendación |
| Requisitos | VIDEO-01..03, PRIOR-02 · Fase 3 |

### F4. Recomendación (Pantalla 4) — H2
| Aspecto | Detalle |
|---|---|
| Qué es | Sugerencias del catálogo según el patrón del evento (actores, franja horaria, tipo de conflicto), cada una con tipo de intervención, descripción clara, responsable típico, plazo típico y prerrequisitos; el usuario acepta, ajusta o escribe libre |
| No es | Automática ni vinculante: la recomendación nunca es una orden |
| Requisitos | REC-01..03 · Fase 3 |

### F5. Registro de decisión (Pantalla 5) — H4/H5
| Aspecto | Detalle |
|---|---|
| Qué es | Formulario prellenado desde la recomendación elegida: acción (intervenir / solicitar validación en campo / mantener monitoreo / descartar con justificación), responsable, fecha objetivo, motivo |
| No es | Disperso: queda persistido con historial (memoria de decisión) |
| Requisitos | REC-03, REC-04 · Fase 3 |

### F6. Ejecución con evidencia (nueva vs. PMV) — H5
| Aspecto | Detalle |
|---|---|
| Qué es | El ejecutor (rol operación) ve sus casos asignados, marca ejecutada, adjunta fotos/documento/nota y fecha real; el caso pasa a seguimiento y abre la ventana "después" |
| No es | Accesible para otros roles que no sean operación (registrar) o decisión/admin (ver) |
| Requisitos | EXEC-01..03, ROLE-02 · Fase 4 |

### F7. Seguimiento y comparativo antes/después (Pantalla 6) — H5
| Aspecto | Detalle |
|---|---|
| Qué es | Memoria de decisión (caso, decisión, responsable, estado, próxima revisión) + comparativo por intersección intervenida: bandas de severidad PET (Crítico < 1 s / Alto 1–3 s / Moderado 3–5 s) antes vs. después + PET mínimo como cifra titular |
| No es | Medición causal de siniestros (eso es v2 con IPAT) |
| Requisitos | COMP-01..03, EXEC-03 · Fase 4 |

### F8. Acceso con roles (transversal)
4 roles — consulta (ve), decisión (decide/cierra), operación (registra ejecución de sus casos), administración (gestiona usuarios y catálogo). Ley 1581 de 2012 en videos y datos personales. · ROLE-01..03 · Fase 5

### F9. Exportación (transversal)
Ficha PDF del caso · informe de decisiones del periodo · comparativo PDF · Excel crudo para el Observatorio. · EXPORT-01..04 · Fase 5

### F10. Ingesta con marca de origen (transversal)
Carga de eventos (simulada hoy; API/CSV/manual [POR CONFIRMAR]) con marca `origen_carga` por fila y banner "DATOS SIMULADOS" mientras no haya datos autorizados. · DATA-01..03 · Fase 1

### F11. Administración del catálogo (transversal)
Parametrización de recomendaciones (tipos, patrones, responsables típicos, plazos, prerrequisitos) y de umbrales de bandas — rol administración, con validación conjunta Observatorio/ENRUTA [POR CONFIRMAR]. · REC-02, COMP-03 · Fase 4/5

## Matriz feature → hipótesis → requisito → fase

| Feature | Hipótesis | Requisitos | Fase |
|---------|-----------|------------|------|
| F1 Tablero prioridades | H1 | PRIOR-01..04 | 2 |
| F2 Detalle evento | H1, H3 | DATA-02, PRIOR-02 | 2–3 |
| F3 Evidencia y trazabilidad | H3 | VIDEO-01..03 | 3 |
| F4 Recomendación | H2 | REC-01..03 | 3 |
| F5 Registro de decisión | H4, H5 | REC-03, REC-04 | 3 |
| F6 Ejecución con evidencia | H5 | EXEC-01..03 | 4 |
| F7 Seguimiento y comparativo | H5 | COMP-01..03 | 4 |
| F8 Roles | H4 | ROLE-01..03 | 5 |
| F9 Exportación | H4 | EXPORT-01..04 | 5 |
| F10 Ingesta | H6 | DATA-01..03 | 1 |
| F11 Admin catálogo | H2 | REC-02, COMP-03 | 4–5 |

**Cobertura H6 (alcance mínimo):** 3–5 intersecciones con datos (simulados autorizados-marcados o reales) bastan para producir aprendizaje — F10 lo garantiza desde Phase 1.
