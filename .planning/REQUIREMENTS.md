# Requirements: Cali Previene

**Defined:** 2026-11-14
**Core Value:** Que un funcionario identifique sin ayuda qué casi-accidente atender primero, entienda por qué y decida con una recomendación explicada — para prevenir accidentes antes de que ocurran.

## v1 Requirements

Requisitos de la aplicación piloto funcional con datos reales (o simulados marcados mientras llega el acceso autorizado), de 3 a 5 corredores críticos, usable por la Secretaría durante un piloto de ~4 semanas.

### Ingesta y modelo de datos

- [x] **DATA-01**: El sistema ingiere eventos nearness (intersección, fecha/hora, PET en segundos, actores viales involucrados) desde la Plataforma CGM para los corredores piloto. Mecanismo [POR CONFIRMAR]: API, exportación CSV/Excel periódica o carga manual asistida.
- [x] **DATA-02**: El modelo de datos nace del **evento nearness** (no del "corredor" genérico del PMV): intersección, fecha/hora, PET, actores involucrados, video_url.
- [x] **DATA-03**: Mientras llegue el acceso autorizado, el sistema funciona con datos simulados claramente marcados, con fuente intercambiable (sin rehacer interfaz al cambiar a datos reales).

### Priorización y presentación

- [x] **PRIOR-01**: El tablero ordena en cascada: (1) eventos con el actor prioritario al tope — en el piloto: **motociclista** (el Excel CGM no incluye peatones; al llegar datos de peatón, el actor prioritario vuelve a ser el peatón); (2) dentro de cada grupo, PET ascendente (más cercano a 0 s = más urgente); (3) desempate por recurrencia (intersección que acumula más eventos críticos PET < 1 s en el periodo).
- [x] **PRIOR-02**: Cada prioridad explica su criterio de forma transparente (no es caja negra): fuente, periodo, criterio, nivel de confianza y limitaciones.
- [x] **PRIOR-03**: El agente entra por defecto a la vista completa de intersecciones piloto priorizada, con filtros grandes y simples (intersección, actor vial, periodo) y opción de "fijar" intersecciones de interés.
- [x] **PRIOR-04**: El usuario identifica la prioridad principal sin ayuda y explica por qué es prioritaria.

### Evidencia y video

- [x] **VIDEO-01**: La pantalla de evidencia muestra el video del evento en reproductor embebido, sin salir del panel.
- [x] **VIDEO-02**: Mientras la plataforma CGM no entregue clips (funcionalidad futura por API), el video_url apunta a clips de demostración claramente marcados como simulados ("CLIP DE DEMOSTRACIÓN — no corresponde al evento real").
- [x] **VIDEO-03**: Al llegar la API real de clips, se cambia la fuente sin rehacer la interfaz.

### Recomendaciones y decisión

- [x] **REC-01**: El sistema sugiere recomendaciones del catálogo según el patrón del evento (actores, franja horaria, tipo de conflicto). Nunca automáticas.
- [x] **REC-02**: Cada ítem del catálogo lleva: tipo de intervención, patrón de riesgo que ataca, descripción clara (lenguaje no técnico), responsable típico, plazo típico y prerrequisitos (presupuesto, permisos, validación en campo).
- [x] **REC-03**: El formulario de decisión llega prellenado con responsable y fecha objetivo sugeridos por el catálogo; el usuario siempre puede ajustar o escribir una recomendación libre.
- [x] **REC-04**: Las decisiones quedan registradas de forma persistente con responsable, fecha y estado, y se pueden consultar después (memoria de decisión).

### Ejecución y seguimiento

- [ ] **EXEC-01**: El ejecutor (rol operación) marca la decisión como "ejecutada" adjuntando fotos, documento oficial y/o nota de texto con la fecha real de ejecución.
- [ ] **EXEC-02**: Al registrarse la ejecución, el caso pasa a seguimiento y arranca la ventana "después" del comparativo; el decididor cierra el caso.
- [ ] **EXEC-03**: El seguimiento muestra estado (en curso / seguimiento / cerrado) y próxima revisión por caso.

### Comparativo antes/después

- [ ] **COMP-01**: Por intersección intervenida, el comparativo muestra bandas de severidad PET (Crítico < 1 s, Alto 1–3 s, Moderado 3–5 s) en ventanas similares (ej. 4 semanas antes vs. 4 después).
- [ ] **COMP-02**: El comparativo muestra el PET mínimo como cifra titular (ej. "el evento más peligroso pasó de 0,74 s a 1,8 s").
- [ ] **COMP-03**: Los umbrales de bandas son configurables (1/3/5 s iniciales, [POR VALIDAR] con Observatorio/ENRUTA).

### Acceso y roles

- [ ] **ROLE-01**: Acceso con usuarios para ENRUTA y la Secretaría con 4 roles: consulta, decisión, operación, administración. Nivel de seguridad [POR CONFIRMAR].
- [ ] **ROLE-02**: El rol operación ve solo sus casos asignados y puede registrar ejecución con evidencia, sin decidir ni administrar.
- [ ] **ROLE-03**: Cumplimiento Ley 1581 de 2012 (habeas data) en el manejo de videos y datos de personas.

### Exportación

- [ ] **EXPORT-01**: Ficha PDF del caso (prioridad con evidencia, recomendación, decisión y estado).
- [ ] **EXPORT-02**: Informe de decisiones del periodo en Excel/PDF (qué, quién, cuándo, estado).
- [ ] **EXPORT-03**: Comparativo antes/después en PDF (bandas + PET mínimo).
- [ ] **EXPORT-04**: Descarga de datos crudos en Excel para análisis propios del Observatorio.

## v2 Requirements

Diferidos a releases futuros. Seguimiento pero no en el roadmap actual.

### Expansión

- **V2-01**: Cruce con IPAT (siniestros reales) como lente de mediano plazo y casos documentados como lecciones aprendidas.
- **V2-02**: Más corredores o cobertura de toda la ciudad.
- **V2-03**: Alertas o notificaciones a responsables.
- **V2-04**: Integración con otras fuentes (Observatorio, reportes ciudadanos, DATIC).
- **V2-05**: Medición causal de reducción de siniestralidad.

## Out of Scope

Explícitamente excluido. Documentado para prevenir scope creep.

| Feature | Reason |
|---------|--------|
| Modelos nuevos de visión por computador / entrenamiento de IA | Se usa lo que la plataforma ya entrega |
| Semaforización / red semafórica | Las intersecciones con cámaras son independientes de esa red |
| Integración en tiempo real con todos los sistemas de la ciudad | Complejidad innecesaria para el piloto |
| Automatización de decisiones o ejecución automática | La decisión es humana; el panel apoya, nunca reemplaza |
| Medición causal de siniestros en v1 | Se deja preparado el registro antes/después; se mide en v2 |
| Tablero exhaustivo de todos los indicadores | Menos es más: solo lo que sirve para decidir |
| Gobernanza interinstitucional completa | Se documenta como riesgo, no se resuelve en el producto |
| Nombre/logo "Vialyzer" en la UI | Sin autorización; se usa "Plataforma central CGM Cali y analítica de tráfico" |

## Traceability

Qué fases cubren qué requisitos. Se actualiza durante la creación del roadmap.

| Requirement | Phase | Status |
|-------------|-------|--------|
| DATA-01..03 | Phase 1 | Complete (2026-11-18) |
| PRIOR-01..04 | Phase 2 | Pending |
| VIDEO-01..03 | Phase 3 | Pending |
| REC-01..04 | Phase 3 | Pending |
| EXEC-01..03 | Phase 4 | Pending |
| COMP-01..03 | Phase 4 | Pending |
| ROLE-01..03 | Phase 5 | Pending |
| EXPORT-01..04 | Phase 5 | Pending |

**Coverage:**
- v1 requirements: 27 total
- Mapped to phases: 27
- Unmapped: 0

---
*Requirements defined: 2026-11-14*
*Last updated: 2026-11-14 after /gsd-explore*
