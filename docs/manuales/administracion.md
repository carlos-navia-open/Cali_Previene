# Manual de administración de datos

> ⚠ **Esqueleto (D-27):** este manual se completa con capturas de pantalla
> cuando la pantalla `/admin` madure (Fase 2). La operación de fondo está
> descrita en `docs/operacion/README.md`.

## Cargar datos de demostración

1. Abrir la aplicación y entrar a **Administración**.
2. Pulsar **Cargar datos de demostración**.
3. Verificar el resumen de estado: cuántos eventos quedaron, de qué periodo y
   con qué fuente.

*(Por llenar: capturas de la pantalla y del resumen.)*

## Purgar datos simulados

1. Entrar a **Administración**.
2. Pulsar **Purgar datos simulados**.
3. Confirmar en la ventana de diálogo (la operación no se puede deshacer).

*(Por llenar: capturas y advertencias sobre datos reales.)*

## Recargar datos

1. Entrar a **Administración**.
2. Pulsar **Recargar**: purga y carga en una sola operación.

*(Por llenar: capturas.)*

## Leer el resumen de estado

- **Eventos en la base:** cuántos casi-accidentes hay cargados.
- **Periodo cubierto:** desde → hasta las fechas de los eventos.
- **Fuente:** qué fuente se cargó (hoy: simulado).
- **Última ingesta:** cuándo se cargó y cuántos eventos trajo.

*(Por llenar: capturas con leyendas.)*

## Purga con decisiones registradas

**Si hay decisiones registradas sobre eventos de demostración, la purga y la
recarga se bloquean** con el mensaje: *"Hay decisiones registradas sobre
eventos de demostración. Gestione o anule esas decisiones antes de purgar,
o la memoria de decisión quedaría huérfana."* (código HTTP 409).

Qué hacer cuando aparezca:

1. Identifique los eventos con decisión: están marcados con **✓ Decidida**
   o **✕ Anulada** en el tablero.
2. Solicite a la funcionaria responsable que **anule** esas decisiones desde
   el detalle de cada evento (la anulación no borra el historial — ver el
   manual de consulta).
3. Vuelva a intentar **Purgar** o **Recargar**: sin decisiones sobre eventos
   de demostración, la operación funciona con normalidad.

Dos reglas que no cambian:

- **La purga solo borra datos de demostración**: los eventos reales
  (`es_simulado = FALSE`) y su registro de ingesta sobreviven siempre.
- **Los catálogos no se purgan**: las causas probables, las recomendaciones
  del catálogo y las personas son datos de referencia del producto — no se
  tocan en el ciclo de purga/recarga.

---

*Documento de la Fase 3: guardia de purga con decisiones registradas
(REC-04, Pitfall 2) — sin login en el piloto (ADR-0002).*
