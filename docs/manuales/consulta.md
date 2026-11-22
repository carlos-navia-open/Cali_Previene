# Manual de consulta — tablero de prioridades

Guía para funcionarios de la Secretaría de Movilidad de Santiago de Cali.
Todo lo que se describe aquí corresponde a funcionalidades ya desplegadas en
la Fase 2. No se requiere usuario ni contraseña: la pantalla está disponible
en la ruta `/` de la aplicación.

## Qué es el tablero de prioridades

El tablero muestra los casi-accidentes (eventos nearness) detectados por la
**Plataforma central CGM Cali y analítica de tráfico** en las intersecciones
SAST monitoreadas, ordenados para que usted decida qué atender primero.

**La regla de priorización es transparente y se aplica en este orden:**

1. **Actor prioritario primero** — los eventos con motociclista como actor
   principal encabezan la lista (es el actor más vulnerable del piloto).
2. **PET de menor a mayor** — dentro de cada grupo, el casi-accidente más
   inminente va primero. El PET es el tiempo en segundos que faltó para una
   colisión: entre más pequeño el número, más cerca estuvo el accidente
   (ej.: 0,74 s).
3. **Recurrencia de la intersección** — en caso de empate, gana la
   intersección con más eventos críticos (PET menor a 1 s) en el mes.
4. **Número de evento** — clave final para que la paginación nunca repita ni
   salte filas.

## Seleccionar el mes

Arriba a la derecha del encabezado hay un **selector de mes** siempre visible
(los meses disponibles son los que tienen datos cargados). Al entrar, el
tablero muestra el **mes más reciente con datos**. Cambie el mes cuando lo
necesite: la lista y los indicadores se recalculan solos.

## Resumen de indicadores del mes

Bajo el encabezado hay cuatro indicadores que se recalculan al cambiar el mes
o los filtros:

- **Eventos críticos del mes (PET < 1 s)**
- **PET mínimo del mes** — el casi-accidente más inminente del periodo
- **Intersección más crítica** — la que acumula más eventos críticos
- **Eventos con motociclista** — la participación del actor prioritario

Debajo aparece un texto destacado con la **franja más crítica** del periodo
(ej.: "Franja más crítica: tarde (12–18 h)"). Si un mes o filtro no tiene
datos, el indicador muestra "—" en lugar de un cero engañoso.

## Filtrar los eventos

Los filtros grandes bajo los indicadores le permiten acotar la lista:

- **Intersección** — una de las 5 SAST monitoreadas o todas.
- **Actor vial** — motocicleta, automóvil, bus, camión, van o bicicleta
  (cuenta como principal o secundario del evento).
- **Franja horaria** — mañana (6–12 h), tarde (12–18 h) o noche (18–6 h,
  cruza la medianoche). Útil para programar operativos.

Al filtrar, el orden interno **siempre es la cascada de priorización**: el
filtro define qué se ve, no altera la regla de riesgo.

### Fijar intersecciones

En la última columna de la tabla hay una estrella (☆/★). Al fijar una
intersección, el tablero muestra **solo esa intersección** y la preferencia
se **guarda en este navegador**: la próxima vez que entre, seguirá fijada.
Use la misma estrella para quitar la fijación, o el botón **Limpiar filtros**
cuando haya filtros activos.

## Entender una prioridad

Cada fila de la tabla es **un evento nearness concreto** y muestra:

- **#** — posición según la regla de priorización.
- **PET** — la cifra titular (ej.: 0,74 s).
- **Severidad** — banda según el PET: **Crítico: menos de 1 s · Alto: 1 a
  3 s · Moderado: 3 s o más** (un PET mayor a 5 s también es moderado). Las
  bandas iniciales son fijas; la decisión de qué atender corresponde siempre
  al funcionario.
- **Intersección** con la **mini-frase de criterio** siempre visible debajo
  (ej.: "Prioritario: motociclista · PET 0,74 s · 12 crítico(s) en la
  intersección · octubre 2026").
- **Actores** y **Fecha · hora** del evento.

**Haga clic en cualquier evento** (o navegue con Tab y pulse Enter) para
abrir el panel de explicación, centrado sobre la pantalla. Allí encuentra:

- La marca **DATOS SIMULADOS** cuando el evento proviene de la carga de
  demostración (desaparece sola cuando se conecte la base real).
- La **intersección**, la **fecha y hora**, los **actores**, el **periodo
  (mes)**, el **criterio aplicado** ("Prioritario: motociclista · PET 0,74 s")
  y la **recurrencia** de críticos como número.
- El **video de vista previa** del evento — centrado arriba — con la marca
  "CLIP DE DEMOSTRACIÓN", o el aviso "Video no disponible para este evento"
  cuando no hay clip asignado.

**La fuente de los datos y las limitaciones del piloto** se leen **una sola
vez al pie del tablero**, no dentro de cada evento: "Fuente de los datos:
Plataforma central CGM Cali y analítica de tráfico (simulada). Limitaciones
del piloto: datos de demostración generados a partir de agregados reales; no
sustituyen la operación de la plataforma."

**No existe un "nivel de confianza"**: la honestidad del dato es el mensaje
"DATOS SIMULADOS", y nada más. En la interfaz esta marca se muestra como
Datos simulados en el panel de explicación de cada evento.

**Cerrar el panel:** con la ✕, la tecla Esc o haciendo clic sobre la capa —
los tres funcionan y el foco vuelve a la fila de origen.

## Estados de la pantalla

- **Cargando** — "Cargando eventos…" con indicador de progreso.
- **Base sin datos** — "No se han presentado eventos en las intersecciones.
  Verifique que la base de datos esté correctamente enlazada y cargada." con
  botón **Ir a administración**.
- **Filtros sin resultados** — "Ningún evento coincide con los filtros" con
  botón **Limpiar filtros**.
- **Error de conexión** — mensaje del sistema con botón **Reintentar**.

## Uso en móvil

El tablero es responsive: la tabla se desplaza horizontalmente, los
indicadores se acomodan en 2×2 y el panel de explicación pasa a una columna.
Todos los controles tienen foco visible para navegación por teclado.

---

*Denominación autorizada de la fuente: "Plataforma central CGM Cali y
analítica de tráfico". Documento de la Fase 2 (D-08, D-12, D-13, D-14, D-17,
D-18).*
