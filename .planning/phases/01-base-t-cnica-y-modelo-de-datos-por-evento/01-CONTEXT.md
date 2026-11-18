# Phase 1: Base técnica y modelo de datos por evento - Context

**Gathered:** 2026-11-16
**Status:** Ready for planning

<domain>
## Phase Boundary

Aplicación web con backend (FastAPI) y base de datos (SQLite) operando con **datos simulados marcados**, modelando el **evento nearness** (intersección, fecha/hora, PET, actores involucrados, video_url) con **fuente intercambiable**. Requisitos cubiertos: DATA-01, DATA-02, DATA-03.

El frontend en esta fase es un cascarón completo (layout, marca, navegación) más una página de administración de ingesta — el tablero y el flujo del usuario llegan en fases 2–4.

</domain>

<decisions>
## Implementation Decisions

### Stack de arranque
- **D-01:** Stack: **Python + FastAPI** (backend), **SQLite** (base de datos, archivo local), **React + Vite + TypeScript + Bootstrap 5** (frontend), gestionado con **uv** para el backend y npm para el frontend. Sin Docker. — **Reversibility:** costly — la capa de datos queda aislada detrás de la interfaz `ProveedorEventos`, pero cambiar de BD toca modelos y scripts de ingesta; TypeScript es contracto del código front desde el día 1.
- **D-02:** Justificación de la restricción: es un proyecto de grado de maestría, sin entornos de producción/desarrollo; corre en el equipo personal de Melissa, que es empresarial y **no permite instalar software** (ni Docker Desktop ni PostgreSQL como servicio). Todo el toolchain verificado disponible: Node v22.15.0, npm 10.9.2, uv 0.13.8, Python 3.11.9, git 2.54.0.
- **D-03:** SQLite es suficiente para el piloto; la migración a PostgreSQL (si ENRUTA la exige) es trivial gracias a la capa de datos desacoplada.

### Eventos simulados
- **D-04:** Generación de **eventos individuales sintéticos calibrados** contra los agregados del JSON CGM (`Idea/Context/Datos/datos-cgm-jun-ago-2026.json`): los promedios de TTC y volúmenes por intersección×periodo×actor deben coincidir con el ejemplo CGM. El PET de cada evento se distribuye alrededor del TTC del actor. Trazable y defendible en la tesis.
- **D-05:** Distribución temporal **con horas pico** (mañana/tarde/noche) para que los filtros por franja horaria (que usará el catálogo de recomendaciones en Fase 3) muestren patrones realistas.
- **D-06:** Coherencia con el **ranking de peligrosidad** del JSON CGM: la intersección más peligrosa del Excel queda también con los eventos más críticos en la app.
- **D-07:** Enriquecimiento: además de calibrar con jun–ago 2026, el generador **expande a más meses** (ej. feb–oct 2026) y más eventos por periodo, manteniendo los patrones (horas pico, ranking, proporciones por actor). No se inventan intersecciones nuevas (quedarse con las 5 SAST del piloto).
- **D-08:** Videos: los clips graban **~10 segundos ANTES del casi-accidente** (evidencia pre-evento para que el agente evidencie la posible causa, no grabaciones posteriores) — videos muy cortos.

### Marcación 'simulado'
- **D-09:** Bandera `es_simulado` en cada evento (BD y API). **Sin banner global** y **sin etiqueta visual por evento** en la interfaz — interfaz limpia; Melissa explica verbalmente en las demos que los datos son simulados.
- **D-10:** El rótulo **"CLIP DE DEMOSTRACIÓN"** dentro del reproductor de video **se mantiene** (requisito VIDEO-02, protección académica: no presentar un video ajeno como el evento real).
- **D-11:** Fuentes **todo-o-nada**: cuando lleguen datos reales, los eventos simulados **se eliminan** de la BD (no conviven con los reales).

### Fuente intercambiable
- **D-12:** Implementaciones del `ProveedorEventos`: **simulado = Excel/JSON CGM** ya extraído; **real = futura API** de la plataforma CGM. El conmutador se hace por configuración (mecanismo de conmutación a discreción del agente).
- **D-13:** Ingesta por **comando manual** (script CLI) **y también ejecutable desde la interfaz**.
- **D-14:** La página de ingesta permite **cargar y también purgar/recargar** (borrar todos los simulados y volver a cargar) desde la UI, sin tocar terminal.
- **D-15:** El seed carga **eventos + catálogos de referencia** (5 intersecciones y 6 actores viales como tablas propias) — los filtros de Fase 2 y el comparativo de Fase 4 salen casi gratis.

### Modelo del evento
- **D-16:** El evento lleva **actor_principal** (sobre el que opera la regla de priorización) y **actor_secundario opcional** (con quién casi colisiona). Fiel a la teoría del PET (dos trayectorias) y simple para priorizar.
- **D-17:** Para la regla de priorización (Fase 2), **solo el actor principal cuenta**: el evento sube si el actor principal es el prioritario (motociclista en el piloto). Regla explicable en una frase.

### Agregados en la BD
- **D-18:** Además de eventos, **tablas de agregados** con los indicadores del JSON CGM (volumen, TTC promedio, índice de peligrosidad por intersección×periodo×actor). Sirven para verificar objetivamente la calibración del simulador y dejan lista la línea base del comparativo antes/después (Fase 4).

### Frontend en Fase 1
- **D-19:** **Cascarón completo** desde ya: marca "Cali Previene", navegación base, Bootstrap 5. La página de ingesta bajo `/admin` como punto temporal; las fases 2–5 reutilizan el cascarón.
- **D-20:** La página de ingesta incluye un **resumen de estado**: cuántos eventos hay en la BD, de qué periodo y con qué fuente se cargaron.

### Gestión de clips demo
- **D-21:** Clips de **banco libre de derechos** (Pexels/Pixabay, tráfico real), descargados una vez y **acreditados en un README**. Sin dependencia de internet en la demo (después de la descarga inicial).
- **D-22:** **3–5 clips**, uno por intersección (asignación fija). Suficiente variedad sin inflar el repo.
- **D-23:** Los clips viven en una **carpeta estática del backend** (ej. `backend/static/clips/`) y `video_url` apunta ahí — coherente con video por referencia; la interfaz no cambia cuando la fuente real entregue URLs de la API de CGM.
- **D-24:** Los clips **NO se versionan en git**; un **script los descarga** del banco de videos al montar el proyecto. Repo ligero; la demo depende de un paso de descarga.

### Estrategia de pruebas
- **D-25:** **Cobertura amplia**: pytest para backend (modelos, ingesta, API) + **Vitest/Testing Library** para frontend, con comando único desde la raíz. Crítico: verificar que el generador calibra contra los agregados CGM y que se cumple el contrato `ProveedorEventos`.

### Documentación en el repo
- **D-26:** **Documentación extensa dentro del repo**: README de operación (montar, cargar datos, respaldar BD), guía de datos (cómo funciona el simulador y su calibración), ADRs breves por decisión técnica, documentación automática de la API (OpenAPI/Swagger de FastAPI) y **manuales de usuario**.
- **D-27:** Los manuales de usuario se **estructura + esqueleto** en Fase 1 (carpeta `docs/` y esqueleto de manuales); se redactan completos en las fases donde existan las pantallas (2–4), para no documentar pantallas que cambian.

### the agent's Discretion
- Mecanismo concreto del conmutador de fuente (variable de entorno vs archivo de configuración) — D-12.
- Estructura interna de carpetas dentro de `backend/` y `frontend/` (layout monorepo estándar).
- Detalles del algoritmo de calibración (distribución estadística usada para repartir PET alrededor del TTC promedio).
- Convenciones REST de la API (naming de endpoints, paginación) — técnicas, sin preferencia del usuario.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Alcance y dominio
- `Idea/Context/ALCANCE_PANEL_DECISION.md` — documento maestro del producto (flujo, reglas, preguntas abiertas).
- `Idea/Context/como calcular nearmiss.md` — definición de la métrica PET / near-miss.
- `.planning/REQUIREMENTS.md` — requisitos DATA-01..03 (esta fase) y el resto del v1 para contexto.

### Datos de ejemplo (fuente del simulador)
- `Idea/Context/Datos/datos-cgm-jun-ago-2026.json` — fuente completa del proveedor simulado: pesos de severidad, glosario, ranking de peligrosidad, métricas por intersección×periodo×actor.
- `Idea/Context/Datos/datos-cgm-jun-ago-2026.csv` — formato largo (60 filas) para ingesta.
- `Idea/Context/Datos/README.md` — estructura de los datos y hallazgos clave (datos agregados, no hay peatones, TTC faltantes a tolerar).
- `Idea/Context/Datos/_extraer_cgm.py` — script de extracción re-ejecutable si llega un Excel nuevo.

### Referencia visual
- `Idea/Context/Panel de Decision - PMV interactivo.html` — sketch del PMV (valida flujo y lenguaje; no es el producto).

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- No existe código fuente aún — la Fase 1 parte de cero.
- `Idea/Context/Datos/` (JSON/CSV) es el activo principal: alimenta el generador de eventos simulados.
- `_extraer_cgm.py` demuestra el manejo de los datos fuente (openpyxl) — referencia para el script de ingesta.

### Established Patterns
- Sin patrones de código establecidos; las convenciones nacen en esta fase (quedarán registradas en CONVENTIONS.md conforme emerjan).
- Patrón de datos confirmado: el Excel CGM trae **agregados** por intersección×periodo×actor, con celdas TTC faltantes (tolerarlas) y una TTC=0.

### Integration Points
- `video_url` por referencia → carpeta estática del backend hoy, API de clips CGM mañana (D-23).
- `ProveedorEventos` como única frontera de ingesta — el conector real (API CGM) se enchufará sin tocar interfaz (DATA-03).

</code_context>

<specifics>
## Specific Ideas

- **Video pre-evento:** los clips deben mostrar los ~10 segundos ANTES del casi-accidente para evidenciar la causa — no grabaciones posteriores (D-08). Es un requisito conceptual del producto, no solo del simulador.
- **Interfaz limpia:** Melissa explicará verbalmente en las demos que los datos son simulados; la interfaz no debe gritarlo todo el tiempo (D-09). La marca de los clips se mantiene por protección académica (D-10).
- **Enriquecimiento del ejercicio:** la base simulada puede crecer en meses y volumen manteniendo los patrones del ejemplo CGM (D-07).
- **Restricción dura de entorno:** nada de instalaciones de sistema en este equipo — uv/npm portables y SQLite de librería estándar (D-02).

</specifics>

<deferred>
## Deferred Ideas

- Conector real vía API de la plataforma CGM — llega cuando exista acceso autorizado; el contrato `ProveedorEventos` ya lo contempla (DATA-03).
- Ingesta automática programada (scheduler) — tiene sentido solo con la API real; hoy la fuente es un archivo estático.
- Intersecciones adicionales fuera de las 5 SAST — rechazado para mantener el alcance del piloto (D-07).
- Migración a PostgreSQL — solo si ENRUTA la exige; la capa de datos ya la deja barata (D-03).

</deferred>

---

*Phase: 1-Base técnica y modelo de datos por evento*
