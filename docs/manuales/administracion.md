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

## Escenario demo (Fase 4)

**Cada carga o recarga siembra automáticamente un escenario de
demostración** (además de los eventos generados), para que la historia
completa del producto se vea desde el primer día — todo marcado como
**datos simulados**:

- **Una intervención ya ejecutada** en la intersección "Carrera 56 -
  Calle 9", con fecha real **15 de agosto de 2026** (las dos ventanas de 4
  semanas del comparativo quedan dentro del rango de datos feb–oct 2026 y
  nacen completas), foto de evidencia marcada como demostración, nota del
  ejecutor y próxima revisión sugerida a 28 días. El caso queda en
  **Seguimiento** y su comparativo antes/después muestra mejora visible:
  menos eventos críticos y PET mínimo que sube en la ventana después.
- **Un caso vencido**: una decisión con fecha objetivo pasada y sin
  ejecución registrada — aparece con el resaltado de vencidos en la lista
  de seguimiento (pestañas, grupo de urgencia y fila vencida del diseño).

Reglas operativas del escenario demo:

- **La recarga NO duplica el escenario**: el sembrado es idempotente — si la
  ejecución demo ya existe (se reconoce por su nota fija), recargar deja los
  mismos conteos de ejecuciones y evidencias.
- **La purga queda bloqueada (409) mientras existan las decisiones del
  escenario demo**: es la misma guardia que protege toda decisión
  registrada — por diseño (protege la memoria de decisión, REC-04). Para
  purgar, gestione primero esas decisiones como se explica arriba.
- **Reset completo** (también aplica cuando cambie el esquema de la base de
  datos — p. ej. la columna congelada `banda` de Fase 4: `create_all` no
  añade columnas a tablas existentes):
  1. Detener la aplicación.
  2. Borrar el archivo `backend/data/cali_previene.db`.
  3. Volver a iniciar y pulsar **Cargar datos de demostración**: la base se
     recrea con el esquema vigente, los catálogos semilla, los eventos y el
     escenario demo completos.

---

*Documento actualizado en la Fase 4: escenario demo (D-19/D-20), guardia de
purga con decisiones demo (Pitfall 6) y reset completo con la columna
congelada `banda` (Pitfall 1) — sin login en el piloto (ADR-0002).*
