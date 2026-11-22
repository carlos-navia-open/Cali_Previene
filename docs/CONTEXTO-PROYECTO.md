# Contexto del proyecto: Cali Previene — Producto final (PMV)

> **Para la IA que redacta el documento de grado:** este archivo describe el
> **estado final** de Cali Previene al completarse las 5 fases de construcción.
> Es el insumo para el capítulo del PMV. No repite el marco general del proyecto
> (problema, contexto académico, actores): asume que ya se conoce.
> Nota honesta de construcción: la Fase 1 (base técnica e ingesta) ya está
> operativa; las fases 2–5 están en construcción sobre esa base según el
> roadmap de `.planning/ROADMAP.md`. Todo lo descrito aquí es el resultado final
> comprometido.

---

## 1. El producto en una frase

Una aplicación web que convierte los casi-accidentes (*nearness*, medidos con
PET) que detecta la **Plataforma central CGM Cali y analítica de tráfico** en
**prioridades explicadas, recomendaciones y decisiones registradas**, con
evidencia en video, ejecución trazada y comparativo antes/después por
intersección — para que la Secretaría de Movilidad de Santiago de Cali
**prevenga accidentes antes de que ocurran**, empezando por los actores viales
más vulnerables.

**Unidad de dato:** el **evento nearness individual** (un casi-accidente
concreto, con intersección, fecha/hora, PET, actores involucrados y video) —
no promedios por corredor. El agente de tránsito decide sobre eventos
concretos con evidencia.

**Métrica base — PET (Post-Encroachment Time):** diferencia de tiempo entre
que un primer actor vial abandona la zona de conflicto y que un segundo ingresa
a ella. A menor PET, más cerca estuvo el accidente; **PET < 1 s = evento
crítico**. El panel **no calcula PET: lo consume, prioriza y explica**.

---

## 2. El producto final de punta a punta (flujo del usuario)

El funcionario de la Secretaría recorre este flujo completo:

1. **Tablero de prioridades (pantalla 1):** lista ordenada de eventos
   priorizados por la regla cascada (ver §3), con KPIs de contexto, filtros
   grandes y simples (intersección, actor vial, periodo) y la opción de
   **fijar** intersecciones de interés. Cada prioridad muestra su
   **trazabilidad**: fuente, periodo, criterio aplicado, nivel de confianza y
   limitaciones — nunca es una caja negra.
2. **Detalle del evento (pantalla 2):** ficha del casi-accidente con todos sus
   datos (intersección, fecha/hora, PET, actores involucrados, condición
   simulada si aplica).
3. **Evidencia en video (pantalla 3):** reproductor **embebido** — el usuario
   no sale del panel. Mientras la plataforma CGM no entregue clips por API, el
   reproductor carga clips de demostración con la marcación visible
   **"CLIP DE DEMOSTRACIÓN — no corresponde al evento real"**.
4. **Recomendación (pantalla 4):** el sistema **sugiere** ítems del catálogo
   según el patrón del evento (actores, franja horaria, tipo de conflicto). El
   formulario llega prellenado con responsable y fecha objetivo sugeridos, y el
   usuario siempre puede ajustar o escribir una recomendación libre. Las
   recomendaciones **nunca son automáticas**: apoyan la decisión humana, no la
   reemplazan.
5. **Registro de decisión (pantalla 5):** la decisión queda **persistente**
   (sobrevive reinicios) con responsable, fecha y estado — la "memoria de
   decisión" del panel.
6. **Ejecución y seguimiento (pantalla 6):** el ejecutor (rol operación) marca
   la decisión como ejecutada adjuntando **evidencia** (fotos, documento
   oficial y/o nota) con la fecha real; el caso pasa a seguimiento con estados
   visibles (en curso / seguimiento / cerrado) y próxima revisión.
7. **Comparativo antes/después:** por intersección intervenida, en ventanas
   similares (ej. 4 semanas antes vs. 4 semanas después), muestra las **bandas
   de severidad PET** y el **PET mínimo como cifra titular** (ej. "el evento
   más peligroso pasó de 0,74 s a 1,8 s"). Es medición **descriptiva** sobre
   datos ya ingestados, no causal.
8. **Administración (`/admin`):** página para cargar, purgar, recargar y
   consultar el estado de los datos (fuente, total de eventos, periodo
   cargado, fecha de última ingesta).

Además, el sistema exporta documentos para comités (ver §7).

---

## 3. Reglas de negocio: el motor de priorización

Regla en **cascada**, transparente y explicable sin caja negra:

1. **Actor prioritario primero.** En el piloto: **motociclista** (el Excel CGM
   de ejemplo no incluye peatones; la Motocicleta tiene el menor TTC en las 5
   intersecciones —2,3–2,7 s— y es el actor con mayor siniestralidad en Cali).
   Cuando la plataforma entregue datos de peatón, el actor prioritario **vuelve
   a ser el peatón** (meta del producto).
2. **PET ascendente** dentro de cada grupo: más cercano a 0 s = más urgente.
3. **Recurrencia como desempate:** gana la intersección que acumula más
   eventos críticos (PET < 1 s) en el periodo.

Reglas complementarias:

- La priorización corre **en el backend** (auditable y ajustable sin tocar UI).
- Bandas de severidad PET: **Crítico < 1 s · Alto 1–3 s · Moderado 3–5 s**.
  El umbral de 1 s es el propio de la plataforma; los de 3 y 5 s se validan
  con el Observatorio/ENRUTA. Los umbrales son **configurables sin tocar
  código**.
- Trazabilidad obligatoria en cada prioridad: fuente, periodo, criterio,
  nivel de confianza, limitaciones.

**Criterio de éxito del producto:** un usuario nuevo identifica la prioridad
principal **sin ayuda** y explica por qué es prioritaria.

---

## 4. Modelo de datos (esquema real)

Base de datos relacional local (SQLite para el piloto, vía SQLAlchemy 2.0).
Cinco tablas:

| Tabla | Para qué sirve | Columnas clave |
|---|---|---|
| `interseccion` | Catálogo de las 5 intersecciones SAST piloto | `id`, `nombre` (único) |
| `actor_vial` | Catálogo de los 6 actores viales con peso relativo de severidad | `id`, `nombre`, `peso_relativo` |
| `evento_nearness` | **Tabla de hechos**: un casi-accidente por fila | `interseccion_id` (FK), `fecha_hora`, `pet_segundos`, `actor_principal_id` (FK), `actor_secundario_id` (FK, opcional), `es_simulado` (NOT NULL), `video_url` (referencia), `fuente`, `creado_en` |
| `periodo_agregado` | Agregados por intersección × periodo (línea base del comparativo y verificación de calibración) | `interseccion_id`, `etiqueta`, `fecha_inicio/fin`, `total_near_misses`, `es_promedio`, `fuente` |
| `agregado_actor` | Indicadores por periodo × actor | `periodo_id`, `actor_id`, `volumen`, `velocidad_kmh`, `ttc_segundos` (nullable), `peso_relativo` |
| `registro_ingesta` | Bitácora de cargas (alimenta el estado de `/admin`) | `fecha_ingesta`, `fuente`, `proveedor`, `total_eventos`, `periodo_inicio/fin`, `exito` |

Detalles de diseño relevantes:

- Índice `(actor_principal_id, pet_segundos)` en `evento_nearness` — la
  priorización de Fase 2 solo mira el actor principal y ordena por PET.
- `es_simulado` es NOT NULL y la purga es **todo-o-nada sobre datos simulados
  únicamente**: borrar/recargar nunca toca datos de una fuente real.
- El periodo "Promedio del periodo" de la fuente se conserva como agregado
  derivado pero **nunca genera eventos**.
- `ttc_segundos` es nullable: la fuente trae 3 celdas vacías (Bicicleta).
- **Video por referencia:** `video_url` guarda una ruta relativa bajo
  `/media/clips/` con slug determinista (`"Carrera 56 - Calle 9"` →
  `carrera56-calle9`); los archivos viven en el servidor, no en la BD.

**Contenido de los catálogos del piloto:**

- 5 intersecciones SAST: Carrera 56 - Calle 9 · Calle 5 - Carrera 80 ·
  Calle 9 - Carrera 50 · Calle 25 - Avenida 2N · Calle 6 - Carrera 29.
- 6 actores viales con peso relativo: Camión 2.2 · Bus 2 · Van 1.3 ·
  Automóvil 1 · Motocicleta 0.8 · Bicicleta 0.25.

---

## 5. Fuente intercambiable y datos simulados calibrados

- **Interfaz única `ProveedorEventos`** en el backend, con factory. El
  conmutador es **una sola variable de configuración** (`FUENTE_EVENTOS` en
  `.env`): hoy `simulado`; mañana la API real de la plataforma CGM — **sin
  rehacer la interfaz ni la API de consulta**.
- El proveedor simulado **expande de forma calibrada** los agregados del único
  JSON de ejemplo de la plataforma (`datos-cgm-jun-ago-2026.json`, extraído del
  Excel CGM) hacia eventos individuales: reparto proporcional a
  `total_near_misses` entre intersecciones, constante
  `EVENTOS_POR_INTERSECCION_MES = 600` que calibra el promedio, aleatoriedad
  con **semilla fija (2026)** para reproducibilidad total. La calibración está
  verificada por pruebas automáticas (`test_calibracion.py`) y documentada en
  `docs/datos/generador.md` — hace defendible la muestra ante la tesis.
- Mientras llegue el acceso autorizado, **todo dato simulado va marcado**:
  `es_simulado = true` en la BD y en la API, y marcación visible en la
  interfaz y en el video.

---

## 6. Arquitectura y stack técnico

| Capa | Tecnología |
|---|---|
| Backend | Python + **FastAPI** (SQLAlchemy 2.0, Pydantic v2, pydantic-settings), gestionado con **uv** |
| Base de datos | **SQLite** de archivo local (backend/data/cali_previene.db) para el piloto |
| Frontend | **React + TypeScript + Vite**, pruebas con Vitest + Testing Library |
| Video | Archivos estáticos servidos bajo `/media/clips/` |
| Despliegue piloto | Servidor simple; sin Docker ni alta disponibilidad (fuera de alcance) |

**API de consulta y administración (FastAPI, documentación interactiva en `/docs`):**

| Endpoint | Método | Función |
|---|---|---|
| `/api/intersecciones` | GET | Catálogo de intersecciones |
| `/api/actores` | GET | Catálogo de actores viales con peso |
| `/api/eventos` | GET | Consulta paginada de eventos: filtros por intersección, actor (principal o involucrado) y rango de fechas (límite de fecha inclusivo hasta fin del día); paginación `offset/limit` con total |
| `/api/admin/ingesta` | POST | Cargar datos de la fuente configurada (409 si ya están cargados) |
| `/api/admin/ingesta` | DELETE | Purgar solo datos simulados |
| `/api/admin/ingesta/recargar` | POST | Purgar + cargar en una operación |
| `/api/admin/ingesta/estado` | GET | Resumen de estado (total, periodo, fuente, última ingesta) |
| `/media/clips/{archivo}` | GET | Clips de video de demostración |

**Estructura del repositorio:**

```
backend/app/
  models/        # evento, interseccion, actor_vial, agregados, registro_ingesta
  providers/     # base (ProveedorEventos), simulado_cgm, factory
  routers/       # eventos, catalogos, admin_ingesta
  schemas/       # DTOs de la API
  services/      # ingesta, generador calibrado
  config.py      # conmutador de fuente, BD, carpeta de clips
  cli_ingesta.py # carga por línea de comandos
  main.py        # app FastAPI
frontend/src/
  pages/         # Inicio (tablero), Admin
  components/    # Layout, ConfirmacionAccion
  api/           # cliente HTTP del frontend
docs/            # ADRs, manuales, operación, generador, este contexto
```

**Cómo correrlo (todo portable, sin instalaciones de sistema):**

```powershell
uv sync --directory backend        # dependencias backend
npm --prefix frontend install      # dependencias frontend
uv run python scripts/descargar_clips.py   # clips demo (una sola vez)

npm run dev:backend    # FastAPI en http://localhost:8000 (docs en /docs)
npm run dev:frontend   # Vite en http://localhost:5173 (proxy /api y /media)
npm run test           # suite completa: Vitest + pytest
```

Carga alternativa por CLI: `uv run --directory backend python -m app.cli_ingesta cargar`.
Con el frontend compilado, el backend sirve todo en un solo puerto (demo de
un proceso).

---

## 7. Roles, seguridad y exportación

**Acceso con usuarios y 4 roles** (alineado a la **Ley 1581 de 2012** de
protección de datos, aplicable a videos de personas en espacio público):

| Rol | Puede | No puede |
|---|---|---|
| **Consulta** | Ver tablero, casos y comparativo | Decidir, ejecutar, administrar |
| **Decisión** | Todo lo anterior + registrar decisiones y recomendaciones | Registrar ejecución, administrar |
| **Operación** | Ver **sus** casos asignados + registrar ejecución con evidencia | Decidir ni administrar |
| **Administración** | Gestionar usuarios, catálogo de recomendaciones e ingesta | — |

**Exportación para comités y análisis (4 documentos):**

1. **Ficha PDF del caso** — prioridad con evidencia, recomendación, decisión y estado.
2. **Informe de decisiones del periodo** (Excel/PDF) — qué, quién, cuándo, estado.
3. **Comparativo antes/después en PDF** — bandas de severidad + PET mínimo.
4. **Descarga de datos crudos en Excel** — para análisis propios del Observatorio.

---

## 8. Alcance del piloto y criterios de éxito

- **Cobertura:** 3–5 corredores críticos (las 5 intersecciones SAST piloto).
- **Duración:** piloto de ~4 semanas con la Secretaría de Movilidad.
- **Éxito:** un funcionario identifica la prioridad principal sin ayuda y
  explica por qué; el recorrido prioridad → decisión toma minutos, no horas.
- **Cobertura de requisitos:** 27 requisitos funcionales de v1 (ingesta,
  priorización, video, recomendaciones, ejecución, comparativo, roles,
  exportación), todos mapeados a las 5 fases del roadmap.

---

## 9. Las 5 fases de construcción (qué aporta cada una)

| Fase | Aporta al producto final |
|---|---|
| **1. Base técnica y modelo de datos por evento** (✅ completa) | Backend con BD, modelo por evento, ingesta simulada calibrada, purga/recarga, página `/admin`, API de consulta, clips demo, fuente intercambiable |
| **2. Motor de priorización y tablero** | Regla cascada con explicación transparente, tablero con filtros, KPIs y fijar intersecciones (pantalla 1) |
| **3. Flujo del usuario: video, recomendaciones y decisión** | Pantallas 2–5: detalle, video embebido, catálogo de recomendaciones, registro persistente de decisión |
| **4. Ejecución, seguimiento y comparativo** | Registro de ejecución con evidencia por rol operación, memoria de decisión, comparativo por bandas antes/después |
| **5. Roles, seguridad y exportación** | Autenticación con 4 roles, cumplimiento Ley 1581, los 4 documentos de exportación |

---

## 10. Evolución posterior al piloto (roadmap futuro)

Diseñado para crecer **sin rehacer nada**: la fuente de datos y la de video son
intercambiables por diseño, y el modelo por evento escala de 5 intersecciones a
toda la ciudad sin cambios estructurales.

**Inmediatamente después del piloto (habilitados por el diseño actual):**

1. **Datos reales de la plataforma CGM:** cambiar `FUENTE_EVENTOS` de
   `simulado` a la API real cuando llegue el acceso autorizado — la interfaz,
   la API y las reglas no cambian. Igual para los clips de video reales por
   API (hoy clips demo marcados).
2. **Peatón como actor prioritario:** cuando la plataforma entregue datos de
   peatón, la regla cascada vuelve a su forma final — **peatón primero → PET
   ascendente → recurrencia** — con un cambio de configuración, no de código
   del flujo.

**Segunda ola (requisitos v2 diferidos):**

3. **Cruce con IPAT** (siniestros reales) como lente de mediano plazo, con
   casos documentados como lecciones aprendidas.
4. **Más corredores o cobertura de toda la ciudad** (V2-02).
5. **Alertas y notificaciones a responsables** (V2-03).
6. **Integración con otras fuentes:** Observatorio de Movilidad, reportes
   ciudadanos, DATIC (V2-04).
7. **Medición causal de reducción de siniestralidad** (V2-05): el registro
   antes/después de v1 deja preparados los datos; la atribución causal se
   mide después.

**Pendientes de definición institucional** (no bloquean el producto): nivel de
seguridad del acceso (posible SSO corporativo si se exige), validación de los
umbrales de bandas 3/5 s con Observatorio/ENRUTA, y la gobernanza
interinstitucional completa, que se documenta como riesgo y no se resuelve en
el producto.

---

## 11. Restricciones de marca y datos (aplican al documento)

- La fuente de datos se llama, siempre, **"Plataforma central CGM Cali y
  analítica de tráfico"**. **No usar el nombre ni el logo de Vialyzer** (sin
  autorización).
- Toda cifra presentada como del piloto proviene de **datos simulados
  marcados** — nunca presentar datos simulados como reales.
- Idioma del producto y de los documentos: **español (Colombia)**.
- Accesibilidad básica: contraste, foco visible, escritorio y móvil.

---

## 12. Glosario

| Término | Significado |
|---|---|
| **PET** (Post-Encroachment Time) | Tiempo entre que un actor vial abandona la zona de conflicto y que el siguiente ingresa. Menor PET = más cerca de la colisión. PET < 1 s = crítico |
| **TTC** (Time To Conflict) | Tiempo promedio de near-miss reportado por la plataforma por actor |
| **Evento nearness / near-miss** | Un casi-accidente detectado por la plataforma; unidad de dato del producto |
| **SAST** | Sistema de Análisis Seguro de Tránsito — cámaras de intersección monitoreadas por la plataforma |
| **Actor vial** | Tipo de involucrado (Automóvil, Motocicleta, Camión, Bicicleta, Bus, Van) con peso relativo de severidad |
| **Banda de severidad** | Rango de PET que clasifica el riesgo: Crítico < 1 s, Alto 1–3 s, Moderado 3–5 s (configurables) |
| **Evento crítico** | Evento con PET < 1 s; alimenta el desempate por recurrencia |
| **Fuente intercambiable** | Diseño que permite cambiar de datos simulados a reales con una variable de configuración, sin tocar la interfaz |
| **Memoria de decisión** | Registro persistente de qué se decidió, quién, cuándo y en qué estado está |
| **IPAT** | Informe de Accidentes de Tránsito — siniestros reales; lente de mediano plazo (v2) |

---

*Documento generado: 2026-11-19 · Fuentes: `.planning/PROJECT.md`,
`.planning/REQUIREMENTS.md`, `.planning/ROADMAP.md`, código del backend
(`backend/app/`), `docs/datos/generador.md`, ADRs en `docs/adr/`.*
