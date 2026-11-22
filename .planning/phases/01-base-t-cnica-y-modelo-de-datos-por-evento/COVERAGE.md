# COVERAGE.md — Fase 01: Base técnica y modelo de datos por evento

Matriz de cobertura de integración de API externa (gate `api-coverage.verify-pre`).

## Contexto de la señal

El gate detectó la señal `consume api` en la fase. Esta fase **no integra ninguna API
externa viva**: el único consumo externo es la lectura de un archivo JSON local (muestra
de la Plataforma central CGM Cali, jun–ago 2026) a través del proveedor simulado, detrás
de la frontera `ProveedorEventos` (DATA-03 / ADR 0003 — fuente intercambiable).

## Matriz

| capability | decision | reason |
|---|---|---|
| Eventos nearness desde plataforma CGM (API viva) | OPT-OUT | Frontera ProveedorEventos definida; el proveedor activo es el simulado que lee el JSON local de la muestra CGM. La API viva se integra en su propia fase con acceso autorizado (DATA-03, ADR 0003). |
| API de consulta propia (/api/intersecciones, /api/actores, /api/eventos) | INTEGRATE | API interna del producto (DATA-02), no integración externa. Cubierta por backend/tests/test_api.py (catálogos 5×6, paginación estable, filtros). |
| Descarga de clips de demostración (Wikimedia/Wayback) | OPT-OUT | Script de una sola vez para poblar la demo con URLs públicas acreditadas; no es integración del producto ni del runtime. |

## Conclusión

Ninguna API externa se integra en esta fase: la decisión registrada es OPT-OUT con la
frontera preparada. Cobertura completa según la regla por defecto (toda capacidad
INTEGRATE u OPT-OUT con razón).
