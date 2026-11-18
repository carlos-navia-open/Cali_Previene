# Phase 1: Base técnica y modelo de datos por evento - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-11-16
**Phase:** 1-Base técnica y modelo de datos por evento
**Areas discussed:** Stack de arranque, Eventos simulados, Marcación 'simulado', Fuente intercambiable, Estructura del proyecto, Frontend en Fase 1, Estrategia de pruebas, Gestión de clips demo, Modelo del evento: actores, Agregados en la BD, Documentación en el repo

---

## Stack de arranque

| Option | Description | Selected |
|--------|-------------|----------|
| Opción A ya | Node/Express + PostgreSQL + React | |
| Esperar a ENRUTA | Bloquea la fase hasta la reunión con TI | |
| Opción B (Python) | Django + PostgreSQL + React | ✓ |

**User's choice:** Opción B adaptada, con ajuste por restricciones de entorno (respuesta libre).
**Notes:** El usuario aclaró que es un proyecto de grado de maestría, sin producción/desarrollo, que corre en su equipo personal — y que este equipo es empresarial y no permite instalar cosas. Preguntó por uv y otra BD. Ajuste propuesto y confirmado ("si"): FastAPI + uv + SQLite + React/Vite. Verificado en terminal: Node v22.15.0, npm 10.9.2, uv 0.13.8, Python 3.11.9, git 2.54.0. En la segunda pregunta (Docker vs local) respondió con la restricción de entorno — Docker quedó fuera. En el cierre añadió: "el front debe ser con typescript".

## Eventos simulados

| Option | Description | Selected |
|--------|-------------|----------|
| Sintéticos calibrados | Eventos individuales cuyos promedios coinciden con el JSON CGM | ✓ |
| Aleatorios simples | Sin calibración; los números no cuadrarían con el ejemplo | |
| Fixture mínimo manual | Pocos eventos escritos a mano | |

**User's choice:** Sintéticos calibrados.
**Notes:** Preguntas adicionales de la misma área: distribución temporal → con horas pico; coherencia de ranking → respetar el ranking de peligrosidad del JSON CGM; video_url → clips locales en el repo (opción 1) + aclaración del usuario: "la idea es que el video grabe 10 segundos antes de que ocurra el casi accidente para que el agente logre evidenciar la posible causa, más que grabaciones posteriores al casi accidente, por ende son videos muy cortos".

## Marcación 'simulado'

| Option | Description | Selected |
|--------|-------------|----------|
| Ambos (bandera + banner global) | Máxima transparencia | |
| Solo banner global | Simple, pero riesgo de mezclar fuentes sin distinción | |
| Solo bandera por evento | Dato íntegro, interfaz limpia | ✓ |

**User's choice:** Solo bandera por evento.
**Notes:** En visibilidad (etiqueta visible vs metadata técnica) eligió la opción 2 con aclaración: "al momento de enseñar el aplicativo explicaré a la audiencia que son datos simulados, pero que no lo diga todo el tiempo para que sea una interfaz limpia". Se planteó la tensión con VIDEO-02 (rótulo "CLIP DE DEMOSTRACIÓN" en el reproductor): decidió **mantener el rótulo en clips**. En convivencia de fuentes respondió: "actualmente utilizaremos datos simulados pero a futuro lo conectaremos con datos reales y los simulados deben borrarse" → todo-o-nada con purga de simulados.

## Fuente intercambiable

| Option | Description | Selected |
|--------|-------------|----------|
| Por configuración | Conmutador vía .env/config, sin tocar código | (implícita) |
| Desde la UI de admin | Funcionalidad de administración de Fase 5 | |

**User's choice:** No respondió el mecanismo directamente; aclaró: "actualmente el simulado es el excel que ya tienes, a futuro los datos reales vendrían de un API". El mecanismo de conmutación quedó a discreción del agente (config).
**Notes:** Ingesta: eligió comando manual pero añadió "que pueda ejecutarlo desde la interfaz". Catálogos: eventos + catálogos de referencia (intersecciones y actores como tablas propias). Purga/recarga también desde la UI.

## Estructura del proyecto

| Option | Description | Selected |
|--------|-------------|----------|
| cali-previene/ con backend y frontend | Monorepo junto a Idea/, separación clara | ✓ |
| En la raíz del workspace | Mezcla código con documentación | |

**User's choice:** cali-previene/ con backend y frontend.
**Notes:** Git desde el día 1 (el agente inicializa; el usuario hace los commits — regla global: el agente nunca hace commit ni staging).

## Frontend en Fase 1

| Option | Description | Selected |
|--------|-------------|----------|
| Cascarón completo | Marca, navegación, Bootstrap; ingesta en /admin | ✓ |
| Página mínima | Solo botones técnicos | |

**User's choice:** Cascarón completo.
**Notes:** La página de ingesta incluye resumen de estado (cantidad de eventos, periodo, fuente cargada).

## Estrategia de pruebas

| Option | Description | Selected |
|--------|-------------|----------|
| Lo crítico con pytest | Solo calibración y contrato del proveedor | |
| Cobertura amplia | Backend + frontend automatizados | ✓ |
| Sin pruebas por ahora | Verificación manual | |

**User's choice:** Cobertura amplia.
**Notes:** Herramientas: pytest (backend) + Vitest/Testing Library (frontend), comando único desde la raíz.

## Gestión de clips demo

| Option | Description | Selected |
|--------|-------------|----------|
| Banco libre de derechos | Pexels/Pixabay, acreditados en README | ✓ |
| Grabación propia | Autenticidad pero riesgos Ley 1581 | |
| Placeholder único | Mínimo, repetitivo | |

**User's choice:** Banco libre de derechos.
**Notes:** Cantidad: 3–5 clips, uno por intersección. Ubicación: servidos por el backend (backend/static/clips/), coherente con video por referencia. Versionamiento: **descarga por script** (los clips NO van a git — desviación de la recomendación, decisión del usuario).

## Modelo del evento: actores

| Option | Description | Selected |
|--------|-------------|----------|
| Actor principal + secundario | Fiel al PET, simple de priorizar | ✓ |
| Un solo actor | Simple pero objetable ante jurado | |
| Par de actores sin jerarquía | Máxima fidelidad, complica la regla | |

**User's choice:** Actor principal + secundario.
**Notes:** Para priorizar (Fase 2): solo el actor principal cuenta.

## Agregados en la BD

| Option | Description | Selected |
|--------|-------------|----------|
| Sí, tablas de agregados | Validación de calibración + línea base del comparativo | ✓ |
| Solo eventos | Agregados como archivo externo | |
| Reporte de calibración | Script que compara evento simulado vs agregado | |

**User's choice:** Opción 1 + "si puedes adiciona muchos mas datos con caracterisiticas similares para enriquecer el ejercicio".
**Notes:** Expansión de datos: más meses (ej. feb–oct 2026) y más eventos por periodo, manteniendo patrones (horas pico, ranking, proporciones por actor). Sin intersecciones nuevas fuera de las 5 SAST.

## Documentación en el repo

| Option | Description | Selected |
|--------|-------------|----------|
| Operación en el repo | README de operación + ADRs breves | |
| Todo fuera del repo | Contradice operabilidad por ENRUTA | |
| Documentación extensa | Todo lo anterior + manuales | ✓ |

**User's choice:** Documentación extensa, incluyendo manuales de usuario.
**Notes:** Los manuales documentan pantallas que aún no existen → estructura de carpetas docs/ + esqueleto en Fase 1; redacción completa en fases 2–4.

## the agent's Discretion

- Mecanismo concreto del conmutador de fuente (config vs env var).
- Estructura interna de carpetas backend/ y frontend/.
- Algoritmo estadístico de calibración del simulador.
- Convenciones REST de la API.

## Deferred Ideas

- Conector real vía API de la plataforma CGM (cuando haya acceso autorizado).
- Ingesta automática programada (scheduler) — solo con la API real.
- Intersecciones fuera de las 5 SAST — rechazado por alcance.
- Migración a PostgreSQL — solo si ENRUTA la exige.
