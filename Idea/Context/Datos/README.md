# Datos de ejemplo CGM — extracción

**Fuente:** `20260820VyalizeJunAgo 1.xlsx` — ejemplo de lo que retornaría la **Plataforma central CGM Cali y analítica de tráfico** (ENRUTA).
**Extraído:** 2026-11-14 · **Cobertura:** 11 jun – 10 ago 2026 (2 periodos de ~1 mes + promedio).

## Archivos generados

| Archivo | Formato | Uso |
|---|---|---|
| `datos-cgm-jun-ago-2026.json` | JSON estructurado | Fuente completa: pesos de severidad, glosario del cálculo, ranking de peligrosidad y métricas por intersección/periodo/actor. Ideal como `ProveedorEventos` simulado de la app. |
| `datos-cgm-jun-ago-2026.csv` | CSV tidy (UTF-8 con BOM) | Formato largo: una fila por **intersección × periodo × actor** (60 filas). Para ingesta, análisis o carga a base de datos. |

## Estructura de los datos

**5 intersecciones piloto** (coinciden con las SAST del alcance):
Carrera 56 - Calle 9 · Calle 5 - Carrera 80 · Calle 9 - Carrera 50 · Calle 25 - Avenida 2N · Calle 6 - Carrera 29

**Por cada intersección y periodo** (11 jun–10 jul, 11 jul–10 ago, y promedio):

| Campo | Descripción |
|---|---|
| `volumen` | Cantidad de pasos del actor en el periodo |
| `velocidad_kmh` | Velocidad promedio del actor |
| `ttc_segundos` | Tiempo de Near Misses (TTC) promedio del actor — ver hallazgo #2 |
| `peso_relativo` | Severidad relativa del actor (Camión 2.2 · Bus 2 · Van 1.3 · Automóvil 1 · Motocicleta 0.8 · Bicicleta 0.25) |
| `total_near_misses` | Total de eventos near-miss del periodo en la intersección |

**Derivados del Excel** (en el JSON, fila del Automóvil): `VOLUMEN TOTAL`, `VELOCIDAD PONDERADA`, `PESO PONDERADO`, `FACTOR VELOCIDAD` (severidad vs. umbral 30 km/h, al cuadrado) e `ÍNDICE DE PELIGROSIDAD` (comparativo entre intersecciones).

## Hallazgos importantes para el proyecto

1. **⚠️ No hay peatones en este archivo.** Los 6 actores son vehículos (Automóvil, Motocicleta, Camión, Bicicleta, Bus, Van). El producto busca priorizar "peatón primero" — hay que confirmar con ENRUTA si el peatón se entrega como actor separado, dentro de otro indicador, o si esta muestra simplemente no lo incluye (se considera un error de la muestra/plataforma). **[2026-11-16: mientras tanto, el piloto prioriza motociclistas — la Motocicleta es el actor con menor TTC en las 5 intersecciones (2,3–2,7 s).]**
2. **⚠️ Son datos AGREGADOS, no eventos individuales.** Cada fila es un promedio por intersección × periodo × actor (TTC ~2–4 s), no un near-miss puntual con su PET y su video. El producto necesita **eventos individuales** (uno por casi-accidente, con fecha/hora, PET y video). Este Excel sirve como ejemplo de indicadores agregados y de formato de exportación, pero **no** como fuente del flujo evento→decisión. [Añadido a preguntas abiertas]
3. **TTC aquí = "Tiempo de Near Misses"** promedio por actor; el PET de los eventos individuales sería la versión fina de esta métrica.
4. El **índice de PELIGROSIDAD** del Excel combina volumen + severidad + velocidad — es la lógica de priorización que CGM ya calcula. Nuestra regla (actor prioritario → PET → recurrencia; motociclista en el piloto) es independiente y complementaria.
5. Datos de calidad: hay celdas TTC faltantes (Bicicleta en Calle 5 jul-ago, Calle 25 jun-jul y Calle 25 jul-ago — 3 en total; verificado 2026-11-16 contra el JSON, líneas 316, 583 y 634) y una TTC=0 (Calle 25, promedio Bicicleta) — el simulador debe tolerar faltantes.

## Script de extracción

`_extraer_cgm.py` (Python + openpyxl). Re-ejecutable si llega una versión nueva del Excel.

## Preguntas abiertas añadidas (sección 10 del alcance)

- ¿La plataforma entrega peatones como actor vial en sus near-misses? ¿Con volumen peatonal?
- ¿La plataforma puede entregar **eventos individuales** de near-miss (fecha/hora, PET por evento, referencia de video), o solo agregados como este Excel? ¿Por qué medio?
