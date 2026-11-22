# COVERAGE.md — Fase 02: Motor de priorización y tablero

Matriz de cobertura de integración de API externa (gate `api-coverage.verify-pre`).

## Contexto de la señal

El gate detectó la señal `api` en la fase (subsistema `api` de los planes). Esta fase
**no integra ninguna API externa viva**: todo el trabajo de API es la superficie interna
del producto — extender la API de consulta propia (DATA-02) con los endpoints del motor
de priorización. El único consumo externo sigue siendo la lectura del archivo JSON local
de la muestra CGM a través del proveedor simulado, sin cambios en esta fase (DATA-03 /
ADR 0003 — frontera `ProveedorEventos` intacta desde Fase 01).

## Matriz

| capability | decision | reason |
|---|---|---|
| GET /api/prioridades (nuevo, D-01/D-02) | INTEGRATE | API interna (DATA-02): cascada PRIOR-01 en backend con explicación auditable. Cubierta por `test_priorizacion.py` (25 pruebas) y guardia en `test_api.py`. |
| GET /api/periodos (nuevo, D-09) | INTEGRATE | API interna: meses con eventos en DESC para el selector. Cubierta por `test_periodos_devuelve_meses_con_datos_orden_descendente`. |
| GET /api/indicadores (nuevo, D-11/D-16) | INTEGRATE | API interna: 4 medidas + franja crítica con los MISMOS filtros de la lista. Cubierta por 5 pruebas de indicadores y coherencia lista↔indicadores. |
| API existente (/api/eventos, catálogos) | INTEGRATE | Sin cambios de contrato: guardia `test_eventos_contrato_cronologico_intacto_tras_motor_prioridades`; catálogos consumidos tal como existen. |
| Eventos nearness desde plataforma CGM (API viva) | OPT-OUT | Sin cambios vs Fase 01: la frontera `ProveedorEventos` no integra la API viva; fase propia con acceso autorizado (DATA-03, ADR 0003). |
| Clips de video (referencia video_url) | OPT-OUT | El frontend solo consume `video_url` validada por el modelo (T-02-07); archivos locales .ogv servidos por la propia app. Sin API de video externa. |

## Conclusión

Toda la superficie de API de esta fase es interna al producto (INTEGRATE, cubierta por
pruebas automatizadas) o una decisión OPT-OUT documentada con frontera preparada. Ninguna
API externa viva se integra en esta fase. Cobertura completa según la regla por defecto
(toda capacidad INTEGRATE u OPT-OUT con razón).
