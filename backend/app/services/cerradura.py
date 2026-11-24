"""La cerradura compartida del proceso (C-3) — módulo hoja sin dependencias.

UN solo RLock por proceso, compartido por:
- cargar/purgar/recargar de la ingesta (services/ingesta.py),
- el registro de decisiones (services/decisiones.py),
- la ejecución y el cierre (services/ejecucion.py),
- la escritura de parámetros (services/parametros.py).

Vive en un módulo PROPIO (sin imports de otros servicios) para que todos los
servicios puedan importarlo sin ciclos: ingesta → parametros → cerradura,
mientras parametros también necesita la cerradura para escribir.
"""
from threading import RLock

cerradura_ingesta = RLock()
