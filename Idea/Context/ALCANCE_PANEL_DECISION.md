# Alcance del proyecto — Panel de Decisión para la autoridad de tránsito

> **Para el agente:** este documento es el contexto inicial para arrancar el proyecto con GSD (`/gsd:new-project`). Úsalo como fuente para PROJECT.md, REQUIREMENTS.md y ROADMAP.md. Lo marcado como **[SUPUESTO]** o **[POR CONFIRMAR]** no está validado: pregúntalo en la fase de cuestionamiento antes de fijar decisiones técnicas. Idioma del producto y de la documentación: **español (Colombia)**.

---

## 1. Resumen en una línea

Una aplicación web que convierte la información de la **Plataforma central CGM Cali y analítica de tráfico** (operada por ENRUTA) en **prioridades explicadas, recomendaciones y decisiones registradas** para la Secretaría de Movilidad de Santiago de Cali.

## 2. Contexto

- **ENRUTA** (antes CDAV, Centro de Diagnóstico Automotor del Valle) opera en Cali una plataforma de cámaras con analítica de video (IA) que detecta eventos y comportamientos de riesgo vial en intersecciones monitoreadas.
- La plataforma subyacente es **Vialyzer**. Ver la regla de nomenclatura en la sección 9.
- **Métrica clave del riesgo — PET (Post-Encroachment Time):** la plataforma mide la cercanía a la colisión como la diferencia de tiempo entre que un primer actor vial abandona la zona de conflicto y que un segundo actor ingresa a ella. A menor PET, más cerca estuvo el accidente; eventos con PET < 1 s (ej. 0,74 s en demos) se clasifican como nearness de alto riesgo. Fuente: `como calcular nearmiss.md`. La plataforma además ya integra IPATs, siniestros, infracciones y conteos por 8 categorías de actores viales — el panel **no calcula PET: lo consume, prioriza y explica**.
- **El problema no es tecnológico ni de datos.** El problema es que esa información no se convierte en decisiones oportunas:
  - Las vistas a las que accede ENRUTA dentro de la plataforma son muy limitadas frente a todo lo que la herramienta recoge.
  - En la Secretaría de Movilidad solo **una persona** tiene usuario, y su uso es prácticamente nulo (hallazgo de las encuestas con TI de ENRUTA, nov. 2026).
  - Hoy, decidir implica revisar datos manualmente y cruzar estadísticas por cuenta propia.
- El proyecto es el **Trabajo de Grado** de Melissa Ceballos Tenorio (Maestría en Estrategia Digital de Negocios, Universidad ICESI; tutor: Carlos Hugo Gómez González).
- La Gerente de ENRUTA, Diana Carolina Reina Cardona, lo respalda. Lo ve como un posible **desarrollo propio de ENRUTA** para entregar a la Secretaría y reforzar su papel de aliado técnico.
- ENRUTA compromete acceso a datos, tiempo del equipo de TI y apoyo de otras áreas.

## 3. Cadena de valor (núcleo conceptual)

```
Datos → Información → Priorización → Recomendación → Decisión → Intervención → Valor público
```

El producto cubre de **Datos** a **Decisión**, y deja registro para el seguimiento de la **Intervención**. Ejemplos de intervención: demarcar un paso peatonal, instalar un separador, hacer control operativo o pedagogía. El **valor público** (reducción de siniestralidad) se mide después, con métricas antes/después, y está fuera del alcance de la primera versión.

## 4. Usuarios

| Perfil | Necesidad principal |
|---|---|
| Equipo técnico/analítico de la Secretaría de Movilidad (incluye el Observatorio de Movilidad Sostenible y Seguridad Vial) | Entender qué pasa, dónde y con qué evidencia, sin cruzar datos a mano |
| Tomadores de decisión de la Secretaría (subsecretarios, planeación operativa) | Saber qué atender primero y decidir con una recomendación explicada |
| Agentes de tránsito / operación | Recibir decisiones claras y documentadas. Son beneficiarios principales: el panel respalda su trabajo con evidencia |
| ENRUTA (TI, Dirección Operativa, Centro de Gestión) | Operar el panel, alimentarlo con datos y sostenerlo como aliado técnico |

Puentes institucionales entre ENRUTA y la Secretaría: Centro de Gestión, Dirección Operativa de ENRUTA y subsecretarios de Movilidad.

## 5. Punto de partida: PMV existente

Ya existe un prototipo navegable de media resolución: `Panel de Decision - PMV interactivo.html`. Es un solo archivo HTML/CSS/JS, sin backend y con **datos simulados**. Úsalo como **referencia de flujo, lenguaje y diseño**, no como base de código obligatoria.

### Flujo de 6 pasos (validado como estructura)

| # | Pantalla | Pregunta del usuario |
|---|---|---|
| 1 | Resumen de prioridades (KPIs, filtros, tabla priorizada) | ¿Qué requiere mi atención primero? |
| 2 | Detalle de la prioridad | ¿Qué ocurre, dónde y a quién afecta? |
| 3 | Evidencia y trazabilidad (panel desplegable) | ¿Por qué es prioritario y en qué datos se basa? |
| 4 | Recomendación | ¿Qué alternativas debería considerar? |
| 5 | Registro de decisión | ¿Qué hago, quién es responsable y para cuándo? |
| 6 | Seguimiento y memoria de decisión | ¿Qué pasó con la decisión? |

### Modelo de datos implícito en el PMV

- **Prioridad**: `id`, `corredor`, `señal_observada`, `actores_afectados` (peatones, motociclistas, ciclistas…), `nivel` (alta/media/baja), `recomendacion_preliminar`, `que`, `quien`, `por_que`, `donde`, `lectura_ejecutiva`.
- **Trazabilidad** (de cada prioridad): `fuente`, `periodo`, `criterio_priorizacion`, `nivel_confianza` (alta/media/baja + explicación), `evidencia_visible`, `limitaciones`.
- **Decisión**: `prioridad_id`, `accion`, `alternativa_propuesta`, `responsable`, `fecha_objetivo`, `motivo`.
  - Acciones posibles: intervenir, solicitar validación en campo, mantener monitoreo, descartar con justificación.
- **Seguimiento**: `caso`, `decision`, `responsable`, `estado` (en curso / seguimiento / cerrado), `proxima_revision`.
- **Filtros**: periodo, corredor, actor vial.

> **Brecha del PMV vs. lo necesario (2026-11-14):** el modelo del PMV no incluye `pet_segundos`, los actores del evento nearness ni el enlace al video de evidencia. Para la app real, el modelo de "Prioridad" debe nacer del **evento nearness** (intersección, fecha/hora, PET, actores involucrados, video), no de un "corredor" genérico.

### Hipótesis que el producto debe seguir sirviendo

| ID | Hipótesis |
|---|---|
| H1 | **Comprensión y priorización**: el usuario identifica qué atender primero y entiende por qué |
| H2 | **Accionabilidad**: la recomendación permite pasar del dato a una acción |
| H3 | **Confianza y trazabilidad**: el usuario puede ver la evidencia y los criterios que soportan la recomendación |
| H4 | **Ajuste al proceso**: el panel cabe en una rutina institucional real |
| H5 | **Utilidad del seguimiento**: registrar decisión, responsable y estado aporta valor |
| H6 | **Alcance mínimo**: 3 a 5 corredores con datos disponibles bastan para producir aprendizaje |

La validación con usuarios está en curso. Participan 4 personas de TI de ENRUTA y 3 del Observatorio de Movilidad, y cada experimento sigue la "tarjeta del experimento" de ICESI (Hipótesis, Prueba, Señal, Decisión). Los hallazgos pueden ajustar prioridades del roadmap.

## 6. Alcance de este proyecto (v1)

**Objetivo de la v1:** pasar del PMV con datos simulados a una **aplicación piloto funcional con datos reales**, de 3 a 5 corredores críticos, usable por la Secretaría durante un **piloto de ~4 semanas**.

### Incluido (v1)

1. **Ingesta de datos** desde la Plataforma central CGM Cali y analítica de tráfico para los corredores piloto. Mecanismo **[POR CONFIRMAR]**: API, exportación CSV/Excel periódica o carga manual asistida.
2. **Motor de priorización transparente y basado en reglas — regla ajustada (2026-11-16): "motociclista primero, luego PET, recurrencia de desempate".** Orden en cascada: (1) los eventos con **motociclista** involucrado suben al tope del tablero — actor prioritario del piloto: el Excel de ejemplo de la plataforma no incluye peatones, y la Motocicleta es el actor con menor TTC (near-misses más cercanos a la colisión, 2,3–2,7 s) y mayor siniestralidad en Cali; (2) dentro de cada grupo, orden por PET ascendente (más cercano a 0 s = más urgente); (3) desempate: sube el evento de la intersección que acumula más eventos críticos (PET < 1 s) en el periodo. Cada prioridad debe poder explicar su criterio. **No es un modelo de caja negra.** [Norte del producto: cuando la plataforma entregue near-misses con peatones (pregunta abierta #8), el actor prioritario vuelve a ser el peatón.]
3. Las **6 pantallas del flujo**, con datos reales y filtros funcionales.
4. **Trazabilidad obligatoria** en cada prioridad y recomendación: fuente, periodo, criterio, confianza y limitaciones.
5. **Recomendaciones sugeridas, nunca automáticas — mecanismo confirmado (2026-11-14): catálogo + texto libre.** El sistema sugiere del catálogo de intervenciones según el patrón del evento nearness (actores, franja horaria, tipo de conflicto); el catálogo se parametriza con agentes de tránsito. El usuario siempre puede ajustar la sugerencia o escribir una libre antes de registrar la decisión. **Estructura de cada ítem del catálogo (confirmada 2026-11-14):** tipo de intervención, patrón de riesgo que ataca, descripción clara (lenguaje no técnico), responsable típico, plazo típico de ejecución y prerrequisitos (presupuesto, permisos, validación en campo). Con esto, el formulario de decisión llega prellenado con responsable y fecha objetivo sugeridos.
6. **Registro persistente** de decisiones y seguimiento, con historial: la "memoria de decisión". Incluye el **registro de ejecución con evidencia (confirmado 2026-11-14):** quien ejecuta la intervención marca la decisión como "ejecutada" adjuntando **fotos, documento oficial y/o nota de texto** con la fecha real de ejecución; el caso pasa a seguimiento y con esa fecha arranca la ventana "después" del comparativo (ítem 7); el decididor cierra el caso. [Acción que el PMV no contempla — cierra el vacío detectado frente a idea.md.]
7. **Comparativo antes/después por intersección intervenida — diseño confirmado (2026-11-14): "bandas + mínimo".** Bandas de severidad basadas en PET — Crítico: PET < 1 s (umbral propio de la plataforma), Alto: 1–3 s, Moderado: 3–5 s [umbrales 1/3/5 s POR VALIDAR con Observatorio/ENRUTA] — comparadas en ventanas similares (ej. 4 semanas antes vs. 4 después de la intervención), con el **PET mínimo como cifra titular** (ej. "el evento más peligroso pasó de 0,74 s a 1,8 s"). Es medición descriptiva sobre datos ya ingestados, no medición causal. [Nota: promovido de v2 a v1 el 2026-11-14 porque el flujo de idea.md lo exige.]
8. **Evidencia en video embebida — estrategia confirmada (2026-11-14): reproductor embebido con clips de demostración.** Hoy la plataforma CGM es streaming 24/7 **sin clips almacenados por evento**; el guardado de videoclips es funcionalidad futura con acceso por API. Diseño: el modelo de datos ya incluye `video_url` por evento y la pantalla de evidencia muestra el reproductor embebido; mientras llega la API, `video_url` apunta a clips de demostración **claramente marcados como simulados** (fuente ideal: clips autorizados por ENRUTA — las demostraciones del proveedor o cortos grabados de las cámaras SAST). Al llegar la API real, se cambia la fuente sin rehacer la interfaz (principio de fuente intercambiable). [POR CONFIRMAR con ENRUTA: formato, duración y retención de los clips futuros por API.]
9. **Acceso con usuarios** para ENRUTA y la Secretaría — **roles confirmados (2026-11-14): consulta, decisión, operación, administración.** El rol de **operación** (agente, cuadrilla o contratista que ejecuta) ve solo sus casos asignados y puede registrar la ejecución con su evidencia, sin decidir ni administrar. **[POR CONFIRMAR nivel de seguridad exigido y mecanismo de alta de usuarios operativos.]**
10. **Exportación — documentos confirmados (2026-11-14):** (a) ficha PDF del caso (prioridad con su evidencia, recomendación, decisión y estado); (b) informe de decisiones del periodo (Excel/PDF: qué, quién, cuándo, estado); (c) comparativo antes/después en PDF (bandas de severidad + PET mínimo); (d) descarga de datos crudos en Excel para análisis propios del Observatorio.

### Fuera de alcance (v1)

- Nuevos modelos de visión por computador o entrenamiento de IA. Se usa lo que la plataforma ya entrega.
- **Semaforización / red semafórica**: las intersecciones con cámaras son independientes de esa red. **No incluir.**
- Integración en tiempo real con todos los sistemas de la ciudad.
- Automatización de decisiones o ejecución automática de intervenciones.
- Medición causal de reducción de siniestros. Se deja preparado el registro antes/después, pero no se mide en la v1.
- Tablero exhaustivo con todos los indicadores disponibles. Menos es más: solo lo que sirve para decidir.
- Resolver la gobernanza interinstitucional completa. Se documenta como riesgo.

### Candidatos para v2 (no construir ahora)

- Cruce con IPAT (siniestros reales) como lente de mediano plazo y casos documentados como lecciones aprendidas. [Nota 2026-11-14: el comparativo de nearness antes/después pasó a v1 (ítem 7); lo que queda en v2 es la medición causal de siniestralidad.]
- Más corredores o cobertura de toda la ciudad.
- Alertas o notificaciones a responsables.
- Integración con otras fuentes (Observatorio, reportes ciudadanos, DATIC).

## 7. Criterios de éxito de la v1

- Un usuario de la Secretaría identifica la prioridad principal **sin ayuda** y explica por qué es prioritaria.
- El recorrido de prioridad a decisión registrada toma pocos minutos, frente al proceso manual actual de revisar y cruzar datos.
- Cada recomendación muestra su evidencia y sus limitaciones.
- Las decisiones quedan registradas con responsable, fecha y estado, y se pueden consultar después.
- ENRUTA puede operar y actualizar el panel sin depender de una sola persona.

## 8. Restricciones y principios de diseño

- **Resiliencia institucional:** el producto debe sobrevivir a cambios de administración pública. Prioriza la documentación, la operación por ENRUTA y que no dependa de personas específicas.
- **Recomendación ≠ orden:** el panel apoya la decisión humana; nunca la reemplaza.
- **Trazabilidad visible** en todo dato que sustente una prioridad.
- **Complejidad mínima:** si algo se puede simular o hacer manualmente para aprender, no se integra todavía.
- **Datos controlados:** no presentar como reales cifras no autorizadas por las entidades. Mientras no haya datos autorizados, marcar claramente los datos simulados.
- **Lenguaje claro para funcionarios públicos**, no técnico. Interfaz en español.
- **Entrada sin fricción para el agente (confirmado 2026-11-14):** por defecto, vista completa de las intersecciones piloto ya priorizada, con filtros grandes y simples (intersección, actor vial, periodo) y opción de "fijar" las intersecciones de interés de cada usuario. Sin gestión de asignaciones en v1.
- **Accesibilidad básica**: contraste, foco visible y uso desde escritorio y móvil.
- **El crédito público es de la Secretaría** y de sus agentes de tránsito. ENRUTA aparece como aliado técnico, sin protagonismo.
- **No hay conflicto** entre ENRUTA y la Secretaría. No modelar el producto como herramienta de control o auditoría de una entidad sobre otra.

## 9. Nomenclatura y marca (obligatorio)

- En la **interfaz, documentos formales y entregables**, la fuente se llama **"Plataforma central CGM Cali y analítica de tráfico"**. No mostrar el nombre "Vialyzer" en la UI.
- **No usar el logo de Vialyzer** en ningún lugar (no hay autorización).
- Nombre de trabajo del producto en el PMV: **"Inteligencia para la Decisión"** / "Panel de Decisión".
- **Nombre confirmado del producto (2026-11-14): "Cali Previene".** Criterios que cumple: claro y conciso, en español, centrado en prevención (la promesa central del producto), cero jerga técnica para usuarios no tecnológicos, y suena a programa institucional de la ciudad — facilita la apropiación por la Secretaría de Movilidad.

## 10. Preguntas abiertas para la fase de cuestionamiento de GSD

1. ¿Cómo se extraen los datos de la plataforma: API, exportaciones o acceso a base de datos? ¿Con qué frecuencia y qué campos?
2. ¿Qué corredores o intersecciones conforman el piloto (3 a 5)?
3. ¿Dónde se aloja la aplicación: infraestructura de ENRUTA, nube, otra? ¿Qué stack prefiere o soporta TI de ENRUTA?
4. ¿Qué exigencias de seguridad, protección de datos (Ley 1581 de 2012, habeas data) y autenticación aplican?
5. ¿Quién valida las reglas de priorización y los umbrales: TI de ENRUTA, el Observatorio o la Secretaría?
6. ¿Quién en la Secretaría será el usuario piloto? Hay una reunión prevista con la única persona que hoy tiene usuario.
7. ¿La v1 debe funcionar con datos simulados mientras llega el acceso autorizado? (Se sugiere que sí, con la fuente intercambiable.)
8. **[NUEVO 2026-11-14, del análisis del Excel de ejemplo]** ¿La plataforma entrega peatones como actor vial en sus near-misses (y su volumen)? El Excel de ejemplo solo trae 6 actores vehiculares — sin peatones, la regla "peatón primero" no tendría datos. **[2026-11-16: mientras tanto, el piloto prioriza motociclistas — regla ajustada en la sección 6; la ausencia de peatones se considera un error de la muestra/plataforma que debe corregirse.]**
9. **[NUEVO 2026-11-14]** ¿La plataforma puede entregar **eventos individuales** de near-miss (fecha/hora, PET por evento, referencia de video), o solo agregados por intersección × periodo × actor como el Excel de ejemplo (`Idea/Context/Datos/README.md`)? El flujo evento→decisión→video requiere el nivel de evento.

## 11. Supuestos actuales

- **[SUPUESTO]** La plataforma puede entregar, al menos por exportación, eventos o conteos de riesgo por intersección, fecha/hora y tipo de actor vial.
- **[SUPUESTO]** Una aplicación web ligera es suficiente para el piloto, sin necesidad de una plataforma empresarial.
- **[SUPUESTO]** El equipo de desarrollo es pequeño: Melissa más apoyo de TI de ENRUTA y agentes de IA.

## 12. Documentos de referencia del proyecto

- `Panel de Decision - PMV interactivo.html`: prototipo navegable (flujo y diseño de referencia).
- `PMV de media resolucion.docx`: hipótesis, alcance, experimento y reglas del PMV.
- `Propuesta de valor diferenciada.docx`, `Segmento objetivo y analisis competitivo.docx`, `Modelo de negocio y generacion de ingresos.docx`: estrategia del caso.
- `Registro de Sesiones y Matriz de Evidencia.xlsx`: evidencia de la validación con usuarios.
- `Mapa_Capacidades_ENRUTA.xlsx`, `Service Blueprint AS-IS.xlsx`: capacidades y proceso actual.
