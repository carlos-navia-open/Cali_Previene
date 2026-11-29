# Roadmap: Cali Previene

## Overview

Pasar del PMV con datos simulados a una **aplicación piloto funcional** que convierta los eventos nearness (PET) de la Plataforma CGM en prioridades explicadas, recomendaciones y decisiones registradas para la Secretaría de Movilidad de Cali. El camino: primero la base técnica con datos simulados (modelo por evento, fuente intercambiable), luego el motor de priorización transparente, después el flujo completo del usuario (evidencia en video, recomendaciones, decisión), la ejecución con evidencia y el comparativo antes/después, y por último el acceso con roles y la exportación para comités — dejando la aplicación lista para un piloto de ~4 semanas con 3–5 corredores.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Base técnica y modelo de datos por evento** - Backend, base de datos, modelo de evento nearness y carga de datos simulados marcados
- [x] **Phase 2: Motor de priorización y tablero** - Regla cascada (motociclista primero en piloto → PET → recurrencia) con explicación transparente y vista completa con filtros (completed 2026-11-21)
- [x] **Phase 3: Flujo del usuario: video, recomendaciones y decisión** - Pantallas 2–5 del flujo con reproductor embebido, catálogo de recomendaciones y registro de decisión (completed 2026-11-23)
- [ ] **Phase 4: Ejecución, seguimiento y comparativo antes/después** - Registro de ejecución con evidencia por el ejecutor, memoria de decisión y comparativo por bandas
- [ ] **Phase 5: Roles, seguridad y exportación** - Autenticación con 4 roles, cumplimiento Ley 1581 y documentos de salida para comités

## Phase Details

### Phase 1: Base técnica y modelo de datos por evento
**Goal**: As a funcionario de la Secretaría de Movilidad, I want to cargar, recargar y consultar los eventos nearness simulados desde la aplicación web (pantalla de administración y API de consulta), so that la base técnica quede lista para priorizar casi-accidentes y decidir con datos marcados como simulados.
**Mode**: mvp
**Depends on**: Nothing (first phase)
**Requirements**: DATA-01, DATA-02, DATA-03
**Success Criteria** (what must be TRUE):
  1. Existe una aplicación web servida por un backend con base de datos (no HTML estático).
  2. La base de datos contiene eventos nearness simulados, claramente marcados como simulados, para 3–5 intersecciones.
  3. Cambiar la fuente de datos (simulada → real) no requiere cambios de interfaz.
**Plans**: 5/5 plans complete (4 ejecutados + 1 de cierre de brechas UAT)

Plans:
**Wave 1**
- [x] 01-01-PLAN.md — Walking Skeleton: ruta viva de extremo a extremo (cascarón + backend + ingesta simulada)

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 01-02-PLAN.md — Ingesta completa: calibración verificada, purgar/recargar, CLI y API de consulta

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 01-03-PLAN.md — Página /admin completa y cascarón pulido con pruebas de frontend
- [x] 01-04-PLAN.md — Clips de demostración y documentación (operación, generador, ADRs, manuales)

**Wave 5** *(cierre de brechas UAT — G-01-12, G-01-13)*
- [x] 01-05-PLAN.md — Cierre de brechas: contrato único de video /media/clips y CLI a prueba de cp1252

### Phase 2: Motor de priorización y tablero
**Goal**: As a funcionario de la Secretaría de Movilidad, I want to ver el tablero con el top de eventos priorizados por la regla cascada, con su explicación, filtros y fijar intersecciones, so that puedo decidir qué casi-accidente atender primero y entender por qué.
**Mode**: mvp
**Depends on**: Phase 1
**Requirements**: PRIOR-01, PRIOR-02, PRIOR-03, PRIOR-04
**Success Criteria** (what must be TRUE):
  1. El orden del tablero es motociclista primero (actor prioritario del piloto), luego PET ascendente, con recurrencia como desempate — verificable con datos de prueba.
  2. Cada prioridad muestra fuente, periodo, criterio, nivel de confianza y limitaciones.
  3. Un usuario nuevo identifica la prioridad principal sin ayuda y explica por qué.
**UI hint**: yes — primera interfaz visible: pantalla 1 (tablero de prioridades con filtros y KPIs)
**Plans**: 4/4 plans complete

Plans:
- [x] 02-02-PLAN.md
- [x] 02-03-PLAN.md
- [x] 02-04-PLAN.md
- [x] 02-01: TBD

### Phase 3: Flujo del usuario: video, recomendaciones y decisión
**Goal**: Pantallas 2–5 completas: detalle del evento, evidencia con video embebido (clips demo marcados), recomendación sugerida del catálogo (ajustable/texto libre) y registro persistente de decisión con responsable y fecha.
**Mode**: mvp
**Depends on**: Phase 2
**Requirements**: VIDEO-01, VIDEO-02, VIDEO-03, REC-01, REC-02, REC-03, REC-04
**Success Criteria** (what must be TRUE):
  1. El agente abre el detalle de un evento y reproduce el video embebido con marcación "CLIP DE DEMOSTRACIÓN".
  2. El sistema sugiere recomendaciones del catálogo según el patrón y permite ajustarlas o escribirlas libres.
  3. Una decisión registrada persiste (sobrevive reinicios) con responsable, fecha y estado.
**UI hint**: yes — pantallas 2–5 (detalle del evento, evidencia con video embebido, recomendación, registro de decisión)
**Plans**: 5/5 plans complete

Plans:
**Wave 1**
- [x] 03-01-PLAN.md — Modelo de decisión con historial append-only, catálogo semilla aprobado por la usuaria y API de decisiones

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 03-02-PLAN.md — Pipeline de causa simulada (generador → BD) y detalle del evento con recomendaciones por causa (?causa_id) + catálogos de causas/personas

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 03-03-PLAN.md — Chip de decisión embebido en prioridades con filtro solo_sin_decision y purga segura (409)
- [x] 03-04-PLAN.md — Pantalla dedicada /evento/:id: video con velocidades, recomendaciones por causa y registro de decisión

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 03-05-PLAN.md — Memoria de decisión /decisiones, chip y filtro rápido en el tablero, y documentación operativa

### Phase 4: Ejecución, seguimiento y comparativo antes/después
**Goal**: El ejecutor registra la ejecución con evidencia (fotos, documento, nota) y fecha real; el caso pasa a seguimiento; el comparativo por intersección muestra bandas de severidad (1/3/5 s configurables) y PET mínimo antes vs. después.
**Mode**: mvp
**Depends on**: Phase 3
**Requirements**: EXEC-01, EXEC-02, EXEC-03, COMP-01, COMP-02, COMP-03
**Success Criteria** (what must be TRUE):
  1. Un ejecutor marca un caso como ejecutado adjuntando evidencia y fecha real; el caso pasa a seguimiento.
  2. El comparativo muestra las bandas de severidad y el PET mínimo de las ventanas antes/después.
  3. Los umbrales de bandas son configurables sin tocar código.
**UI hint**: yes — pantalla 6 (seguimiento y comparativo) + formulario de registro de ejecución con evidencia
**Plans**: 4 plans

Plans:
**Wave 1**
- [ ] 04-01-PLAN.md — Backend de ejecución: evidencia multipart (checkpoint python-multipart), máquina de estados D-05..D-08 y seguimiento consultable con computados

**Wave 2** *(04-02 y 04-03 en paralelo, bloqueados por 04-01)*
- [ ] 04-02-PLAN.md — Comparativo antes/después (ventanas 4+4, recálculo con umbrales vigentes, PET mínimo), columna banda congelada, GET/PUT parámetros y escenario demo D-19/D-20
- [ ] 04-03-PLAN.md — Frontend de seguimiento: /seguimiento (sketch 007), tarjeta enfocada /ejecucion/:decisionId (sketch 008) y cierre del caso en /evento/:id

**Wave 3** *(bloqueado por 04-02 y 04-03)*
- [ ] 04-04-PLAN.md — Comparativo en la interfaz según S-09 (checkpoint de decisión) + sección de umbrales en /admin y build de cierre

### Phase 5: Roles, seguridad y exportación
**Goal**: Autenticación con 4 roles (consulta, decisión, operación, administración) alineada a Ley 1581 de 2012, y los 4 documentos de exportación operativos.
**Mode**: mvp
**Depends on**: Phase 4
**Requirements**: ROLE-01, ROLE-02, ROLE-03, EXPORT-01, EXPORT-02, EXPORT-03, EXPORT-04
**Success Criteria** (what must be TRUE):
  1. Cada rol solo accede a lo que le corresponde; operación registra evidencia sin decidir.
  2. Se generan los 4 documentos de exportación (ficha PDF, informe, comparativo PDF, Excel crudo).
  3. El manejo de videos y datos personales cumple las salvaguardas de Ley 1581 definidas para el piloto.
**UI hint**: yes — pantalla de login, vistas diferenciadas por rol y administración de usuarios/catálogo
**Plans**: 6/6 plans executed

Plans:
**Wave 1**
- [x] 05-01-PLAN.md — Tracer de autenticación: login end-to-end (sesión en BD con cookie httpOnly, pwdlib argon2, seed del admin), matriz de permisos server-side en los routers existentes con propiedad de casos (D-01) y expiración de sesión por inactividad server-side (D-07)

**Wave 2** *(bloqueado por 05-01)*
- [x] 05-02-PLAN.md — /media autenticado con bitácora de descargas (D-10) y administración de usuarios desde /admin (D-04/D-05/D-06/D-08, sketch 012)
- [x] 05-06-PLAN.md — Aviso de inactividad en la interfaz: modal a los 28 min, renovación y cierre a los 30 (D-07)

**Wave 3** *(bloqueado por 05-02)*
- [x] 05-03-PLAN.md — Vistas por rol: menú y aterrizaje por rol (sketch 011), acciones condicionadas y vista "Mis casos" del rol operación (D-01)

**Wave 4** *(bloqueado por 05-03)*
- [x] 05-04-PLAN.md — Exportación: los 4 documentos (ficha PDF, informe Excel con rango libre, comparativo PDF, Excel crudo de 3 hojas) con escalonado por rol (D-02), marca de simulados (D-15) y manuales actualizados

**Wave 5** *(bloqueado por 05-02; solapamiento de archivos con 05-04)*
- [x] 05-05-PLAN.md — CRUD del catálogo de recomendaciones/causas (D-04, D-13 de Fase 3): API de administración con guard de referencias + sección en /admin con el patrón del sketch 012

---
*Roadmap creado: 2026-11-14 desde /gsd-explore con fuente `Idea/Context/ALCANCE_PANEL_DECISION.md`*
