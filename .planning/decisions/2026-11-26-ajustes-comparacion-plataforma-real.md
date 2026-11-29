# Memo de decisiones — Ajustes tras la comparación con la plataforma real

**Fecha:** 2026-11-26

**Fuente:** acceso a la Plataforma central CGM Cali y analítica de tráfico (25-nov-2026) y comparación contra Cali Previene; evidencia nueva de casi-accidentes con peatón (PET promedio ≈ 0,59 s en Calle 25 - Av. 2N, semana 19–25 de noviembre).

**Estado:** decisiones aprobadas y registradas. La implementación de cada ajuste se ejecuta en los ítems rápidos 261126-h12..h15 — este memo NO cambia código.

**Alcance:** los datos siguen siendo simulados y rotulados como tales; en la interfaz y los entregables la fuente se llama "Plataforma central CGM Cali y analítica de tráfico" (sin marcas comerciales de terceros).

**Documento fuente:** [docs/ajustes-comparacion-plataforma-real-2026-11-26.md](../../docs/ajustes-comparacion-plataforma-real-2026-11-26.md)

Patrón: registro de la revisión del 16-nov — filas Decision / Rationale / Outcome en la tabla Key Decisions de PROJECT.md + notas en línea en `research/*.md` que remiten a PROJECT.md.

---

## Ajuste 1 — El actor prioritario vuelve a ser peatón

**Decisión:** el actor prioritario de la regla de priorización vuelve a ser **peatón** (se revierte el piloto de motociclista del 16-nov). La cascada (actor prioritario primero → PET ascendente → recurrencia crítica → id) y el chip de actor prioritario quedan intactos: solo cambia el actor.

**Rationale:** la plataforma real sí registra casi-accidentes con PEATÓN como actor invadido — PET promedio ≈ 0,59 s en Calle 25 - Av. 2N (semana 19–25 nov). El piloto de motociclista del 16-nov se tomó porque el Excel agregado no traía peatones; la condición de vuelta a peatón ("al llegar datos de peatón") hoy se cumple.

**Archivos afectados:** proveedor simulado (`backend/app/providers/simulado_cgm.py`, fila sintética de peatón sin editar el JSON original), regla de priorización (`backend/app/services/priorizacion.py`), causa probable para peatón en el generador, textos del frontend ("Prioritario: peatón · …", tarjeta "Eventos con actor prioritario"), tests de priorización y calibración.

**Alternativas descartadas:** ninguna listada en el documento fuente — la reversión es directa: la cascada no cambia, solo el actor.

Detalle completo: [Ajuste 1 del documento fuente](../../docs/ajustes-comparacion-plataforma-real-2026-11-26.md).

---

## Ajuste 2 — Criterio único para las cifras de eventos críticos

**Decisión:** ambas cifras de críticos (Inicio y detalle del evento) cuentan la **banda congelada "crítico"** (PET < 1 s al momento de la ingesta) como criterio único, y la recurrencia del detalle se **acota al mes del evento**.

**Rationale:** hoy son dos criterios y dos alcances distintos — 241 en Inicio (PET < 1 s en vivo, constante, todas las intersecciones) vs. 696 del detalle (banda congelada, solo la intersección, sin acotar periodo: feb–oct 2026 completo). No es un error de cálculo, pero el rótulo "en el periodo" resulta engañoso junto a "Periodo: octubre 2026".

**Rótulos exactos acordados:** Inicio → "Eventos críticos del mes (banda crítica, PET < 1 s) · todas las intersecciones" (con "(según filtros)" cuando haya filtros activos). Detalle → "Casi-accidentes críticos de esta intersección en {mes} (PET < 1 s)".

**Archivos afectados:** indicadores del tablero (backend), recurrencia del detalle (backend), rótulos en Inicio y detalle del evento (frontend), aserciones de indicadores y recurrencia (tests backend y frontend).

**Alternativas descartadas:** ninguna listada en el documento fuente.

Detalle completo: [Ajuste 2 del documento fuente](../../docs/ajustes-comparacion-plataforma-real-2026-11-26.md).

---

## Ajuste 3 — Comparativo: "Pendiente" con ventana incompleta y efecto de intervención simulado

**Decisión:** mientras la ventana "después" no cumpla 4 semanas, el comparativo muestra **"Pendiente"** (sin conteos, sin flechas de tendencia, sin frase de impacto). El generador modela un **efecto de intervención simulado y documentado** para la intersección intervenida del escenario demo, y la nueva cifra de críticos antes/después y el **% de disminución se calculan en el backend**, visibles solo con ventana completa.

**Rationale:** la tabla muestra los conteos parciales (0) y flechas de tendencia, y el duelo de PET mínimo "después" se muestra igual — parece una mejora que no existe. El escenario demo (Carrera 56 - Calle 9, ejecución del 15-ago-2026) nace con las dos ventanas completas, pero la mejora visible no está garantizada porque el generador no modela efecto de intervención; se calibra ≈ −35 % de eventos y PET medio ×≈ 2 ("el evento más peligroso pasó de 0,74 s a 1,8 s").

**Archivos afectados:** comparativo del frontend (estado "Pendiente"), generador (`backend/app/services/generador.py`), backend de comparativos (nueva cifra % de disminución), `docs/datos/generador.md` (supuestos), tests backend del nuevo campo y frontend del estado "Pendiente".

**Alternativas descartadas:** ninguna listada — se enmienda el comportamiento acordado en Fase 4 ("los datos parciales se muestran"): los datos siguen viajando del backend, pero la interfaz deja de presentar parciales como si fueran finales.

Detalle completo: [Ajuste 3 del documento fuente](../../docs/ajustes-comparacion-plataforma-real-2026-11-26.md).

---

## Ajuste 4 — El caso vencido del demo se nombra con una recomendación real

**Decisión:** el caso vencido del demo (**Carrera 56 - Calle 9**, PET 3,30 s) se nombra asignándole una **recomendación real del catálogo** en la siembra (coherente con la causa del evento), más un **parche de idempotencia** para las bases ya cargadas (la decisión vencida existente sin recomendación se actualiza al recargar).

**Rationale:** la decisión existe, pero se siembra sin recomendación del catálogo y todas las pantallas derivan el rótulo de decisión del título de la recomendación → muestran "—". Nombrarlo conserva la demostración del estado "Vencida" validado en el sketch 007.

**Archivos afectados:** siembra del escenario demo (asignación de la recomendación), parche de idempotencia de carga, pantalla de Seguimiento (donde aparece el caso).

**Alternativas descartadas:** **retirarlo del demo** — perdería la demostración del estado "Vencida".

Detalle completo: [Ajuste 4 del documento fuente](../../docs/ajustes-comparacion-plataforma-real-2026-11-26.md).

---

## Decisiones abiertas por confirmar

| Tema | Propuesta | Estado |
|---|---|---|
| Peso de severidad del peatón | 0,8, con sustento "actor vulnerable sin carrocería" | Por confirmar |
| Causa probable para eventos con peatón | "Prioridad de vía" (no cedió el paso), misma regla demostrativa actual | Por confirmar |
| Nombrar vs. retirar el caso vencido del demo | Nombrar con recomendación real del catálogo | **Resuelta a favor de nombrar** (Ajuste 4) |
