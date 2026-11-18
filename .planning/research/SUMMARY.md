# Project Research Summary — Cali Previene

**Researched:** 2026-11-14
**Session:** /gsd-explore (12 decisiones confirmadas) + inicialización /gsd-new-project
**Confidence:** HIGH — investigación derivada del alcance del proyecto (`Idea/Context/ALCANCE_PANEL_DECISION.md`), del contexto técnico (`como calcular nearmiss.md`) y del conocimiento del dominio; decisión final de stack [POR CONFIRMAR] con TI de ENRUTA.

## Key Findings

**Stack (STACK.md):** Opción recomendada: stack JavaScript/TypeScript unificado (React + Node/Express + PostgreSQL, despliegue Docker Compose) por operabilidad con equipo pequeño y soporte para desarrollo asistido por IA; alternativa fuerte: Django (admin incluido). Decisión final diferida a la reunión con TI de ENRUTA — el diseño de fases la hace barata de cambiar. Ya fijado: priorización en backend, capa `ProveedorEventos` intercambiable, video por referencia, responsive + accesibilidad básica, todo en español.

**Features (FEATURES.md):** 11 features organizadas alrededor del recorrido de decisión de 6 pantallas + 4 transversales (roles, exportación, ingesta con marca de origen, admin de catálogo). Cada feature mapea a una hipótesis (H1–H6) y a requisitos concretos. Las nuevas vs. el PMV: ejecución con evidencia (F6), comparativo antes/después (F7), ingesta con marca de origen (F10).

**Architecture (ARCHITECTURE.md):** Tres capas con monolito modular. Núcleo: la **prioridad se calcula, no se persiste** (regla cascada ajustable sin migraciones); el origen del dato se marca por fila (`origen_carga`); la ejecución abre la ventana "después" del comparativo; la evidencia es polimórfica (foto/doc/nota). Diagrama canónico: `Idea/Context/arquitectura-cali-previene.mmd`.

**Pitfalls (PITFALLS.md):** Los riesgos dominantes no son técnicos: P1 "segunda plataforma que nadie usa" (adopción), P2 datos simulados sin marca (credibilidad), P3 agregar el nearness en promedios (pierde el core value), P4 sobre-prometer causalidad del antes/después, P5 dependencia de una persona (resiliencia institucional). Todos con mitigación asignada a fase.

## Table Stakes (lo que los usuarios esperan)

- Tablero priorizado que responde "¿qué requiere mi atención primero?" sin capacitación
- Trazabilidad visible en cada prioridad (fuente, periodo, criterio, confianza, limitaciones)
- Video del evento como evidencia
- Registro persistente de decisiones con responsable y fecha
- Exportación a PDF/Excel para comités
- Acceso con usuarios y roles
- Interfaz en español, accesible desde escritorio y móvil

## Implications for Roadmap

1. **Phase 1 absorbe las decisiones de stack y el modelo por evento** — el resto de fases no depende del stack concreto, así la decisión con ENRUTA puede llegar tarde sin bloquear.
2. **La marca de datos simulados es requisito de modelo (Fase 1), no parche de UI** — protege la credibilidad institucional (P2).
3. **El comparativo (Fase 4) necesita que la ejecución con evidencia exista primero** — la fecha real de ejecución abre la ventana "después"; por eso F6 precede a F7.
4. **Roles y exportación cierran el proyecto (Fase 5)** — son transversales y su ausencia no bloquea el aprendizaje temprano con usuarios.
5. **Cada fase debe validarse con usuarios reales** (tarjeta del experimento ICESI) — no solo al final; H1–H5 se prueban por fase.

## Sources

- `Idea/Context/ALCANCE_PANEL_DECISION.md` — documento maestro del alcance (actualizado en sesión /gsd-explore 2026-11-14 con 12 decisiones confirmadas)
- `Idea/Context/como calcular nearmiss.md` — métrica PET y funcionamiento de la Plataforma CGM
- `Idea/Context/Panel de Decision - PMV interactivo.html` — PMV navegable (sketch de flujo)
- `Idea/idea.md` — visión original de Melissa Ceballos Tenorio
- `.planning/research/STACK.md`, `FEATURES.md`, `ARCHITECTURE.md`, `PITFALLS.md` — dimensiones de esta investigación
