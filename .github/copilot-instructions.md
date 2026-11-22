<!-- GSD:project-start source:PROJECT.md -->

## Project

**Cali Previene**

Aplicación web que convierte la información de la **Plataforma central CGM Cali y analítica de tráfico** (operada por ENRUTA) en **prioridades explicadas, recomendaciones y decisiones registradas** para la Secretaría de Movilidad de Santiago de Cali. La plataforma detecta eventos *nearness* (casi-accidentes, medidos con PET — Post-Encroachment Time) en las intersecciones SAST monitoreadas; hoy esa información está prácticamente sin usar por la autoridad de tránsito.

Cali Previene consume esos eventos, los prioriza con reglas transparentes (actor vulnerable primero — motociclistas en el piloto —, luego PET ascendente), muestra el video como evidencia, sugiere recomendaciones de intervención parametrizadas con agentes de tránsito, registra la decisión (quién, cuándo), la evidencia de ejecución y compara el antes/después por intersección.

**Idioma del producto y de la documentación: español (Colombia).**

**Core Value:** Que un funcionario de la Secretaría identifique sin ayuda qué casi-accidente atender primero, entienda por qué, decida con una recomendación explicada y quede registro — para **prevenir accidentes antes de que ocurran**, empezando por los actores viales más vulnerables. En el piloto el actor prioritario es el **motociclista**; la meta es cubrir también al **peatón** cuando la plataforma entregue esos datos.

### Constraints

- **Institucional:** el producto debe sobrevivir a cambios de administración pública — documentación, operación por ENRUTA, sin dependencia de personas específicas.
- **Marca/nomenclatura:** en interfaz y entregables la fuente se llama "Plataforma central CGM Cali y analítica de tráfico". **No usar el nombre ni el logo de Vialyzer** (sin autorización).
- **Datos controlados:** no presentar como reales cifras no autorizadas; datos simulados claramente marcados mientras llegue el acceso autorizado.
- **Protección de datos:** Ley 1581 de 2012 (habeas data) aplica a videos de personas en espacio público. Nivel de seguridad exigido [POR CONFIRMAR].
- **Crédito público:** es de la Secretaría y sus agentes; ENRUTA aparece como aliado técnico, sin protagonismo. No modelar conflicto ENRUTA vs Secretaría.
- **Accesibilidad básica:** contraste, foco visible, escritorio y móvil.
- **Equipo pequeño:** Melissa + apoyo de TI de ENRUTA + agentes de IA.

<!-- GSD:project-end -->

<!-- GSD:stack-start source:research/STACK.md -->

## Technology Stack

## User Constraints

### Locked Decisions

- Aplicación web completa (backend + BD + autenticación) — NO un HTML estático (decisión 2026-11-14)
- Debe operar con datos simulados marcados y fuente intercambiable (DATA-03)
- Usuarios no técnicos: usabilidad ante todo; interfaz en español (Colombia)
- Equipo pequeño: Melissa + apoyo TI ENRUTA + agentes de IA
- Debe sobrevivir a cambios de administración: operable por ENRUTA sin dependencia de personas

### Agent's Discretion

- Framework frontend/backend concreto, mientras ENRUTA no fije preferencia
- Motor de base de datos para el piloto

### Deferred Ideas (OUT OF SCOPE)

- Integración en tiempo real con sistemas de la ciudad
- Infraestructura empresarial / Kubernetes / alta disponibilidad
- Apps móviles nativas (se exige responsive, no nativo)

## Resumen ejecutivo

## Candidatos recomendados (en orden de preferencia)

### Opción A — Stack JavaScript/TypeScript unificado (RECOMENDADA)

| Capa | Tecnología | Por qué |
|------|-----------|---------|
| Frontend | React (Vite) + Bootstrap 5 | Ecosistema maduro; Bootstrap da componentes accesibles listos; el PMV ya usa Bootstrap-like CSS |
| Backend | Node.js + Express (o NestJS si prefieren estructura) | Un solo lenguaje en todo el proyecto; enorme base de conocimiento para agentes de IA |
| Base de datos | PostgreSQL | Estándar confiable, gratuito, maneja bien datos relacionales + JSON; fácil de operar |
| Auth | Sesiones + roles simples (o Keycloak si exige SSO) | 4 roles fijos; no se necesita identidad federada en el piloto |
| Exportación | Puppeteer/React-PDF (PDF) + SheetJS (Excel) | Ambos maduros y sin licencias restrictivas |
| Despliegue | Docker Compose en servidor de ENRUTA o VM de nube simple | Un solo archivo define todo; portable si cambia el hosting |

### Opción B — Stack Python

| Capa | Tecnología | Por qué |
|------|-----------|---------|
| Frontend | React (Vite) | Igual que A |
| Backend | Django (con admin incluido) o FastAPI | Django Admin regala un panel de administración (gestión de catálogo, usuarios) — valioso para ENRUTA |
| Base de datos | PostgreSQL | Igual que A |

### Opción C — Low-code / BI tool (descartada como base, válida como complemento)

## Decisiones de stack ya fijadas (independientes de A/B/C)

- **Motor de priorización en el backend**, no en el navegador: las reglas (motociclista primero en piloto → PET → recurrencia) deben ser auditables y ajustables sin tocar UI.
- **Fuente intercambiable:** capa de ingesta desacoplada (interfaz única: `ProveedorEventos`), con implementación simulada y futuras implementaciones API/CSV.
- **Almacén de video por referencia:** `video_url` en BD; los archivos viven donde la plataforma los sirva (hoy: clips demo locales marcados; mañana: API de clips CGM).
- **Responsive obligatorio** (escritorio + móvil), contraste y foco visible (accesibilidad básica).
- **Todo en español** desde el código (literales centralizados) hasta los documentos exportados.

## Preguntas para la reunión con TI de ENRUTA (bloquean la decisión final)

## Riesgos

| Riesgo | Mitigación |
|--------|-----------|
| ENRUTA fija un stack distinto a A/B | Las fases 2–5 no dependen del stack concreto; Phase 1 absorbe el cambio |
| Nadie en ENRUTA puede operar Node/Python a largo plazo | Documentación de operación desde Phase 1 (restricción institucional) |
| SSO corporativo exigido tardíamente | Auth aislada detrás de interfaz propia; sustituible |
| Crecimiento a toda la ciudad (v2) | PostgreSQL y arquitectura por capas escalan sin rediseño |
<!-- GSD:stack-end -->

<!-- GSD:conventions-start source:CONVENTIONS.md -->

## Conventions

Conventions not yet established. Will populate as patterns emerge during development.
<!-- GSD:conventions-end -->

<!-- GSD:architecture-start source:ARCHITECTURE.md -->

## Architecture

Architecture not yet mapped. Follow existing patterns found in the codebase.
<!-- GSD:architecture-end -->

<!-- GSD:skills-start source:skills/ -->

## Project Skills

No project skills found. Add skills to any of: `.github/skills/`, `.agents/skills/`, `.cursor/skills/`, `.github/skills/`, or `.codex/skills/` with a `SKILL.md` index file.
<!-- GSD:skills-end -->

<!-- GSD:sketch-findings-start -->

- **Sketch findings for Movial** (design decisions, CSS patterns, visual direction) → `Skill("sketch-findings-movial")`
<!-- GSD:sketch-findings-end -->

<!-- GSD:workflow-start source:GSD defaults -->

## GSD Workflow Enforcement

Before using Edit, Write, or other file-changing tools, start work through a GSD command so planning artifacts and execution context stay in sync.

Use these entry points:
- `/gsd-fast` for a trivial task inline, with no subagents and no PLAN.md
- `/gsd-quick` for small fixes, doc updates, and ad-hoc tasks
- `/gsd-debug` for investigation and bug fixing
- `/gsd-execute-phase` for planned phase work

Do not make direct repo edits outside a GSD workflow unless the user explicitly asks to bypass it.
<!-- GSD:workflow-end -->

<!-- GSD:profile-start -->

## Developer Profile

> Profile not yet configured. Run `/gsd-profile-user` to generate your developer profile.
> This section is managed by `generate-claude-profile` -- do not edit manually.
<!-- GSD:profile-end -->
