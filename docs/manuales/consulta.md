# Manual de consulta — tablero de prioridades

Guía para funcionarios de la Secretaría de Movilidad de Santiago de Cali.
Todo lo que se describe aquí corresponde a funcionalidades ya desplegadas en
la Fase 2. Desde la Fase 5 la aplicación pide **usuario y contraseña** — vea
la sección «Ingresar al sistema» al final de este manual; el tablero sigue
disponible en la ruta `/` tras ingresar.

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

## Decidir un caso

El flujo completo de decisión empieza en el tablero y vive en una pantalla
dedicada:

1. **Abra el panel de explicación** haciendo clic en la fila del evento (es
   la vista rápida; no cambia).
2. **Pulse "Decidir este caso"** — el botón de color verde al pie del panel.
   Es el único punto de entrada al flujo de decisión.
3. Se abre la **pantalla dedicada del evento** con el recorrido completo:
   - **Video grande embebido** con controles de velocidad **1× / 0,5× /
     0,25×** — reproduzca el clip más lento para observar el detalle del
     casi-accidente. El video lleva siempre el rótulo "CLIP DE DEMOSTRACIÓN
     — no corresponde al evento real" y la nota de los ~10 segundos previos
     al casi-accidente. Si el evento no tiene clip, se muestra el aviso
     "Video no disponible para este evento" y el resto del flujo sigue
     operativo.
   - La **explicación completa** del evento (fuente, periodo, recurrencia,
     criterio aplicado y limitación), igual a la del panel pero en tamaño
     completo.
   - **La causa probable**: el sistema sugiere una según el patrón del
     evento y la trae **ya marcada** con la palabra "Sugerida". Si usted
     sabe que fue otra, márquela: el resaltado se mueve y las
     **recomendaciones cambian solas** para mostrar las de esa causa.
   - **Las tarjetas de recomendación** del catálogo muestran el tipo de
     intervención, el riesgo que atacan, la descripción, el responsable
     típico, el plazo típico y los prerrequisitos — **solo como
     referencia**: el formulario nunca llega prellenado. Pulse "Elegir esta
     recomendación" en la que prefiera, o escriba una recomendación libre
     en el campo de texto.
   - **El formulario de decisión**: responsable de la ejecución (de la
     lista de ejecutores), fecha objetivo, quién registra la decisión (de
     la lista de decisores) y **apoyo externo** cuando la solución requiere
     otra institución (ej.: Secretaría de Infraestructura).
4. **Pulse "Registrar decisión"**. Verá la confirmación **"Decisión
   registrada ✓"** y la aplicación lo devuelve sola al tablero, donde la
   fila queda marcada con el chip **✓ Decidida**.
5. Si prefiere no registrar nada, use **"Volver sin guardar"**: regresa al
   tablero y lo escrito no se conserva.

> Los datos del piloto son **Datos simulados**: la marca aparece en la
> pantalla del evento y desaparece sola cuando se conecte la base real.

## Historial y anulación

- **Cada cambio crea una versión nueva** (v1, v2, v3…): la decisión nunca se
  borra ni se sobrescribe — "la decisión queda como historial".
- La pantalla del evento muestra la **decisión vigente** y el bloque
  **"Historial de decisiones de este evento"** con todas las versiones. La
  vigente es siempre la última versión.
- Para revertir un registro erróneo use **"Anular decisión"** (con
  confirmación): se registra una versión nueva con estado **Anulada** y el
  caso queda marcado con **✕ Anulada** en el tablero. Anular **no borra
  nada** — la decisión anulada permanece en el historial.

## Consultar las decisiones

La pantalla **Decisiones** (en la barra superior, entre Inicio y
Administración) es la memoria de decisión:

- **Filtros grandes y simples** por responsable de la ejecución, estado
  (Decidida / Anulada) e intersección.
- Cada fila muestra el evento (intersección y fecha · hora), la decisión
  con su versión, el responsable, quién la registró, la fecha de registro y
  el estado.
- La acción **Ver** abre el detalle del evento, por si necesita revisar el
  caso antes de actuar.
- En el tablero, cada fila muestra el **chip de estado** junto a la
  intersección — ✓ Decidida, ✕ Anulada u ○ Sin decisión (el círculo
  punteado es el estado normal de trabajo, no un error) — con la leyenda al
  pie de la tabla.
- El filtro rápido **"Solo sin decisión"** le permite trabajar solo los
  casos pendientes; se combina con los demás filtros.

---

*Denominación autorizada de la fuente: "Plataforma central CGM Cali y
analítica de tráfico". Documento de la Fase 3 (D-01..D-17).*

---

*Denominación autorizada de la fuente: "Plataforma central CGM Cali y
analítica de tráfico". Documento de la Fase 2 (D-08, D-12, D-13, D-14, D-17,
D-18).*

---

# Ingresar al sistema (Fase 5)

Desde la Fase 5 la aplicación pide **usuario y contraseña** (antes era libre
de acceso). Su cuenta la crea el administrador del sistema — si no tiene una,
sólcitela.

## Ingreso

1. Abra la aplicación: la pantalla de ingreso aparece sola.
2. Escriba su **usuario** y **contraseña** y pulse **Ingresar**.
3. La aplicación lo lleva directo al tablero de prioridades.

## ¿Olvidó su contraseña?

No hay recuperación automática por correo en el piloto: pida al
**administrador** que le asigne una **contraseña temporal** (D-06). El
administrador se la entrega personalmente; al ingresar con ella, cámbiela
desde el menú de usuario → **Cambiar contraseña**.

## Cierre de sesión y expiración por inactividad

- **Salir:** menú de usuario (arriba a la derecha) → **Cerrar sesión**. El
  cierre es inmediato y lo devuelve a la pantalla de ingreso.
- **Expiración por inactividad (D-07):** si no hay actividad durante
  **30 minutos**, la sesión se cierra sola por seguridad. A los **28
  minutos** aparece un aviso con cuenta regresiva: pulse **Seguir conectado**
  para continuar trabajando, o deje que expire.

## Exportar documentos según su rol

La sección **Exportar** (barra superior) ofrece documentos según lo que su
rol permite (D-02):

| Si su rol es… | Puede descargar… |
|---|---|
| **Consulta** | La **ficha PDF de un caso** (el caso completo: prioridad, recomendación, decisión y estado). |
| **Decisión** | La ficha PDF + el **informe de decisiones del periodo** (Excel) + el **comparativo antes/después** (PDF). |
| **Operación** | Ningún documento (su trabajo vive en **Mis casos**). |
| **Administración** | Todo lo anterior + los **datos crudos** (Excel de 3 hojas para cruzar libremente). |

Todos los documentos llevan la marca **«DATOS SIMULADOS · PILOTO»** mientras
la fuente sea la carga de demostración. Cada descarga queda registrada en la
bitácora del sistema (Ley 1581 de 2012).
