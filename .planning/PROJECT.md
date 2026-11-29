# Cali Previene

## What This Is

Aplicación web que convierte la información de la **Plataforma central CGM Cali y analítica de tráfico** (operada por ENRUTA) en **prioridades explicadas, recomendaciones y decisiones registradas** para la Secretaría de Movilidad de Santiago de Cali. La plataforma detecta eventos *nearness* (casi-accidentes, medidos con PET — Post-Encroachment Time) en las intersecciones SAST monitoreadas; hoy esa información está prácticamente sin usar por la autoridad de tránsito.

Cali Previene consume esos eventos, los prioriza con reglas transparentes (actor vulnerable primero — motociclistas en el piloto —, luego PET ascendente), muestra el video como evidencia, sugiere recomendaciones de intervención parametrizadas con agentes de tránsito, registra la decisión (quién, cuándo), la evidencia de ejecución y compara el antes/después por intersección.

**Idioma del producto y de la documentación: español (Colombia).**

## Core Value

Que un funcionario de la Secretaría identifique sin ayuda qué casi-accidente atender primero, entienda por qué, decida con una recomendación explicada y quede registro — para **prevenir accidentes antes de que ocurran**, empezando por los actores viales más vulnerables. En el piloto el actor prioritario es el **motociclista** (el de near-misses más cercanos a la colisión y mayor siniestralidad en Cali); la meta del producto es cubrir también al **peatón** cuando la plataforma entregue esos datos.

## Business Context

- **Customer**: Secretaría de Movilidad de Santiago de Cali (usuarios finales); ENRUTA opera la plataforma de datos y el panel como aliado técnico (posible desarrollo propio de ENRUTA).
- **Revenue model**: No aplica directamente — es el Trabajo de Grado de Melissa Ceballos Tenorio (Maestría en Estrategia Digital de Negocios, Universidad ICESI; tutor: Carlos Hugo Gómez González). Potencial: desarrollo propio de ENRUTA.
- **Success metric**: Un usuario de la Secretaría identifica la prioridad principal sin ayuda y explica por qué; el recorrido prioridad→decisión toma minutos, no horas.
- **Strategy notes**: `Idea/Context/ALCANCE_PANEL_DECISION.md` (documento maestro), `Idea/Context/como calcular nearmiss.md` (métrica PET), `Idea/Context/Panel de Decision - PMV interactivo.html` (sketch de referencia).

## Requirements

### Validated

(Ninguno aún — el PMV HTML validó flujo y lenguaje, no datos reales)

### Active

- [ ] Ingesta de datos de eventos nearness desde la Plataforma CGM (mecanismo [POR CONFIRMAR]: API, CSV o carga manual asistida)
- [ ] Motor de priorización transparente: motociclista primero (piloto) → PET ascendente → recurrencia de desempate
- [ ] 6 pantallas del flujo con datos y filtros funcionales
- [ ] Evidencia en video embebida (clips demo marcados mientras llega la API de clips)
- [ ] Trazabilidad obligatoria: fuente, periodo, criterio, confianza, limitaciones
- [ ] Recomendaciones: catálogo por patrón + texto libre, nunca automáticas
- [ ] Registro persistente de decisiones y seguimiento (memoria de decisión)
- [ ] Registro de ejecución con evidencia (fotos, documento, nota) por el rol de operación
- [ ] Comparativo antes/después: bandas de severidad + PET mínimo
- [ ] Acceso con usuarios y 4 roles: consulta, decisión, operación, administración
- [ ] Exportación: ficha PDF del caso, informe de decisiones, comparativo PDF, Excel crudo

### Out of Scope

- Modelos nuevos de visión por computador o entrenamiento de IA — se usa lo que la plataforma ya entrega.
- Semaforización / red semafórica — las intersecciones con cámaras son independientes de esa red.
- Integración en tiempo real con todos los sistemas de la ciudad — complejidad innecesaria para el piloto.
- Automatización de decisiones o ejecución automática de intervenciones — la decisión es humana.
- Medición causal de reducción de siniestros (IPAT) en v1 — queda como lente de mediano plazo (v2).
- Tablero exhaustivo con todos los indicadores — menos es más: solo lo que sirve para decidir.
- Resolver la gobernanza interinstitucional completa — se documenta como riesgo.

## Context

- **El problema no es tecnológico ni de datos:** es que la información no se convierte en decisiones oportunas. En la Secretaría solo una persona tiene usuario de la plataforma y su uso es prácticamente nulo (encuestas con TI de ENRUTA, nov. 2026).
- **Métrica base — PET (Post-Encroachment Time):** diferencia de tiempo entre que un primer actor vial abandona la zona de conflicto y que un segundo actor ingresa a ella. A menor PET, más cerca estuvo el accidente; PET < 1 s = alto riesgo (ej. 0,74 s en demos del proveedor). El panel **no calcula PET: lo consume, prioriza y explica**.
- La plataforma CGM ya integra IPATs, siniestros, infracciones y conteos por 8 categorías de actores viales.
- Hoy la plataforma es streaming 24/7 **sin clips almacenados por evento**; el guardado de videoclips es funcionalidad futura con acceso por API.
- Usuarios no técnicos: agentes de tránsito y funcionarios públicos. Usabilidad a prueba de cualquier nivel tecnológico.
- Validación con usuarios en curso: 4 personas de TI de ENRUTA y 3 del Observatorio de Movilidad, con la "tarjeta del experimento" de ICESI (Hipótesis, Prueba, Señal, Decisión).

## Constraints

- **Institucional:** el producto debe sobrevivir a cambios de administración pública — documentación, operación por ENRUTA, sin dependencia de personas específicas.
- **Marca/nomenclatura:** en interfaz y entregables la fuente se llama "Plataforma central CGM Cali y analítica de tráfico". **No usar el nombre ni el logo de Vialyzer** (sin autorización).
- **Datos controlados:** no presentar como reales cifras no autorizadas; datos simulados claramente marcados mientras llegue el acceso autorizado.
- **Protección de datos:** Ley 1581 de 2012 (habeas data) aplica a videos de personas en espacio público. Nivel de seguridad exigido [POR CONFIRMAR].
- **Crédito público:** es de la Secretaría y sus agentes; ENRUTA aparece como aliado técnico, sin protagonismo. No modelar conflicto ENRUTA vs Secretaría.
- **Accesibilidad básica:** contraste, foco visible, escritorio y móvil.
- **Equipo pequeño:** Melissa + apoyo de TI de ENRUTA + agentes de IA.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Nombre del producto: "Cali Previene" | Claro, centrado en prevención, tono de programa institucional, cero jerga | ✓ |
| App completa (backend + BD + auth); HTML del PMV como sketch | El flujo exige persistencia, roles, video e ingesta | ✓ |
| Unidad de datos: evento nearness (no "corredor" genérico) | El agente decide sobre eventos concretos con video, no promedios | ✓ |
| Priorización: peatón primero → PET asc → recurrencia de desempate | Protege al actor más vulnerable; explicable sin caja negra | ⚠️ Revisada 2026-11-16 |
| Priorización de piloto: motociclista primero → PET asc → recurrencia | El Excel CGM no trae peatones; la Motocicleta tiene el menor TTC en las 5 intersecciones (2,3–2,7 s) y es el actor con mayor siniestralidad en Cali. Al llegar datos de peatón (pregunta abierta #8), la regla vuelve a peatón primero | Revertida a peatón primero — 2026-11-26 |
| Recomendaciones: catálogo por patrón + texto libre | Accionable (H2) sin ser automática; parametrizable con agentes | ✓ |
| Severidad: bandas PET 1/3/5 s + PET mínimo titular | Explicable para no técnicos; umbral 1 s es el propio de la plataforma; 3/5 s [POR VALIDAR] | ✓ |
| Video: reproductor embebido con clips demo marcados | La plataforma no guarda clips aún (futura API); experiencia completa para demo de aprobación | ✓ |
| Rutina del agente: vista completa + filtros + fijar intersecciones | Flexible sin gestión de asignaciones en v1 | ✓ |
| Evidencia de ejecución: la registra el ejecutor (rol operación) | Trazabilidad real; cierra vacío del PMV frente a idea.md | ✓ |
| Roles: consulta, decisión, operación, administración | El ejecutor necesita cuenta propia para registrar evidencia | ✓ |
| Comparativo antes/después promovido a v1 | idea.md lo exige como parte del flujo; es descriptivo, no causal | ✓ |
| Exportación: ficha PDF, informe, comparativo PDF, Excel crudo | Comités y análisis propios del Observatorio | ✓ |
| Cifras de críticos: banda congelada "crítico" como criterio único; recurrencia del detalle acotada al mes del evento | Coherencia tablero ↔ detalle y rótulos honestos (fuente: acceso a la plataforma real, 25-nov-2026) — memo en .planning/decisions/2026-11-26-ajustes-comparacion-plataforma-real.md | ✓ 2026-11-26 |
| Comparativo: ventana "después" incompleta muestra "Pendiente"; el generador modela un efecto de intervención simulado y documentado (≈ −35 % eventos, PET medio ×≈ 2) para el escenario demo | La interfaz deja de presentar parciales como finales; el % de disminución se calcula en backend (fuente: acceso a la plataforma real, 25-nov-2026) | ✓ 2026-11-26 |
| Caso vencido del demo (Carrera 56 - Calle 9): se nombra con una recomendación real del catálogo en la siembra | Conserva la demostración del estado "Vencida" (fuente: acceso a la plataforma real, 25-nov-2026); alternativa descartada: retirarlo del demo | ✓ 2026-11-26 |

---
*Last updated: 2026-11-26 (4 decisiones de la comparación con la plataforma real; memo en .planning/decisions/)*
