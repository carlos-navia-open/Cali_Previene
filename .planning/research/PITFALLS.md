# Research: Pitfalls (Riesgos y Lecciones) — Cali Previene

**Researched:** 2026-11-14
**Domain:** App web de decisión vial para sector público colombiano con usuarios no técnicos
**Confidence:** HIGH — combinación de hallazgos del contexto del proyecto y patrones conocidos del dominio

<user_constraints>
## User Constraints

### Locked Decisions relevantes
- Usuarios no técnicos (agentes de tránsito, funcionarios) — usabilidad ante todo
- No usar nombre/logo "Vialyzer"; la fuente es "Plataforma central CGM Cali y analítica de tráfico"
- Datos simulados claramente marcados mientras no haya autorización de datos reales
- Crédito público para la Secretaría; ENRUTA como aliado técnico sin protagonismo
- La decisión es humana; el panel nunca decide

### Pitfalls fuera de alcance
- Problemas de visión por computador (la plataforma ya entrega PET)
- Gobernanza interinstitucional (se documenta como riesgo, no se resuelve)
</user_constraints>

## Resumen ejecutivo

Los riesgos de este proyecto no son principalmente técnicos: son **de adopción, de expectativas y de datos**. El producto nace de una plataforma subutilizada ("una persona con usuario, uso prácticamente nulo") — el mayor peligro es construir una segunda herramienta que nadie use. Este documento cataloga los pitfalls por categoría, con su mitigación y la fase donde debe addressed.

## Pitfalls críticos (top 5)

### P1. La "segunda plataforma que nadie usa" (adopción) — H4 en riesgo
**El peligro:** replicar el patrón de la plataforma CGM: herramienta potente, cero uso. Causas típicas: no cabe en la rutina institucional, requiere capacitación, responde a la lógica del dato y no a la del funcionario.
**Mitigación:** el criterio de éxito de la v1 es conductual ("identifica la prioridad sin ayuda, en minutos"); la rutina del agente (vista completa + filtros + fijar) se diseñó para entrada sin fricción; validar con la "tarjeta del experimento" de ICESI desde las primeras fases, no al final. **Fases 2–3, y cada pantalla.**

### P2. Presentar datos simulados como reales (credibilidad institucional)
**El peligro:** en una demo ante la Secretaría, un dato simulado sin marca se vuelve "la cifra oficial" — y destruye la confianza en el producto cuando se descubre.
**Mitigación:** marca `origen_carga` en cada fila + banner visible "DATOS SIMULADOS" + clips de video con banda "CLIP DE DEMOSTRACIÓN". Regla del alcance: nunca presentar como reales cifras no autorizadas. **Fase 1 (desde el modelo de datos), no un parche de UI.**

### P3. El nearness "en segundos" se convierte en promedio agregado (pérdida del core value)
**El peligro:** al modelar por "corredores" o promedios semanales (como el PMV), se pierde lo que hace único al producto: el evento concreto a 0,74 segundos con su video. El funcionario deja de sentir la urgencia.
**Mitigación:** decisión ya tomada — la unidad de datos es el evento nearness; la prioridad se calcula por evento, nunca se agrega antes de mostrar. **Fase 1 (modelo) y Fase 2 (tablero).**

### P4. Sobre-prometer el antes/después (expectativas del comité)
**El peligro:** que el comité interprete el comparativo de nearness como "prueba de reducción de accidentes". Con ventanas de 4 semanas, los IPAT son estadísticamente mudos; una lectura causal prematura desacredita el panel.
**Mitigación:** el comparativo se presenta como descriptivo (bandas + PET mínimo); el cruce con IPAT queda explícitamente en v2 como lente de mediano plazo; los umbrales 3/5 s marcados POR VALIDAR con Observatorio/ENRUTA. **Fase 4 (copy de la pantalla 6) y materiales de demo.**

### P5. Dependencia de una sola persona (resiliencia institucional)
**El peligro:** hoy la plataforma depende de una persona con usuario; si el panel depende de Melissa o de un técnico de ENRUTA, repite el patrón y muere con el cambio de administración.
**Mitigación:** documentación de operación y despliegue como requisito de Phase 1 (no extra); config y reglas en la BD (no en código duro); roles que no dependan de cuentas personales compartidas. **Fase 1 y transversal.**

## Pitfalls de dominio (datos y métrica PET)

| # | Pitfall | Mitigación | Fase |
|---|---------|-----------|------|
| P6 | Interpretar mal el sentido del PET (mayor = peor) | El modelo nombra el campo `pet_segundos` con documentación inline: "a MENOR PET, MÁS cerca del accidente"; tests con el caso 0,74 s de referencia | 1 |
| P7 | Asumir que la plataforma entrega clips por evento (hoy NO: es streaming 24/7) | Modelo con `video_url` nullable + estrategia de clips demo marcados; contrato API [POR CONFIRMAR] con ENRUTA | 1, 3 |
| P8 | Umbrales de severidad presentados como estándar cuando 3/5 s son práctica común, no norma | Configurables en BD (COMP-03); etiquetados "por validar con Observatorio/ENRUTA" en la UI de admin | 4 |
| P9 | Doble registro de ejecución por flexibilidad de roles | Regla de estado en backend: decisión ejecutada no admite segunda ejecución sin reabrir | 4 |
| P10 | Mecanismo de ingesta asumido (API) antes de confirmar con ENRUTA | Capa `ProveedorEventos` con 3 implementaciones intercambiables; la reunión con TI ENRUTA es prerrequisito de la ingesta real, no del desarrollo | 1 |

## Pitfalls de UX para usuarios no técnicos

| # | Pitfall | Mitigación | Fase |
|---|---------|-----------|------|
| P11 | Jerga técnica en la UI ("PET", "nearness", "post-encroachment") | Lenguaje ciudadano: "casi-accidente", "estuvieron a X segundos"; el término técnico solo en la trazabilidad | 2–4 |
| P12 | Tablero sobrecargado (herencia del "miedo al tablero vacío") | Regla "menos es más" del alcance; KPIs de cabecera ≤ 4; cada pantalla responde UNA pregunta | 2 |
| P13 | Formularios de decisión que exigen escribir mucho | Prellenado desde el catálogo (REC-03); acciones como opciones, no texto libre obligatorio | 3 |
| P14 | Accesibilidad ignorada (contraste, foco, móvil) | Requisito básico del alcance: contraste, foco visible, escritorio + móvil; revisar en cada pantalla, no al final | Transversal |

## Pitfalls de proceso (con agentes de IA y GSD)

| # | Pitfall | Mitigación |
|---|---------|-----------|
| P15 | Que los planes asuman datos reales disponibles | Los planes parten de DATA-03: simulados marcados + fuente intercambiable |
| P16 | Construir el comparativo como métrica en vivo en cada render | Cálculo on-demand documentado, con agregados precalculables si el volumen crece (v2) |
| P17 | Perder decisiones de diseño entre sesiones | Ya mitigado: todo quedó en PROJECT.md Key Decisions y ALCANCE_PANEL_DECISION.md |
