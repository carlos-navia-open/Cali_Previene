---
phase: 1
reviewers: [copilot-glm]
reviewed_at: 2026-11-16
plans_reviewed: [01-01-PLAN.md, 01-02-PLAN.md, 01-03-PLAN.md, 01-04-PLAN.md]
models:
  copilot-glm: "GLM-5.3 Flash (Fuerte Code y General)"
model_sources:
  copilot-glm: "self-reported"
notes: >
  Revisión ejecutada por el propio agente Copilot a solicitud del usuario
  ("realiza la revisión tú") — no se invocaron CLIs externos. Es una revisión de un solo
  revisor: no hay convergencia cross-AI real. Hallazgos verificados contra las fuentes del
  repo (JSON CGM, Datos/README.md, REQUIREMENTS.md, ROADMAP.md) con citas archivo:línea.
---

# Cross-AI Plan Review — Phase 1

## Plan-Revision Conflicts

<!-- (sin entradas) -->

## Copilot (GLM-5.3 Flash) Review

Revisión source-grounded de los 4 planes de la Fase 1. Verifiqué los hechos de datos contra `Idea/Context/Datos/datos-cgm-jun-ago-2026.json` y `Idea/Context/Datos/README.md`, la cobertura de requisitos contra `.planning/REQUIREMENTS.md` y los criterios de éxito de la fase contra `.planning/ROADMAP.md` (§Phase 1). Los hallazgos estadísticos incluyen el cálculo explícito porque sostienen el hallazgo más importante de esta revisión (H-1).

**Veredicto global:** los planes son ejecutables y están bien trazados a las decisiones (D-01..D-27) y a DATA-01..03. Los 3 hallazgos HIGH/MEDIUM-alto son corregibles con ajustes puntuales a los planes **antes de ejecutar** — ninguno cuestiona la arquitectura.

## 01-01

### Summary
Walking skeleton sólido: ruta viva única (/admin → ingesta → SQLite → estado), frontera `ProveedorEventos` como única puerta de fuente, marcación `es_simulado` end-to-end y servicio del SPA desde FastAPI con catch-all que excluye `/api` y `/media` (Pitfall 6 cubierto). El alcance del Task 1 es grande (~36 archivos) pero coherente con el propósito tracer.

### Strengths
- El contrato del proveedor con DTOs Pydantic y factory por `FUENTE_EVENTOS` deja DATA-03/D-12 bien cerrados desde el primer plan.
- `must_haves` y `done` verifican cada capa por separado (proveedor, generador, ingesta, estado, health, build) — buena trazabilidad del tracer.
- Threat model honesto: T-1-04 (admin sin auth) marcado `accept` con cierre explícito en Fase 5 y ADR 0002 — nunca silencioso.
- Petfall coverage explícito en el texto de la tarea (check_same_thread, lifespan, es_promedio, PET>0, catch-all).

### Concerns
- **[HIGH] La prueba del conftest puede quedar con una BD vacía por el `create_all` del lifespan.** El plan define conftest con "SQLite temporal en tmp_path + override de get_session + TestClient" (01-01-PLAN.md, Task 1, Pruebas tracer), pero `lifespan` ejecuta `Base.metadata.create_all(engine)` contra el engine **module-level** de `app/db.py` (patrón de 01-RESEARCH.md "Sesión por request y create_all en lifespan"). Con el override solo de `get_session`, el `TestClient(app)` dispara el lifespan contra la BD real y la BD temporal queda **sin tablas** → el test del tracer falla o escribe en `backend/data/`. El conftest debe además (a) ejecutar `create_all` sobre el engine de prueba, o (b) parchear `engine`/`SessionLocal` del módulo (monkeypatch) antes de crear el `TestClient`. Vale la pena explicitarlo en el plan para no quemar un ciclo de depuración en ejecución.
- **[MEDIUM] SQLite no crea el directorio padre de la BD.** `database_url = "sqlite:///./data/cali_previene.db"` con `backend/data/` en `.gitignore` significa que en un clon fresco el directorio `data/` no existe y `create_engine`/primera conexión falla con `unable to open database file`. El plan debe crear el directorio en el arranque (`Path("data").mkdir(parents=True, exist_ok=True)` en `db.py`/lifespan). Mismo detalle para `static/clips/` si se monta `StaticFiles` antes de descargar clips.
- **[MEDIUM] `StaticFiles(directory="frontend/dist")` revienta el arranque si `dist` no existe.** En desarrollo (antes del primer `npm run build`) el mount con `check_dir=True` (default) lanza `RuntimeError` al importar `main.py` — y los tests de pytest importan la app. El catch-all del SPA debe montarse condicionalmente (`if Path("frontend/dist").exists()`, o `check_dir=False`). No está en la lista de Pitfalls del RESEARCH (sería el Pitfall 9).
- **[LOW] Ruta del JSON CGM relativa al CWD es frágil.** "lee el JSON CGM con rutas relativas al proyecto" — desde `backend/` la ruta relativa es `../Idea/Context/Datos/...` y cambia si el CWD no es `backend/`. El estilo de `_extraer_cgm.py` usa `Path(__file__).parent` — especificar que el proveedor resuelve la ruta del JSON desde `Path(__file__)` hacia la raíz del repo, no desde el CWD.
- **[LOW] Task 1 concentra ~36 archivos con `confidence: low`.** Es aceptable para un skeleton, pero cualquier desviación a mitad de tarea es costosa; el `done` por capas mitiga.

### Suggestions
- Añadir al plan una línea explícita en el conftest: "create_all sobre el engine de prueba + override de get_session".
- Añadir creación de directorios (`data/`, `static/clips/`) al arranque y mount condicional de `frontend/dist` en el texto de Task 1.
- Definir el slug determinista de `video_url` (ej. "Carrera 56 - Calle 9" → `carrera56-calle9`) como función pura con test, para que el mapeo del script de clips (01-04) coincida exactamente.

### Risk Assessment
**MEDIUM** — arquitectura correcta; los tres primeros hallazgos son trampas de primera ejecución (BD/arranque) con fixes de pocas líneas si se dejan explícitos en el plan.

## 01-02

### Summary
El plan cierra DATA-01..03 del backend con la pieza más difícil de la fase: la calibración demostrable. La estructura TDD (7 tests de calibración, ciclo de ingesta todo-o-nada, API paginada) es correcta, pero **las tolerancias de los tests 1 y 2 son matemáticamente inalcanzables para los actores de bajo volumen con la muestra elegida**, y el test 3 (ranking) tiene una ambigüedad de diseño que puede hacerlo fallar estructuralmente. Estos puntos deben resolverse en el plan antes de ejecutar.

### Strengths
- Calibrar por promedios/proporciones y no por conteos absolutos (Pitfall 5) es la decisión correcta y queda documentada (Supuesto A1).
- Purga que solo borra `es_simulado=TRUE` con test de supervivencia de filas reales (T-1-06) — semántica todo-o-nada defendible (D-11).
- CLI y API llaman al MISMO servicio (D-13) — evita divergencia de comportamiento.
- Tests de API con filtros, paginación estable y `es_simulado` en cada fila — DATA-02/03 bien amarrados.

### Concerns
- **[HIGH] Tolerancias de calibración inalcanzables para actores de bajo volumen (Test 1 y Test 2).** Con `EVENTOS_POR_INTERSECCION_MES ≈ 600` → ~27.000 eventos totales (5 intersecciones × 9 meses). El reparto proporcional al volumen deja a **Van** con participación ~0,21%–0,6% por celda [VERIFIED: datos-cgm-jun-ago-2026.json:96-100 — Van 1.909 de 905.183 pasos en Carrera 56 P1] → ~55–160 eventos de Van en todo el dataset. Para una lognormal con σ≈0,6, el error estándar relativo de la media es σ/√n ≈ 0,6/√100 = **6% ≫ tolerancia rel=0,03 del Test 1** (para cumplir 3% se necesitarían n ≥ (0,6/0,03)² = 400 eventos del actor). Peor aún el Test 2: "proporción de eventos por actor coincide con la proporción de volumen por intersección×periodo (±2%)" — por celda, Van recibe ~1–4 eventos de 600; verificar una proporción de 0,2% con n≈2 es imposible. El ciclo TDD ("ajustar constantes hasta verde") no puede arreglar ruido muestral: o se rompe la proporcionalidad, o se ajusta la tolerancia. Opciones a elegir en el plan: (a) tolerancia por actor = max(3%, 3·σ/√n_actor) documentada; (b) excluir del test fino a actores con n < 400 y verificarlos con banda ancha; (c) cuota mínima estratificada por actor (rompe el ±2%, hay que documentarlo). Recomendaría (a).
- **[HIGH] Test 3 (coherencia de ranking) falla estructuralmente si la muestra es tasa fija por intersección.** El índice de peligrosidad derivado (glosario CGM: volumen + severidad + velocidad) rankea primera a **Calle 25 - Avenida 2N** por sus totales de near-misses (95.472 y 56.445 [VERIFIED: datos-cgm-jun-ago-2026.json:556,607] — 2–9× las demás). Pero con `EVENTOS_POR_INTERSECCION_MES` **fijo por intersección**, el conteo de críticos (PET < 1 s) por intersección depende solo de la mezcla de TTC, no del volumen: Calle 6 tiene los TTC de Motocicleta más bajos (2,309/2,302 s [VERIFIED: JSON:740-750,791-801]) → mayor tasa de críticos, mientras Calle 25 tiene TTC 2,656/2,562. Con muestreo plano, el orden por críticos sigue a los TTC y el orden derivado sigue al volumen → **los dos órdenes divergen y el test 3 no puede pasar** sin "ajustar" los datos. La ambigüedad de "muestra proporcional" (¿proporcional a `total_near_misses` o tasa fija de 600?) debe resolverse: si el conteo de eventos por intersección se escala proporcionalmente a `total_near_misses`, ambos órdenes convergen y el test 3 es coherente; si es tasa fija, el test 3 debe reformularse (ej. comparar la **tasa** de críticos contra la esperada por TTC, o solo el top-1 con muestreo proporcional).
- **[MEDIUM] El valor esperado del Test 1 está mal definido.** "la media de pet_segundos coincide con el ttc_segundos del actor" — no existe UN ttc por actor: hay 10 celdas reales (5 intersecciones × 2 periodos) con TTC distintos por celda y 3 celdas con TTC null [VERIFIED: JSON:316,583,634]. El esperado correcto es el **promedio ponderado por eventos asignados**: Σ(n_celda × ttc_celda)/Σ(n_celda) sobre celdas con TTC no nulo. El test debe computarlo de los agregados, no comparar contra un número único.
- **[MEDIUM] Test 6 enumera los faltantes de forma incompleta.** Dice "las celdas TTC faltantes (Bicicleta en Calle 5 jul-ago y Calle 25 jun-jul)", pero el JSON tiene **3** celdas null: Calle 5 P2, Calle 25 P1 **y Calle 25 P2** [VERIFIED: JSON:316,583,634] (el `Datos/README.md` hallazgo 5 solo nombra dos). Hacer el test estructural ("cualquier celda con TTC null se omite sin error y no genera eventos"), no enumerativo, para que no se rompa con el próximo Excel.
- **[LOW] Colisión de nombres `app/ingesta.py` (CLI) vs `app/services/ingesta.py` (servicio).** Funciona, pero confunde; `app/cli_ingesta.py` sería más claro.
- **[LOW] Código de estado de `POST /api/admin/ingesta/recargar` sin especificar** (¿200 o 201?) — el Test 4 de 01-03 no lo verifica, pero conviene fijarlo para el cliente tipado.

### Suggestions
- Especificar en Task 1 la fórmula del valor esperado (promedio ponderado por eventos asignados sobre celdas con TTC) y la regla de tolerancia por tamaño de muestra.
- Decidir y documentar en Task 1 si el volumen por intersección es tasa fija o proporcional a `total_near_misses` — de donde cuelga la coherencia del test 3 y el realismo del tablero de Fase 2 (Calle 25 debería dominar el tablero como en la realidad).
- Hacer el Test 6 estructural (null → omitir) y agregar la tercera celda faltante a la documentación (Datos/README.md y docs/datos/generador.md en 01-04).

### Risk Assessment
**HIGH** — sin ajustes, el ciclo TDD de calibración puede estancarse en tests que ningún ajuste de constantes puede hacer verdes (ruido muestral y divergencia estructural del ranking). Con las tres precisiones (tolerancia n-aware, definición del esperado ponderado, semántica de la muestra proporcional), baja a LOW-MEDIUM.

## 01-03

### Summary
Página /admin operable sin terminal con confirmación para la purga, estados de carga/error en español y cascarón con marca institucional. Los 6 comportamientos testeados cubren el flujo completo y las restricciones de marca (nunca "Vialyzer") están amarradas por test.

### Strengths
- Confirmación explícita para la operación destructiva (modal) y el mensaje del 409 que sugiere recargar — buena UX para no técnicos (D-14, usuarios no técnicos).
- Test 3 del cascarón verifica por código que la UI **nunca** contiene "Vialyzer" — restricción institucional convertida en test.
- El resumen conserva el último estado válido ante errores (Test 5) — detalle de usabilidad correcto para operación real.
- Sin banner global ni etiqueta por evento (D-09) respetado y verificado por ausencia.

### Concerns
- **[LOW] Modal de Bootstrap requiere el bundle JS.** `ConfirmacionAccion.tsx` como "modal Bootstrap" necesita importar el JS de Bootstrap (o implementar el modal en React puro); el plan no lo dice explícito. Menor, pero es el tipo de fricción que rompe el build de un primerizo.
- **[LOW] Accesibilidad verificada solo por smoke tests.** Foco visible y contraste quedan como criterio manual; para Fase 1 es aceptable (el alcance lo define así), pero anotar la verificación con teclado (Tab/Escape en el modal) en el `done` ayudaría.
- **[LOW] Admin.tsx se construye en 01-01 y se amplía en 01-03** — olas secuenciales, sin conflicto; solo señalar que el resumen de estado del 01-01 es desechable.

### Suggestions
- Especificar en Task 1 cómo se instancia el modal (bundle JS de Bootstrap vs componente React propio con clases Bootstrap).
- Agregar al `done` de Task 2: "el modal cierra con Escape y el foco queda atrapado dentro" (WCAG básico, barato de testear con Testing Library).

### Risk Assessment
**LOW** — plan bien acotado, dependencias claras de los endpoints que 01-02 ya define.

## 01-04

### Summary
Cierre de fase con clips reales acreditados y documentación que sobrevive a cambios de personas (restricción institucional). El script idempotente con salida no-cero si quedan <3 clips y el ADR 0002 como mecanismo anti-silencio de la brecha de seguridad son los puntos fuertes.

### Strengths
- ADR 0002 convierte la brecha /admin sin auth en un registro con cierre verificable en Fase 5 (T-1-10) — exactamente lo que la restricción institucional exige.
- Script idempotente con tolerancia a fallos parciales y umbral mínimo (3 clips) — buena ingeniería de script de instalación.
- `docs/datos/generador.md` documenta las constantes que los tests de calibración verifican — el lazo tesis↔código queda cerrado.
- Verificaciones automatizadas por aserción de contenido (grep de strings clave) — simples y efectivas para docs.

### Concerns
- **[MEDIUM] Verificación automatizada dependiente de URLs de terceros.** El `verify` corre `python scripts/descargar_clips.py` y falla si quedan <3 clips — pero las "URLs públicas directas" de Pexels/Pixabay pueden romperse por hotlink protection o CDN sin aviso, y el plan no define plan B automatizable. Mitigación sugerida: que el script acepte `--desde-carpeta <ruta>` para tomar archivos .mp4 ya descargados manualmente (el "paso manual de respaldo" de clips.md ya lo contempla — hacerlo invocable), y que el `verify` del plan lo mencione.
- **[LOW] `python scripts/descargar_clips.py` vs convención del repo.** El resto del plan usa `uv run --directory backend ...`; el script es stdlib-only así que `python` pelado funciona, pero uniformar (`uv run python scripts/...`) evita preguntas en Windows (¿python en PATH? — el equipo no permite instalaciones).
- **[LOW] Acreditación manual de clips.md.** El script podría autogenerar la tabla (banco, autor, licencia, URL) al momento de descargar; dejarlo manual invita a que quede desactualizada. Menor.
- **[LOW] Documentar también la tercera celda TTC null** (Calle 25 jul-ago, JSON:634) en `docs/datos/generador.md` — el hallazgo 5 del README solo nombra dos.

### Suggestions
- Agregar `--desde-carpeta` al script y citarlo en `docs/operacion/clips.md` como respaldo del respaldo.
- Autogenerar la tabla de acreditación desde el script (mismo dato, una sola fuente).
- Usar `uv run python` en los comandos de verificación.

### Risk Assessment
**LOW-MEDIUM** — el riesgo real es la disponibilidad de las URLs externas en el momento de ejecución; con el fallback de carpeta local queda contenido.

## Hallazgos transversales (los 4 planes)

- **[MEDIUM] Cobertura de requisitos y criterios de fase: COMPLETA.** DATA-01 (01-01/01-02), DATA-02 (01-01 modelo + 01-02 consulta), DATA-03 (01-01 frontera + 01-02 API + 01-03 UI desacoplada). Criterios de éxito de la fase: (1) app servida por backend con BD — 01-01; (2) eventos simulados marcados en 5 intersecciones — 01-01/01-02 [5 intersecciones VERIFIED: Datos/README.md]; (3) cambio de fuente sin cambios de interfaz — frontera + factory + UI que solo consume API. Sin huecos de cobertura.
- **[MEDIUM] Coherencia de contrato entre planes: correcta.** Los campos del estado (total_eventos, periodo_inicio/fin, fuente, es_simulado) coinciden entre quien los crea (01-01/01-02) y quien los consume (01-03); los 4 endpoints de ingesta usados por 01-03 son exactamente los definidos en 01-02.
- **[LOW] Estructura de olas correcta:** 01-02 depende solo de 01-01; 01-03 y 01-04 paralelos en ola 3 sin archivos compartidos.
- **[LOW] `es_promedio` y faltantes verificados:** el plan itera solo periodos con `es_promedio != true` y hay exactamente 5 periodos promedio (uno por intersección) [VERIFIED: JSON:226,385,544,703,862]; el ranking viene vacío [VERIFIED: JSON:69] — la derivación del índice (Supuesto A4) está bien planteada y documentada.

## Consensus Summary

### Agreed Strengths
- Frontera `ProveedorEventos` + conmutador por configuración: DATA-03 bien resuelto en arquitectura y en tests.
- Marcación `es_simulado` end-to-end (BD, API, purga selectiva) con la brecha de auth documentada, nunca silenciosa.
- Trazabilidad decisions→tasks→tests excepcional (D-xx citados en cada tarea y en los comentarios del código esperado).

### Agreed Concerns (priorizadas)
1. **HIGH — 01-02:** tolerancias de calibración (±3% media PET, ±2% proporciones) inalcanzables para actores de bajo volumen (Van ~0,2–0,6% de participación) con la muestra de ~600 eventos/intersección/mes; y Test 3 de ranking estructuralmente incoherente si la muestra es tasa fija por intersección. **Resolver en el plan antes de ejecutar.**
2. **MEDIUM — 01-01:** trampas de primera ejecución: conftest debe crear tablas en la BD de prueba (el lifespan crea sobre el engine real), crear directorio `data/`, y mount condicional de `frontend/dist`.
3. **MEDIUM — 01-04:** verificación dependiente de URLs de terceros; añadir fallback `--desde-carpeta`.

### Divergent Views
- N/A — revisión de un solo revisor (a solicitud del usuario). Las tensiones internas detectadas (tasa fija vs muestra proporcional; tolerancia estadística vs proporcionalidad estricta) están señaladas arriba como decisiones que el plan debe fijar.
