---
phase: "03"
slug: "flujo-del-usuario-video-recomendaciones-y-decisi-n"
status: verified
# threats_open = count of OPEN threats at or above workflow.security_block_on severity (the blocking gate)
threats_open: 0
asvs_level: 1
created: "2026-11-23"
---

# Fase 03 — Seguridad

> Contrato de seguridad por fase: registro de amenazas, riesgos aceptados y bitácora de auditoría.
> Fuente del registro: `<threat_model>` de los 5 PLAN de la fase (03-01..03-05), verificado contra la implementación.

---

## Límites de confianza

| Límite | Descripción | Datos que cruzan |
|----------|-------------|------------------|
| Navegador → API | Cuerpo del POST de decisiones y query params (detalle, causas, personas, prioridades, memoria) no confiables | IDs, textos libres, estados, filtros |
| Ingesta → BD | Resolución de causa por nombre (get-or-create); purga/recarga que borra datos simulados | Filas de eventos, catálogos, decisiones |
| API → Navegador | Textos del catálogo, decisiones y detalle se renderizan en la interfaz institucional | Contenido HTML-renderizable |
| ORM/BD → DTO | Filas de decisión y catálogo salen hacia la interfaz | DTOs Pydantic |

---

## Registro de amenazas

| Threat ID | Categoría | Componente | Severidad | Disposición | Mitigación | Estado |
|-----------|----------|-----------|-----------|-------------|------------|--------|
| T-03-01 | Tampering | POST /api/eventos/{id}/decisiones sin autenticación | high | accept | ADR-0002 (brecha transitoria institucional; roles en Fase 5); validación Pydantic en toda la frontera, longitudes máximas, enum por `Literal`, catálogos de solo lectura | closed |
| T-03-02 | Tampering / Repudiation | Historial de decisiones (modificación o borrado) | high | mitigate | Router solo creación/lectura (sin PUT/PATCH/DELETE); append-only con `UniqueConstraint(evento_id, version)`; anular = INSERT "anulada" que hereda (C-1); pruebas negativas de inmutabilidad | closed |
| T-03-03 | Injection | Filtros de detalle, causas y personas | medium | mitigate | SQLAlchemy parametrizado (T-1-05) + `Literal` en rol — cero f-strings en SQL (verificado por grep en `backend/app/**`) | closed |
| T-03-04 | Information Disclosure | GET /api/eventos/{id} expone detalle completo | low | accept | Datos del piloto de demostración sin datos personales; Ley 1581 se cierra en Fase 5 (ROLE-03, ADR-0002) | closed |
| T-03-05 | DoS / Race | Purga concurrente con registro de decisiones | low | mitigate | Guardia `_guardar_decisiones()` ANTES del borrado + cerradura compartida `cerradura_ingesta` en `registrar_decision`/`purgar`/`recargar`; fallo ruidoso 409, nunca borrado parcial | closed |
| T-03-06 | XSS | Textos libres y campos del catálogo renderizados | medium | mitigate | React escapa los text nodes — cero `dangerouslySetInnerHTML` (grep en `frontend/src`); longitudes máximas forzadas en el servidor (`Field max_length` en `DecisionNuevaDTO`) | closed |
| T-03-07 | Repudiation | Doble envío del formulario crea versiones espurias | low | mitigate | Botón "Registrar decisión" `disabled={enviando}` durante envío y ventana de confirmación + regreso automático (D-05); el backend defiende con constraint (409) | closed |
| T-03-08 | Information Disclosure | Memoria de decisiones visible sin autenticación | medium | accept | Misma brecha transitoria de ADR-0002 (roles en Fase 5); datos de demostración sin datos personales; Ley 1581 en Fase 5 | closed |
| T-03-09 | Injection | Filtros de prioridades (solo_sin_decision y existentes) | medium | mitigate | Query params validados por Pydantic + SQLAlchemy parametrizado (T-1-05) — cero f-strings en SQL | closed |
| T-03-SC | Tampering | Instalación de paquetes pip/npm | high | mitigate | Cero paquetes nuevos en la fase — `pyproject.toml` y `package.json` contienen solo dependencias fijadas en Fases 1–2 (auditado) | closed |

*Estado: open · closed · open — below high threshold (non-blocking)*
*Severidad: critical > high > medium > low — solo amenazas abiertas en o por encima de `workflow.security_block_on` (high) cuentan para `threats_open`*
*Disposición: mitigate (implementación requerida) · accept (riesgo documentado) · transfer (tercero)*

**Nota de auditoría (T-03-06):** la capa declarada en el plan de "longitudes máximas también en el cliente" no se implementó en el frontend. El vector XSS permanece cerrado: React escapa los text nodes (cero `dangerouslySetInnerHTML`) y toda longitud máxima se fuerza en la frontera del servidor (Pydantic `Field max_length` → 422), de modo que ningún texto sobredimensionado puede almacenarse ni renderizarse. La capa de cliente era defensa en profundidad redundante — considerar para el endurecimiento de Fase 5.

---

## Riesgos aceptados

| Risk ID | Threat Ref | Racional | Aceptado por | Fecha |
|---------|------------|----------|--------------|-------|
| R-03-01 | T-03-01 | Brecha transitoria sin autenticación en el piloto — aceptada institucionalmente por ADR-0002 (ejecución local, 127.0.0.1, sin exposición de red; cierre verificable en Fase 5 con ROLE-01..03) | Melissa (Secretaría) + ENRUTA — ADR-0002 | 2026-11-17 |
| R-03-02 | T-03-04 | Detalle del evento visible sin login — datos de demostración sin datos personales; Ley 1581 de 2012 se cierra en Fase 5 (ROLE-03) | Melissa (Secretaría) + ENRUTA — ADR-0002 | 2026-11-17 |
| R-03-03 | T-03-08 | Memoria de decisiones visible sin login — mismos términos de ADR-0002 | Melissa (Secretaría) + ENRUTA — ADR-0002 | 2026-11-17 |

*Los riesgos aceptados no resurgen en futuras corridas de auditoría.*

---

## Bitácora de auditoría de seguridad

| Audit Date | Threats Total | Closed | Open | Run By |
|------------|---------------|--------|------|--------|
| 2026-11-23 | 10 | 10 | 0 | gsd-secure-phase (orchestrator, L1 grep-depth — cortocircuito: threats_open 0, registro planificado, ASVS 1) |

---

## Sign-Off

- [x] Todas las amenazas tienen disposición (mitigate / accept / transfer)
- [x] Riesgos aceptados documentados en el log de riesgos aceptados
- [x] `threats_open: 0` confirmado
- [x] `status: verified` fijado en el frontmatter

**Approval:** verified 2026-11-23
