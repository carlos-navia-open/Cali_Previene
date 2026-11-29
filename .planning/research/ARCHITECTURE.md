# Research: Arquitectura — Cali Previene

**Researched:** 2026-11-14
**Domain:** Aplicación web full-stack con flujo de decisión sobre eventos nearness (PET)
**Confidence:** HIGH en la forma arquitectónica (decisiones confirmadas en /gsd-explore); MEDIUM en componentes concretos (pendientes de stack)

<user_constraints>
## User Constraints

### Locked Decisions (de /gsd-explore 2026-11-14)
- App completa: backend + BD + autenticación; el HTML del PMV es sketch, no base de código
- Unidad de datos: el **evento nearness** (no el "corredor" genérico del PMV)
- Motor de priorización en backend, transparente, no caja negra
- Video embebido con clips demo marcados; fuente intercambiable para la API futura
- 4 roles: consulta, decisión, operación, administración
- Solo lectura sobre la plataforma CGM: nunca modificar la fuente

### Agent's Discretion
- Partición interna de servicios (monolito modular vs microservicios → se recomienda monolito modular)
- Detalles de ORM/capa de datos según stack elegido

### Deferred (OUT OF SCOPE)
- Tiempo real (websockets/streaming) — la ingesta es periódica, no en vivo
- Colas de mensajes / event streaming — innecesario para el volumen del piloto
</user_constraints>

## Resumen ejecutivo

Arquitectura de **tres capas con monolito modular**: frontend web (6 pantallas), backend API con la lógica de negocio (priorización, decisiones, recomendaciones, comparativo), y persistencia relacional. El diseño clave es el **desacoplamiento de la fuente de datos** mediante una capa de ingesta con interfaz única (`ProveedorEventos`), lo que permite operar con datos simulados marcados hoy y conectar la plataforma CGM mañana sin tocar interfaz ni lógica — el principio de "fuente intercambiable" que gobierna DATA-03 y VIDEO-03.

El diagrama canónico vive en `Idea/Context/arquitectura-cali-previene.mmd` (validado 2026-11-14). Este documento lo complementa con los contratos internos y el modelo de datos que la Phase 1 debe materializar.

## Diagrama canónico

Ver `Idea/Context/arquitectura-cali-previene.mmd`. Resumen de bloques:

```
Fuentes (CGM/SAST, solo lectura) → Ingesta → [BD + refs video]
                                                  ↓
                              Backend: priorización → decisiones → recomendaciones → comparativo
                                                  ↓
                        Frontend: 6 pantallas → Usuarios (4 roles) + Exportación (PDF/Excel)
```

## Modelo de datos núcleo (entidades y relaciones)

```
INTERSECCION (1) ──< EVENTO_NEARNESS >── (N) ACTOR_VIAL        ← datos, solo lectura lógica
                        │  campos: id, interseccion_id, fecha_hora,
                        │  pet_segundos, video_url, tipo_conflicto, origen_carga
                        │
                 ──< PRIORIDAD? NO: la prioridad SE CALCULA, no se almacena >
                        │
EVENTO_NEARNESS (1) ──< (0..1) DECISION >── (0..1) EJECUCION ──< EVIDENCIA
                        │             │ campos: accion (intervenir/validar/   │ campos: tipo
                        │             │ monitorear/descartar), responsable,    │ (foto/doc/nota),
                        │             │ fecha_objetivo, motivo, estado,        │ archivo, fecha,
                        │             │ alternativa_descartada                 │ registrado_por
                        │
                 ──< COMPARATIVO (calculado on-demand: bandas + PET mínimo,
                                ventanas antes/después desde fecha_ejecucion) >

CATALOGO_RECOMENDACION: id, tipo_intervencion, patron_riesgo (JSON:
                        actores/franja/conflicto), descripcion, responsable_tipico,
                        plazo_tipico, prerrequisitos
USUARIO: id, nombre, email, rol (consulta/decision/operacion/administracion),
         intersecciones_fijadas (JSON)
```

**Decisiones implícitas que Phase 1 debe respetar:**

1. **La prioridad no se persiste, se calcula** en cada consulta con la regla cascada (actor prioritario → PET ascendente → recurrencia de desempate; revisada 2026-11-16: en el piloto el actor prioritario es el **motociclista** — el Excel CGM no incluye peatones; revisada 2026-11-26: el actor prioritario vuelve a ser **peatón** tras el acceso a la plataforma real — evidencia de casi-accidentes con peatón, PET ≈ 0,59 s en Calle 25 - Av. 2N — ver PROJECT.md y el memo .planning/decisions/2026-11-26-ajustes-comparacion-plataforma-real.md). Así los umbrales son ajustables sin migraciones, y el orden siempre es explicable.
2. **El origen del dato se marca en la fila** (`origen_carga: simulado|api|csv|manual`): es el mecanismo que permite mostrar "DATOS SIMULADOS" y auditar qué es real.
3. **Ejecución es el evento que abre la ventana "después"** del comparativo: su `fecha_real` define el corte.
4. **Evidencia polimórfica** (foto/documento/nota) en una sola tabla con `tipo` — simplifica el registro del ejecutor.

## Contratos internos (límites de módulos)

| Módulo | Responsabilidad | No hace |
|--------|----------------|---------|
| `ingesta` | Obtener eventos del origen (simulado/API/CSV/manual), normalizarlos, marcar origen | Calcular prioridades; tocar la fuente con escrituras |
| `priorizacion` | Dado un conjunto de eventos + filtros, devolver lista ordenada CON explicación por ítem | Persistir orden; decidir |
| `decisiones` | CRUD de decisiones con reglas de estado (decidida → en curso → ejecutada → cerrada) | Sugerir recomendaciones |
| `recomendaciones` | Dado el patrón del evento, sugerir del catálogo; CRUD del catálogo (rol admin) | Registrar decisiones |
| `comparativo` | Dada una ejecución, calcular bandas y PET mínimo antes/después | Medir causalidad (eso es v2) |
| `acceso` | Autenticación, 4 roles, intersecciones fijadas | Lógica de negocio |

## Flujos críticos

**Flujo 1 — Consulta diaria del agente (H1):** login → GET prioridades (filtros/fijadas) → backend calcula cascada y devuelve orden + explicación → pantalla 1. *Sin escrituras.*

**Flujo 2 — Decisión (H2/H5):** detalle evento → video (referencia) → sugerencia del catálogo por patrón → usuario ajusta o elige libre → registra decisión (quién, cuándo, motivo) → estado "decidida".

**Flujo 3 — Ejecución y comparativo (H5 + ítem 7 del alcance):** ejecutor (rol operación) marca ejecutada + evidencia + fecha real → estado "ejecutada" → comparativo calcula ventanas desde esa fecha → decididor cierra caso.

## Riesgos arquitectónicos

| Riesgo | Mitigación |
|--------|-----------|
| La API futura de clips CGM cambie el contrato de video | `video_url` + tabla de referencias con estado; el reproductor consume una URL, no el contrato del proveedor |
| Volumen de eventos crezca al escalar a más intersecciones (v2) | Índices por (interseccion, fecha_hora, pet_segundos); la cascada se calcula sobre agregados precalculables si hace falta |
| Doble registro de ejecución (rol operación) | Regla de estado en backend: una decisión ejecutada no admite segunda ejecución sin reabrir |
| Dependencia de una persona para operar (restricción institucional) | Documentación de operación y despliegue como requisito de Phase 1, no como extra |
