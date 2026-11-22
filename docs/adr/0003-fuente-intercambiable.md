# ADR 0003: Fuente de eventos intercambiable (ProveedorEventos)

- **Estado:** Aceptada
- **Fecha:** 2026-11-17
- **Decisores:** agentes de IA (a discreción del agente, D-12)
- **Requisitos:** DATA-03

## Contexto

Hoy la fuente de eventos es el JSON de ejemplo de la plataforma CGM
(agregados calibrados por el generador). Cuando la plataforma entregue acceso
autorizado, la fuente será su API de eventos individuales. El producto exige
que **cambiar de fuente no exija cambios de interfaz** (DATA-03) y que los
datos simulados estén marcados (`es_simulado`) para no presentar cifras no
autorizadas como reales.

## Decisión

- **Frontera única de ingesta:** la clase abstracta `ProveedorEventos`
  (`backend/app/providers/base.py`) define el contrato: `nombre()`,
  `cargar_intersecciones()`, `cargar_actores()`, `cargar_agregados()`,
  `cargar_eventos()`. Todo lo que entra a la BD pasa por ahí; ningún router
  ni script toca la fuente directamente.
- **Conmutador por configuración:** la variable **`FUENTE_EVENTOS`**
  (`backend/app/config.py`, pydantic-settings con `.env`) decide qué
  implementación instancia `get_proveedor()` (`backend/app/providers/factory.py`).
  Valor actual: `simulado`.
- **Marcación en BD y API:** cada evento lleva `es_simulado` (NOT NULL,
  default TRUE) expuesto por la API; la purga todo-o-nada borra solo filas
  simuladas (D-09/D-11).

## Consecuencias

- ✅ El conector real (API CGM) implementa la misma interfaz sin tocar front
  ni routers de consulta.
- ✅ Los datos simulados son auditables: siempre llevan fuente y marcación.
- ⚠ El contrato devuelve listas completas en memoria — para la fuente real
  con volúmenes mayores, la implementación podrá paginar internamente sin
  cambiar la interfaz (o evolucionará a un generador/iterador).
- ⚠ El generador calibrado es un detalle interno del proveedor simulado: no
  debe usarse para producir "datos reales".
