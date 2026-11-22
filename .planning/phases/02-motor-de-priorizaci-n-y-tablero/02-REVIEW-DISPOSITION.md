# 02-REVIEW-DISPOSITION.md — Disposición de hallazgos del code review de cierre de Fase 2

> Generado por `code_review_gate` (execute:post) tras el review estándar sobre el working tree.
> Advisory — nunca bloquea. Un hallazgo `open` queda registrado para triage; `fixed`/`skipped` se reconcilian con 02-REVIEW-FIX.md si existiera.

| Finding | Severidad | Archivo | Resumen | Disposición | Razón |
|---------|-----------|---------|---------|-------------|-------|
| WR-01 | warning | docs/manuales/consulta.md:79-81 | Manual ejemplifica la mini-frase en el formato largo pre-G-02-16, contradice el criterio corto que sirve el backend | open | — |
| WR-02 | warning | frontend/src/pages/Tablero.tsx:115-137,280 | "Reintentar" no repara catálogos; fallo de catálogos deja el tablero consultando sin mes (contradice D-09) y no reparable desde la UI | open | — |
| IN-01 | info | backend/app/main.py:73 | Import de HTTPException dentro del handler del catch-all (cada 404); subir al módulo | open | — |
| IN-02 | info | backend/app/services/priorizacion.py:196,415 | Regla de prioridad duplicada (CASE SQL vs comparación en _dto); riesgo de divergencia orden↔bandera | open | — |
| IN-03 | info | frontend/src/pages/Tablero.tsx:305, IndicadoresMes.tsx:43 | Literal "Cargando eventos…" duplicado; centralizar como constante | open | — |

**Totales:** 5 hallazgos — 0 críticos, 2 warnings, 3 infos. Todos quedan `open` (pendientes de triage del usuario).

Nota: los Warnings son de baja escala operativa (coherencia documental y un estado degradado de reintento en un caso de fallo de catálogos); ninguno bloquea la verificación de fase — la puerta es advisory por diseño.
