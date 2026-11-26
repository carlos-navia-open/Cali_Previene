# Cali Previene — Documento del PMV: arquitectura, alcance y proceso de desarrollo

> **Propósito de este documento.** Insumo para el documento final del Trabajo de
> Grado: describe el Producto Mínimo Viable (PMV) de **Cali Previene** — su
> arquitectura, su alcance y todo el proceso de desarrollo
> seguido (debate, análisis, planeación, construcción con agentes de IA, sketches,
> pruebas automáticas y validación con la usuaria).
>
> **Versión:** 1.0 · 2026-11-25
> **Estado del sistema al corte:** Fases 1–4 completas (19 de 25 planes); Fase 5
> en ejecución (autenticación implementada, exportación en desarrollo).
> **Diagrama de arquitectura:** `docs/arquitectura-cali-previene.png`
> (fuente editable: `Idea/Context/arquitectura-cali-previene.mmd`, v2).

---

## 1. El producto en una frase

Una aplicación web que convierte los casi-accidentes (*nearness*, medidos con
**PET — Post-Encroachment Time**) que detecta la **Plataforma central CGM Cali
y analítica de tráfico** en **prioridades explicadas, recomendaciones y
decisiones registradas**, con evidencia en video, ejecución trazada y
comparativo antes/después por intersección — para que la **Secretaría de
Movilidad de Santiago de Cali prevenga accidentes antes de que ocurran**,
empezando por los actores viales más vulnerables.

**Unidad de dato:** el **evento nearness individual** (un casi-accidente
concreto, con intersección, fecha/hora, PET, actores involucrados y video), no
promedios por corredor. **Regla de oro:** el panel **no calcula PET; lo
consume, lo prioriza y lo explica**.

**Criterio de éxito:** un funcionario nuevo identifica la prioridad principal
sin ayuda y explica por qué; el recorrido prioridad → decisión toma minutos, no
horas.

---

## 2. Alcance del proyecto

### 2.1 Dentro del alcance (requisitos funcionales v1 — 27 en total)

| Grupo | Requisitos | Qué cubre |
|---|---|---|
| **Ingesta de datos** | DATA-01, DATA-02, DATA-03 | Carga de eventos nearness, purga/recarga controlada y **fuente intercambiable** (simulada ↔ real con una variable de configuración) |
| **Priorización** | PRIOR-01…04 | Regla cascada transparente, trazabilidad de cada prioridad, tablero con filtros, KPIs y fijar intersecciones |
| **Video** | VIDEO-01…03 | Reproductor embebido con clips de demostración marcados y video por referencia |
| **Recomendaciones** | REC-01…04 | Catálogo por causa/patrón + texto libre; **nunca automáticas**: apoyan la decisión humana |
| **Decisión** | (incluidos en REC/EXEC) | Registro persistente con responsable, fecha, estado e historial (memoria de decisión) |
| **Ejecución** | EXEC-01…03 | Registro de ejecución con evidencia (fotos, documento, nota) por el rol operación; seguimiento con estados y vencidos |
| **Comparativo** | COMP-01…03 | Antes/después por intersección: bandas de severidad PET configurables + PET mínimo como cifra titular |
| **Roles** | ROLE-01…03 | 4 roles (consulta, decisión, operación, administración) con permisos server-side, alineado a la Ley 1581 de 2012 |
| **Exportación** | EXPORT-01…04 | Ficha PDF del caso, informe del periodo, comparativo PDF y Excel crudo, con marca de datos simulados |

### 2.2 Fuera del alcance (v1)

- Modelos nuevos de visión por computador o entrenamiento de IA — se usa lo que la plataforma ya entrega.
- Semaforización / red semafórica.
- Integración en tiempo real con todos los sistemas de la ciudad.
- **Automatización de decisiones o ejecuciones** — la decisión es siempre humana.
- Medición causal de reducción de siniestros (IPAT) — lente de mediano plazo (v2).
- Tablero exhaustivo de indicadores — solo lo que sirve para decidir.
- Resolver la gobernanza interinstitucional completa — se documenta como riesgo.

### 2.3 Piloto

- **Cobertura:** las 5 intersecciones SAST piloto (Carrera 56 - Calle 9 · Calle 5 - Carrera 80 · Calle 9 - Carrera 50 · Calle 25 - Avenida 2N · Calle 6 - Carrera 29).
- **Duración:** ~4 semanas con la Secretaría de Movilidad.
- **Datos:** mientras llegue el acceso autorizado a la plataforma, todo dato es **simulado y marcado** (`es_simulado` en BD, API e interfaz).

---

## 3. Arquitectura

### 3.1 Visión general

El diagrama completo está en `docs/arquitectura-cali-previene.png` (v2,
actualizada contra el código implementado). La arquitectura es de **tres capas
desacopladas**:

```
Fuentes (CGM/SAST) → Ingesta (ProveedorEventos) → Backend (FastAPI)
     → Persistencia (SQLite + archivos /media) → Frontend (React)
     → Exportación (PDF/Excel) → Usuarios (4 roles)
```

### 3.2 Decisiones arquitectónicas clave

| Decisión | Contenido | Justificación |
|---|---|---|
| **Aplicación web completa** (backend + BD + autenticación) | No es un HTML estático; el PMV HTML quedó como referencia visual | El flujo exige persistencia, roles, video e ingesta |
| **Fuente intercambiable (D-12, ADR 0003)** | Interfaz única `ProveedorEventos` con factory; el conmutador es la variable `FUENTE_EVENTOS` en `.env` | Cambiar de datos simulados a la API real de la plataforma CGM no toca interfaz ni reglas — piloto defendible y evolucionable |
| **Priorización en el backend** | La regla cascada vive en el servidor, no en el navegador | Auditable, ajustable y explicable sin tocar la UI |
| **Motor de reglas transparente** | Cascada: 1) actor prioritario primero (motociclista en el piloto), 2) PET ascendente, 3) recurrencia de eventos críticos (PET < 1 s) como desempate | Explicable sin caja negra; cuando lleguen datos de peatón, la regla vuelve a peatón primero |
| **Datos simulados calibrados y marcados** | El proveedor simulado expande los agregados reales del único JSON de ejemplo de la plataforma hacia eventos individuales, con semilla fija (2026) para reproducibilidad; calibración verificada por pruebas (`test_calibracion.py`) | Hace defendible la muestra ante la tesis sin presentar datos simulados como reales |
| **SQLite de archivo local (D-03, ADR 0001)** | `backend/data/cali_previene.db` vía SQLAlchemy 2.0; sin servicio que instalar; sin migraciones en el piloto (la BD es desechable: purgar/recargar es función del producto, D-11) | El equipo no puede instalar software (ni Docker ni PostgreSQL); migración futura trivial por la capa de datos desacoplada |
| **Video y evidencias por referencia** | `video_url` y rutas de evidencias apuntan a archivos servidos bajo `/media/` (contrato único con slug determinista); los archivos no viven en la BD | Hoy clips demo marcados; mañana la API de clips de la plataforma — sin cambio de modelo |
| **Seguridad server-side (Fase 5)** | Sesiones en BD con cookie httpOnly, hash argon2id, matriz de permisos por rol en cada endpoint, expiración deslizante por inactividad (30 min) | Cumplimiento de salvaguardas de la Ley 1581 de 2012 aplicable a videos de personas en espacio público |
| **Parámetros sin código** | Umbrales de bandas PET (1/3/5 s) y demás parámetros editables desde la administración | Ajuste por personal no técnico sin redeploy |

---

## 4. Proceso de desarrollo

El proyecto se construyó con un **flujo de trabajo asistido por agentes de IA
(GSD — "Get Stuff Done")** sobre el repositorio, con la usuaria (Melissa)
como decisora permanente. El proceso quedó documentado en `.planning/`
(proyecto, requisitos, roadmap, planes por fase, decisiones, validaciones) y
en `docs/`. A continuación, cada etapa del proceso.

### 4.1 Ideación y debate

- **Punto de partida:** el documento maestro `Idea/Context/ALCANCE_PANEL_DECISION.md`,
  el cálculo de la métrica (`como calcular nearmiss.md`) y un **PMV HTML
  interactivo** previo (`Panel de Decision - PMV interactivo.html`) que validó
  flujo y lenguaje, no datos.
- **Sesión de exploración Socrática (2026-11-14):** un agente de IA condujo un
  debate por preguntas — qué es un "corredor" frente a un evento, qué decide
  exactamente el funcionario, qué pasa sin datos de peatón, quién registra la
  ejecución, qué exporta un comité. De ahí salió el PROJECT.md con **valor
  central, actores, restricciones y la tabla de decisiones clave**.
- **Decisiones debatidas y corregidas con evidencia:** la regla de
  priorización nació "peatón primero"; al revisar el Excel de ejemplo de la
  plataforma (sin peatones; la Motocicleta con el menor TTC en las 5
  intersecciones, 2,3–2,7 s) se **revisó el 2026-11-16** a "motociclista
  primero en el piloto", con retorno automático a peatón cuando lleguen esos
  datos. Ejemplo del método: ninguna decisión queda sin fuente.
- **Áreas grises:** las decisiones no obvias (qué ve cada rol, dónde vive la
  explicación, cómo se registra la evidencia) se resolvieron con comparativos
  de opciones y rationale explícito, no por gusto del agente.

### 4.2 Análisis y especificación

- **27 requisitos funcionales** redactados y agrupados (DATA, PRIOR, VIDEO,
  REC, EXEC, COMP, ROLE, EXPORT), cada uno con criterios de aceptación.
- **ADRs** para las decisiones con consecuencias técnicas de largo plazo
  (stack, brecha de administración, fuente intercambiable).
- **Restricciones normativas incorporadas desde el análisis:** Ley 1581 de
  2012 (habeas data sobre video en espacio público), nomenclatura institucional
  de la fuente, prohibición de presentar datos simulados como reales.

### 4.3 Planeación (roadmap de 5 fases y 25 planes)

- **Roadmap en fases verticales** — cada fase entrega valor completo de punta
  a punta: (1) base técnica y modelo de datos, (2) motor de priorización y
  tablero, (3) flujo del usuario con video y decisión, (4) ejecución,
  seguimiento y comparativo, (5) roles, seguridad y exportación.
- **Cada fase se planeó en planes pequeños con olas (waves) paralelizables**
  y dependencias explícitas; 25 planes en total. Los planes incluyeron
  investigación previa (RESEARCH), mapeo de patrones del propio código
  (PATTERNS) y **revisión cruzada por agentes verificadores** (plan-checker,
  revisión de objetivos hacia atrás) antes de ejecutar.
- **El plan se corrige antes de ejecutar:** los hallazgos de las revisiones
  (p. ej., riesgos de expiración de sesión o de purga de datos) entraron como
  tareas explícitas de los planes.

### 4.4 Diseño de interfaz con sketches (HTML desechable)

Antes de escribir el frontend de cada pantalla se construyeron **12 sketches
HTML de baja fidelidad** (`.planning/sketches/`), cada uno respondiendo **una
pregunta de diseño concreta** con 2–4 alternativas (A/B/C/D):

| Sketch | Pregunta de diseño | Decisión validada |
|---|---|---|
| 001 · lista-y-tarjeta | ¿Tabla densa o tarjetas grandes? | Tabla densa con mini-frase de criterio y tooltips educativos |
| 002 · explicacion-prioridad | ¿Dónde vive la explicación completa? | Máscara + panel centrado sin scroll; franja crítica como banda destacada |
| 003 · kpis-encabezado | ¿Cómo se presentan los KPIs? | Fila de tarjetas "Resumen de indicadores del mes" (sin jerga "KPI") |
| 005 · chip-decision-tablero | ¿Cómo se marca el estado de decisión? | Pill "✓ Decidida / ✕ Anulada / ○ Sin decisión" pegada a la intersección |
| 006 · selector-causa | ¿Chips o desplegable para la causa? | Chips con la causa sugerida resaltada; las recomendaciones cambian solas |
| 007 · seguimiento-estados | ¿Cómo navegar los estados del seguimiento? | Pestañas con contador + vista agrupada + marca "▲ N días vencido" |
| 008 · registro-ejecucion | ¿Dónde se registra la ejecución con evidencia? | Pantalla enfocada; nota obligatoria y mínimo 1 foto (ajuste de la usuaria) |
| 009 · comparativo | ¿Gráfico o cifra titular? | Cifra titular "0,74 s → 1,8 s" en 44 px + tabla de conteos por banda; sin gráfico |
| 010 · login-institucional | ¿Cómo se siente la puerta de acceso? | Tarjeta centrada discreta con avisos de Ley 1581 y datos simulados |
| 011 · vistas-por-rol | ¿Cómo nota el usuario su rol y límites? | Menú adaptado al rol + chip de rol visible; lo prohibido ni aparece |
| 012 · admin-usuarios | ¿Cómo administrar usuarios y roles? | Tabla densa + modal con selector de rol como tarjetas-radio |
| 013 · exportacion | ¿Dónde viven los 4 documentos? | Sección "Exportar" con 4 fichas y marca "DATOS SIMULADOS · PILOTO" |

Cada sketch se **validó con la usuaria** y su decisión quedó registrada en el
MANIFEST (dirección visual: sobriedad institucional, el semáforo rojo/naranja/
amarillo como único color con significado, PET como cifra titular, lenguaje no
técnico). Los sketches que ganaron se convirtieron en **UI-SPEC por fase** y
de ahí en código.

### 4.5 Desarrollo iterativo por fases

- **Ejecución por planes con checkpoint:** cada plan se ejecutó tarea por
  tarea con **commits atómicos** y desviaciones documentadas cuando la
  realidad del código exigía ajustar el plan.
- **Walking skeleton primero (Fase 1):** antes de construir nada a fondo, se
  levantó una ruta viva de extremo a extremo (ingesta → BD → API → pantalla)
  para validar la arquitectura completa con el mínimo código.
- **Construcción sobre decisiones, no sobre improvisación:** cada módulo
  nuevo (decisiones, ejecución, comparativos, autenticación) llegó con su
  contexto de decisiones (D-01…D-25+) y su UI-SPEC cuando tocaba interfaz.
- **Documentación operativa desde la Fase 1:** manuales de administración y
  consulta, guía de operación (clips), documentación del generador de datos y
  ADRs — requisito institucional: el producto debe sobrevivir al cambio de
  personal.

### 4.6 Pruebas automáticas (230 pruebas)

| Suite | Herramienta | Volumen | Qué cubre |
|---|---|---|---|
| Backend | pytest + httpx | **134 pruebas** | API completa, ingesta y purga (409 en estados inválidos), calibración del generador (`test_calibracion.py`: semilla fija, reparto proporcional), priorización (cascada y desempates), decisiones y su historial, ejecución y evidencias, parámetros de bandas, comparativos, autenticación/roles/tracer de sesión |
| Frontend | Vitest + Testing Library | **96 casos** | Cada página (Tablero, Evento, Decisiones, Seguimiento, RegistroEjecucion, Comparativos, Admin, Login) con interacción real simulada |

Las pruebas **verifican la calibración de los datos simulados** (reparto
proporcional a `total_near_misses`, constante de calibración, reproducibilidad
con semilla), lo que convierte un supuesto del modelo en un hecho verificado —
argumento central de la tesis.

### 4.7 Validación con la usuaria y UAT

- Al cierre de cada fase se corrió una **verificación de trabajo (UAT)
  conversacional**: la usuaria recorrió los criterios de éxito de la fase
  sobre la aplicación viva.
- Los hallazgos se convirtieron en **planes de cierre de brechas** (p. ej., el
  plan 01-05 que unificó el contrato de video bajo `/media/clips` con slug
  determinista y blindó la CLI contra consolas cp1252).

### 4.8 Papel de los agentes de IA

- **Agente orquestador** (este entorno): condujo ideación, planeación y
  ejecución; mantuvo el estado del proyecto y la memoria de decisiones.
- **Agentes especializados por rol:** investigador de fase (RESEARCH),
  mapeador de patrones (PATTERNS), planificador, verificador de planes,
  ejecutor, revisor de código, auditor de seguridad y auditor de UI.
- **La usuaria decide:** toda decisión de producto, diseño y alcance pasó por
  validación humana (checkpoints explícitos); los agentes proponen, Melissa
  dispone.

---

## 5. Estado actual (corte 2026-11-25)

| Fase | Contenido | Estado |
|---|---|---|
| 1 · Base técnica y modelo de datos por evento | Backend, BD, ingesta simulada calibrada, `/admin`, API, clips demo | ✅ Completa (5 planes + cierre de brechas UAT) |
| 2 · Motor de priorización y tablero | Regla cascada con explicación, tablero con filtros, KPIs y fijar | ✅ Completa (4 planes) |
| 3 · Flujo del usuario: video, recomendaciones y decisión | Detalle, video embebido, catálogo por causa, decisión persistente, memoria de decisión | ✅ Completa (5 planes) |
| 4 · Ejecución, seguimiento y comparativo antes/después | Evidencia por el ejecutor, seguimiento con estados, comparativo por bandas | ✅ Completa (5 planes) |
| 5 · Roles, seguridad y exportación | Autenticación con 4 roles, Ley 1581, 4 documentos de exportación | 🔨 En ejecución (6 planes; login y permisos server-side implementados) |

**Métricas del proceso:** 5 fases · 25 planes · 19 completados · 12 sketches
validados · 230 pruebas automáticas · 3 ADRs · desarrollo de código del
16 al 25 de noviembre de 2026 (ideación desde el 14).

---

## 6. Evolución posterior al piloto (diseñada, no construida)

1. **Datos reales de la plataforma CGM:** cambiar `FUENTE_EVENTOS` de
   `simulado` a la API real — la interfaz, la API y las reglas no cambian.
2. **Peatón como actor prioritario:** con datos de peatón, la cascada vuelve a
   su forma final (peatón primero → PET ascendente → recurrencia).
3. **Segunda ola (v2):** cruce con IPAT, más corredores/cobertura de toda la
   ciudad, alertas a responsables, integración con Observatorio/DATIC, y
   medición causal de reducción de siniestralidad (el antes/después de v1 deja
   los datos preparados).

---

## 7. Restricciones que aplican a este documento

- La fuente se llama, siempre, **"Plataforma central CGM Cali y analítica de
  tráfico"** — no usar el nombre ni el logo de Vialyzer.
- Toda cifra del piloto proviene de **datos simulados marcados**.
- Idioma: español (Colombia). Accesibilidad básica: contraste, foco visible,
  escritorio y móvil.

---

## 8. Referencias internas

| Documento | Ruta |
|---|---|
| Diagrama de arquitectura (PNG) | `docs/arquitectura-cali-previene.png` |
| Diagrama de arquitectura (fuente Mermaid, v2) | `Idea/Context/arquitectura-cali-previene.mmd` |
| Contexto completo del producto final | `docs/CONTEXTO-PROYECTO.md` |
| Documento maestro original | `Idea/Context/ALCANCE_PANEL_DECISION.md` |
| ADRs | `docs/adr/0001`, `0002`, `0003` |
| Manuales y operación | `docs/manuales/`, `docs/operacion/`, `docs/datos/generador.md` |
| Planeación del proceso | `.planning/` (PROJECT, REQUIREMENTS, ROADMAP, fases 01–05, sketches) |

---

*Documento generado el 2026-11-25 a partir del código implementado, `.planning/`,
`docs/CONTEXTO-PROYECTO.md` y los ADRs. Pendiente de aprobación de la usuaria
para producir la versión Word.*
