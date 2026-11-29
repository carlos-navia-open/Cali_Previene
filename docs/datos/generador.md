# Guía del generador de eventos simulados

Cómo funciona, cómo está calibrado y cómo se verifica el simulador de
casi-accidentes de Cali Previene. Esta guía hace defendible la calibración
ante la tesis (D-26) y acompaña a las pruebas en
`backend/tests/test_calibracion.py`.

## De dónde salen los datos

La fuente del proveedor simulado es **el único archivo JSON de ejemplo de la
Plataforma central CGM Cali y analítica de tráfico**:
`Idea/Context/Datos/datos-cgm-jun-ago-2026.json` (extraído del Excel
`20260820VyalizeJunAgo 1.xlsx` por `Idea/Context/Datos/_extraer_cgm.py`).

Su estructura es una celda por **intersección × periodo × actor**:

| Campo | Descripción |
|---|---|
| `interseccion` | Una de las 5 SAST piloto |
| `periodo` | Dos ventanas reales (11 jun–10 jul y 11 jul–10 ago de 2026) + un periodo "Promedio del periodo" (`es_promedio: true`) |
| `actor` | Uno de los 6 actores viales (Automóvil, Motocicleta, Camión, Bicicleta, Bus, Van) |
| `volumen` | Cantidad de pasos del actor en el periodo |
| `velocidad_kmh` | Velocidad promedio del actor |
| `ttc_segundos` | "Tiempo de Near Misses" promedio del actor (puede ser `null`) |
| `peso_relativo` | Severidad relativa del actor (Camión 2.2 · Bus 2 · Van 1.3 · Automóvil 1 · Motocicleta 0.8 · Bicicleta 0.25) |
| `total_near_misses` | Total de eventos near-miss del periodo en la intersección |

> ⚠ Son datos **agregados** (promedios), no eventos individuales. El producto
> necesita eventos individuales (uno por casi-accidente, con PET y video): el
> generador los expande de forma **calibrada**, no inventada.

## Los pasos del generador y sus constantes

Código: `backend/app/services/generador.py` (`GeneradorCalibrado`). Solo
librería estándar de Python (`random`, `math`, `datetime`) — sin numpy (D-02).
Toda la aleatoriedad pasa por una instancia `random.Random(semilla)` con
semilla por defecto 2026: **misma semilla, mismos eventos** (reproducibilidad
para la tesis).

### 1. Reparto de eventos ENTRE intersecciones — proporcional a total_near_misses

```
peso_i = total_near_misses_i / promedio(total_near_misses)
eventos_i = EVENTOS_POR_INTERSECCION_MES × n_unidades × peso_i
```

- `EVENTOS_POR_INTERSECCION_MES = 600` **calibra el promedio** de eventos por
  intersección y mes — NO es una tasa fija idéntica para todas (Supuesto A1).
- Consecuencia de diseño (hallazgo HIGH de revisión): la intersección con peor
  índice de peligrosidad derivado (**Calle 25 - Avenida 2N**, tnm 151.917 de
  365.816 totales) es la que más eventos genera y la que más críticos produce
  — coherente con el ranking CGM (D-06) y realista para el tablero de Fase 2.
- **Por qué una muestra y no el volumen total:** replicar los ~365 mil
  near-misses del ejemplo escalados a 9 meses produciría ~1,5 M de eventos —
  inviable para una demo SQLite. La calibración se hace por **promedios y
  proporciones**, no por conteos absolutos (Pitfall 5).

### 2. Reparto de eventos POR ACTOR — proporcional al volumen

Dentro de cada intersección × periodo patrón, los eventos se reparten entre
los actores **proporcionalmente a su `volumen`** (D-04): la mezcla vehicular
generada replica la mezcla real (Automóvil ~63% y Motocicleta ~31% del
volumen en Calle 25). El reparto usa el método de restos mayores para que la
suma cierre exacta en el total del periodo.

- **Celdas con TTC null:** no generan eventos (no hay con qué calibrar su
  PET) y las participaciones se renormalizan entre los actores elegibles.
  El JSON trae exactamente **3 celdas null**: Bicicleta en Calle 5 (jul–ago),
  Calle 25 (jun–jul) y Calle 25 (jul–ago) — `JSON:316, 583, 634`.

### 3. PET ~ lognormal con media = TTC del actor

El PET de cada evento se muestrea de una **distribución lognormal** cuya
media es el `ttc_segundos` del actor en ese periodo (D-04):

```
mu_ln = ln(media_ttc) − sigma²/2        con sigma = 0.6
PET = max(0.05, lognormvariate(mu_ln, 0.6))
```

- **Por qué lognormal:** el PET es no negativo y con cola derecha; es la
  elección estándar para tiempos entre eventos (Supuesto A5).
- **sigma = 0.6** produce una fracción razonable de eventos críticos
  (PET < 1 s) coherente con TTC de 2,1–3,9 s: con sigma menor los críticos
  desaparecen; con sigma mayor la cola domina la media.
- **Clamp mínimo de 0,05 s:** un PET de 0 es físicamente imposible (Pitfall 4).

### 4. Horas pico — mezcla de 3 gaussianas discretas

La hora del día se muestrea de una mezcla de tres gaussianas con pesos
**35/25/40** (D-05): mañana (centro 8 h), mediodía (13 h) y tarde (18 h),
con desviación de 1 h; minuto y segundo uniformes. La franja 17–19 concentra
la mayor cantidad de eventos y las franjas pico superan a las horas valle
(lo verifica el Test 4 de calibración).

### 5. Coherencia con el ranking de peligrosidad — derivado, no copiado

El campo `ranking_peligrosidad_intersecciones` del JSON viene **vacío**
(Supuesto A4), así que el índice de peligrosidad se **deriva** con las
fórmulas del glosario CGM:

```
FACTOR_VELOCIDAD = (velocidad_ponderada / 30)²      — energía ∝ v²
ÍNDICE = total_near_misses × peso_ponderado × FACTOR_VELOCIDAD
```

Con la muestra proporcional a `total_near_misses` (paso 1), el orden derivado
coincide con el orden por eventos críticos generados — lo verifica el Test 3
(coherencia top-1: Calle 25 - Avenida 2N en ambos).

### 6. Expansión feb–oct 2026

Los meses completos fuera de las dos ventanas reales del JSON (feb, mar, abr,
may, sep y oct de 2026) repiten el patrón P1/P2 **alternado** (feb=P1, mar=P2,
abr=P1, may=P2, sep=P1, oct=P2) con **ruido ±10%** en el número de eventos
del mes (D-07). La mezcla de actores del patrón se conserva (el ruido escala
el volumen del mes, no la mezcla) para no romper la calibración por
proporciones. Los días de borde (1–10 jun y 11–31 ago) se omiten —
simplificación documentada. Solo las 5 intersecciones SAST: nunca se crean
intersecciones nuevas.

### 7. Causa probable sugerida — regla demostrativa (D-11)

Cada evento generado trae su **causa probable** (`causa_probable`, por
nombre) resuelta con la regla demostrativa `causa_para(actor, hora)` de
`services/generador.py`:

| Condición | Causa asignada |
|---|---|
| Actor principal = Motocicleta | Prioridad de vía |
| Franja de la hora = noche | Iluminación |
| Resto | Velocidad |

- **Regla demostrativa:** se calibrará con la plataforma CGM cuando lleguen
  datos reales (DATA-03) — no es un algoritmo validado, es la semilla de la
  demo con los nombres aprobados por la usuaria (D-12).
- **Mapeo hora→franja:** la regla NO define sus propias fronteras: llama a la
  función pura `franja_de_hora` de `services/priorizacion.py`, que clasifica
  con las MISMAS fronteras de `FRANJAS` del contrato del tablero — mañana
  6–12 h, tarde 12–18 h, noche 18–6 h (cruza medianoche).
- **Nombres de causa:** salen SIEMPRE de las constantes con nombre de
  `services/seed_catalogos.py` (`CAUSAS_SEMILLA` y `CAUSE_*`) — jamás strings
  literales duplicados; la coherencia regla↔seed está probada
  (`test_regla_del_generador_solo_asigna_causas_del_seed`).
- **Persistencia:** la ingesta resuelve el nombre con get-or-create contra
  `CausaProbable` (patrón de intersecciones/actores) y guarda la FK
  `evento_nearness.causa_probable_id` — el catálogo sembrado no se duplica.

### 8. Efecto de intervención simulado (intersección demo) — DATOS SIMULADOS

Ajuste 3 (2026-11-26). **Supuesto simulado, rotulado como tal** (restricción
"Datos controlados" de PROJECT.md): modela el efecto esperado de una
intervención para que el comparativo del pitch cuente la historia deseada
(D-19/D-20) — **menos eventos críticos y PET mínimo que sube**.

| Constante (`services/generador.py`) | Valor | Efecto |
|---|---|---|
| `EFECTO_INTERVENCION_REDUCCION_EVENTOS` | **0.35** | ≈ −35 % de eventos en la ventana después |
| `EFECTO_INTERVENCION_FACTOR_PET` | **2.0** | PET medio ×≈ 2 (más alejado de la colisión) |

**Alcance exacto:** SOLO la intersección demo (`INTERSECCION_DEMO` =
Carrera 56 - Calle 9, la que tiene clips reales) y SOLO dentro de la ventana
después del comparativo demo **[15-ago, 12-sep de 2026)** —
`[FECHA_REAL_DEMO, FECHA_REAL_DEMO + 28 días)`. El descarte de cada evento
consume el sorteo del mismo `rng`: misma semilla, mismos eventos
(reproducibilidad intacta).

**Por qué está acotado a la ventana (y no a todo evento posterior a la fecha
real):** extender el efecto a sep+oct desvía la media PET de Automóvil un
~4,9 % — por encima de la tolerancia del 3,0 % del Test 1 de calibración —
mientras el acote a la ventana la deja en ≈1 %. Y el comparativo solo lee las
dos ventanas de 4 semanas: un efecto fuera de la ventana sería invisible en
la UI. El acote protege la calibración base que verifican los Tests 1 y 5.

**Verificación:** `test_efecto_intervencion_simulado_solo_en_ventana_despues_de_la_demo`
en `backend/tests/test_calibracion.py` — media PET después ≥ 1,5× la antes en
la demo, menos críticos después, y el efecto NO alcanza a Calle 25 - Avenida 2N.

## Supuestos nuevos — peatón y efecto de intervención (2026-11-26)

Tras el acceso a la **Plataforma central CGM Cali y analítica de tráfico**
(25-nov-2026) y la comparación contra Cali Previene se acordaron dos bloques
de supuestos nuevos. **Todos son datos simulados rotulados como tales**
(restricción "Datos controlados" de PROJECT.md); el registro formal de las
decisiones está en
`.planning/decisions/2026-11-26-ajustes-comparacion-plataforma-real.md` y el
detalle en `docs/ajustes-comparacion-plataforma-real-2026-11-26.md`.
Esta sección solo documenta los supuestos: se implementan en los ítems
rápidos 261126-h12 (peatón) y 261126-h14 (efecto de intervención) — aquí no
se toca código.

### Supuestos del peatón (Ajuste 1)

| Supuesto | Valor | Sustento |
|---|---|---|
| PET medio peatón, Calle 25 - Av. 2N | **0,59 s** | Evidencia real de la plataforma (semana 19–25 nov) |
| PET medio peatón, demás intersecciones | **0,90 s** | Supuesto documentado mientras llegan más datos |
| Volumen peatón | **≈ 8 %** del volumen vehicular de la intersección | Supuesto documentado |
| Peso de severidad | **0,8** — "actor vulnerable sin carrocería" [POR CONFIRMAR] | Parámetro por confirmar |

Por cada intersección y periodo se genera una fila sintética de peatón sin
editar el JSON original (que documenta la extracción jun–ago sin peatones).

### Supuesto del efecto de intervención simulado (Ajuste 3)

A partir de la fecha real de intervención en la intersección intervenida del
escenario demo (Carrera 56 - Calle 9, ejecución del 15-ago-2026), la ventana
"después" se genera con:

- **≈ −35 % de eventos** respecto del patrón del periodo.
- **PET medio ×≈ 2** (más alejado de la colisión).

Calibrado para la historia esperada del demo: el evento más peligroso pasa de
**0,74 s** (antes) a **1,8 s** (después). Queda documentado como supuesto
nuevo con marca de datos simulados; el % de disminución de eventos críticos
que lo consume se calcula en el backend.

## Cómo se verifica la calibración

```powershell
uv run --directory backend pytest tests/test_calibracion.py -q
```

Las 8 pruebas y sus tolerancias **n-aware**:

| Test | Verifica | Tolerancia |
|---|---|---|
| 1. Media PET por actor | vs promedio ponderado Σ(n_celda × ttc_celda)/Σ(n_celda) sobre celdas con TTC no nulo | `max(0.03, 3·σ/√n_actor)` |
| 2. Proporción por actor | vs share de volumen **elegible** por ventana real | `max(0.02, 3·√(p(1−p)/n))` |
| 3. Coherencia top-1 | peor índice derivado = más críticos (PET < 1 s) | exacta |
| 4. Franjas pico | 17–19 domina; picos > valle | exacta |
| 5. Expansión feb–oct | medias PET conservadas; sin intersecciones nuevas | `max(0.05, 3·σ/√n)` |
| 6. Estructural | PET ≥ 0,05 s; promedio no genera eventos; celdas null se omiten | exacta |
| 7. Reproducibilidad | misma semilla → mismos eventos | exacta |
| A1 (sanity) | ~600 eventos por intersección-mes en promedio | ±30% |

**Por qué las tolerancias son n-aware (y no se "arreglan" ajustando
constantes):** el ruido muestral de los actores raros — Van ≈ 0,2–0,6% del
volumen, con decenas de eventos en la muestra — no desaparece cambiando sigma
ni los pesos de las franjas; se describe con el error estándar de la media
(`3·σ/√n`, tres desviaciones estándar ≈ 99,7% de confianza). Las tolerancias
se auto-ajustan al tamaño muestral de cada actor. La banda de proporciones
usa el mismo criterio con `3·SE` binomial. Test 5 abre su piso a 0,05 para
absorber el ruido ±10% de los conteos por unidad de expansión, que inclina la
mezcla P1/P2 efectiva más allá del puro error muestral.

## Conmutación de fuente y el todo-o-nada

- El conmutador es la variable de entorno **`FUENTE_EVENTOS`** (por defecto
  `simulado`), leída por `backend/app/config.py` y resuelta por
  `backend/app/providers/factory.py` (D-12/DATA-03). Cuando llegue la API
  real de la plataforma CGM, se registra en la factory y se cambia el valor —
  la interfaz y la API no cambian.
- La ingesta es **todo-o-nada** (D-11): al llegar datos reales, `purgar` borra
  SOLO lo simulado — los eventos con `es_simulado = TRUE` y las filas de la
  fuente simulada en el registro de ingesta y en los agregados (WR-02); los
  datos reales sobreviven — lo verifican tests que siembran un evento con
  `es_simulado = FALSE` y un registro/agregado con fuente real.
- Verificación de ingesta: `uv run --directory backend pytest tests/test_ingesta.py -q`.
