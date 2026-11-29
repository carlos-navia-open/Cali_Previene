# Research: Stack Tecnológico — Cali Previene

**Researched:** 2026-11-14
**Domain:** Aplicación web full-stack para sector público (piloto)
**Confidence:** MEDIUM — decisión final [POR CONFIRMAR] con TI de ENRUTA (pregunta abierta #3 del alcance)

> **✅ RESUELTA 2026-11-16 — Decisión D-01 (ver `.planning/phases/01-base-t-cnica-y-modelo-de-datos-por-evento/01-CONTEXT.md`):**
> la decisión se cerró al planear la Fase 1, sin esperar la reunión con TI de ENRUTA, por la restricción dura de entorno (D-02: el equipo de Melissa no permite instalar software — sin Docker Desktop ni PostgreSQL como servicio).
>
> **Stack elegido (variante de la Opción B):** Python + **FastAPI** + **SQLite** (archivo local) en el backend, **React + Vite + TypeScript + Bootstrap 5** en el frontend, gestionados con **uv** y **npm**. **Sin Docker.** PostgreSQL y Alembic se introducen solo si ENRUTA los exige y llegan datos reales (D-03) — la capa `ProveedorEventos` deja el cambio contenido. Las opciones A/B/C de abajo se conservan como registro de la investigación; el registro de la decisión vivirá en el ADR 0001 (plan 01-04 de la Fase 1).

<user_constraints>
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
</user_constraints>

## Resumen ejecutivo

El stack debe optimizar para: **simplicidad operativa por un equipo pequeño**, **despliegue donde ENRUTA pueda sostenerlo** (on-premise o nube simple), y **velocidad de desarrollo con agentes de IA**. La restricción dominante no es técnica sino institucional: TI de ENRUTA debe poder operarlo y actualizarlo sin depender de una sola persona. Por eso la recomendación prima tecnologías aburridas, populares y bien documentadas sobre las más modernas o performantes.

**~~La decisión final se pospone deliberadamente~~ → DECIDIDA (2026-11-16, D-01):** la restricción dominante resultó ser el entorno (D-02: el equipo de Melissa no permite instalar software — sin Docker Desktop ni PostgreSQL como servicio), así que la decisión se cerró al planear la Fase 1 sin esperar la reunión con TI de ENRUTA: **Python + FastAPI + SQLite** (backend), **React + Vite + TypeScript + Bootstrap 5** (frontend), gestionados con **uv** y **npm**, **sin Docker**. La reunión con TI de ENRUTA queda para el despliegue del piloto, no para la elección de stack. El diseño de fases hace que siga siendo barato de cambiar: la capa `ProveedorEventos` y el ORM contienen el cambio a PostgreSQL si ENRUTA lo exige (D-03).

## Candidatos evaluados (registro histórico — decisión cerrada en D-01)

### Opción A — Stack JavaScript/TypeScript unificado (descartada 2026-11-16)

> **Por qué se descartó:** exige Node en operación y **Docker Compose** para despliegue; D-02 prohíbe instalaciones y Docker en el equipo de desarrollo. Sus tablas de abajo se conservan tal cual se investigaron — **NO reflejan el stack elegido** (PostgreSQL y Docker quedaron fuera, D-01).

| Capa | Tecnología | Por qué |
|------|-----------|---------|
| Frontend | React (Vite) + Bootstrap 5 | Ecosistema maduro; Bootstrap da componentes accesibles listos; el PMV ya usa Bootstrap-like CSS |
| Backend | Node.js + Express (o NestJS si prefieren estructura) | Un solo lenguaje en todo el proyecto; enorme base de conocimiento para agentes de IA |
| Base de datos | ~~PostgreSQL~~ | Descartada para el piloto: requiere servicio instalado (D-02); sustituida por SQLite |
| Auth | Sesiones + roles simples (o Keycloak si exige SSO) | 4 roles fijos; no se necesita identidad federada en el piloto |
| Exportación | Puppeteer/React-PDF (PDF) + SheetJS (Excel) | Ambos maduros y sin licencias restrictivas |
| Despliegue | ~~Docker Compose~~ | Descartado (D-01/D-02): sin Docker; demo local con uvicorn en 127.0.0.1 |

**Pros:** un lenguaje, contratación de conocimiento fácil, mejor soporte para desarrollo asistido por IA, todo gratuito.
**Contras:** Node requiere que alguien del equipo lo conozca; TypeScript recomendado para reducir errores.

### Opción B — Stack Python (ELEGIDA como variante FastAPI + SQLite — D-01)

| Capa | Tecnología | Por qué |
|------|-----------|---------|
| Frontend | React (Vite) + Bootstrap 5 + TypeScript | Igual que A; Bootstrap da componentes accesibles listos (D-19) |
| Backend | **FastAPI** (elegido sobre Django) | Ligero, OpenAPI/Swagger automático (D-26); Django Admin no se necesita en Fase 1 y trae convenciones pesadas |
| Base de datos | **SQLite** (archivo local, incluido en stdlib de Python) | Sin instalación de servicio (D-02); migración a PostgreSQL trivial vía capa de datos desacoplada (D-03) |
| Auth | Diferido a Fase 5 (ROLE-01..03) | Sesiones + roles simples; no se necesita identidad federada en el piloto |
| Exportación | Se elige en Fase 5 (librerías Python para PDF/Excel) | EXPORT-01..04 son de Fase 5 |
| Despliegue | **Sin Docker** (D-01): uvicorn local en 127.0.0.1; despliegue ENRUTA se define con TI | D-02 prohíbe instalaciones; demo en el equipo de Melissa |

**Pros:** Python es común en equipos de datos (perfil Observatorio); FastAPI valida con Pydantic y documenta solo; todo corre portable (uv/npm).
**Contras:** dos lenguajes (Python + JS/TS); FastAPI no trae panel admin (no requerido en Fase 1).

**Pros:** Django Admin ahorra semanas de CRUD administrativo; Python es común en equipos de datos (perfil Observatorio).
**Contras:** dos lenguajes (Python + JS); Django trae convenciones propias.

### Opción C — Low-code / BI tool (descartada como base, válida como complemento)
Power BI / Metabase / Retool sobre la BD. **Por qué no como base:** el producto no es un tablero sino un flujo de decisión con registro, evidencia y roles; esas herramientas no modelan bien el flujo de 6 pasos ni el registro de ejecución. **Cuándo sí:** como capa de análisis libre para el Observatorio (v2), complementando —no reemplazando— la app.

## Decisiones de stack ya fijadas (independientes de A/B/C)

- **Motor de priorización en el backend**, no en el navegador: las reglas (actor prioritario → PET → recurrencia; en el piloto motociclista primero, revisada 2026-11-16; revisada 2026-11-26: el actor prioritario vuelve a ser **peatón** tras el acceso a la plataforma real — ver PROJECT.md y .planning/decisions/2026-11-26-ajustes-comparacion-plataforma-real.md) deben ser auditables y ajustables sin tocar UI.
- **Fuente intercambiable:** capa de ingesta desacoplada (interfaz única: `ProveedorEventos`), con implementación simulada y futuras implementaciones API/CSV.
- **Almacén de video por referencia:** `video_url` en BD; los archivos viven donde la plataforma los sirva (hoy: clips demo locales marcados; mañana: API de clips CGM).
- **Responsive obligatorio** (escritorio + móvil), contraste y foco visible (accesibilidad básica).
- **Todo en español** desde el código (literales centralizados) hasta los documentos exportados.

## Preguntas para la reunión con TI de ENRUTA (condicionan el despliegue del piloto — ya no bloquean la elección de stack, cerrada en D-01)

1. ¿Qué stack soporta su equipo de TI para operar y evolucionar el producto?
2. ¿Dónde puede alojarse: infraestructura propia de ENRUTA, nube (cuál), restricciones decontratación?
3. ¿Existe requisito de SSO corporativo o de la Secretaría para autenticación?
4. ¿Qué exigencias de seguridad aplican (pregunta #4 del alcance): certificados, backups, pruebas de intrusión?
5. ¿Hay políticas sobre datos personales en video (Ley 1581) que condicionen dónde se almacenan las referencias?

## Riesgos

| Riesgo | Mitigación |
|--------|-----------|
| ENRUTA fija un stack distinto a A/B | Las fases 2–5 no dependen del stack concreto; Phase 1 absorbe el cambio |
| Nadie en ENRUTA puede operar Node/Python a largo plazo | Documentación de operación desde Phase 1 (restricción institucional) |
| SSO corporativo exigido tardíamente | Auth aislada detrás de interfaz propia; sustituible |
| Crecimiento a toda la ciudad (v2) | SQLite cubre el piloto; la capa de datos desacoplada permite migrar a PostgreSQL sin rediseño (D-03) |
