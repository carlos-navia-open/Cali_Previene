"""Factory del conmutador de fuente (DATA-03, D-12).

Un solo punto de configuración: `FUENTE_EVENTOS` decide qué proveedor
instancia la ingesta. Ningún otro módulo decide qué fuente opera.
"""
from app.config import Settings, get_settings
from app.providers.base import FuenteNoDisponible, ProveedorEventos


def get_proveedor(settings: Settings | None = None) -> ProveedorEventos:
    """Devuelve el proveedor según `FUENTE_EVENTOS`.

    WR-01: una fuente mal configurada es un fallo OPERABLE, no un error interno:
    lanza `FuenteNoDisponible` (y no un ValueError crudo) para que el router la
    traduzca a 503 con detalle en español y el CLI a código de salida 2 —
    el mismo tratamiento que una fuente ilegible (WR-06 de la revisión anterior).
    """
    if settings is None:
        settings = get_settings()
    if settings.fuente_eventos == "simulado":
        from app.providers.simulado_cgm import ProveedorSimuladoCGM

        return ProveedorSimuladoCGM()
    raise FuenteNoDisponible(
        f"Fuente de eventos no soportada: {settings.fuente_eventos!r}. "
        "Valores válidos: 'simulado' (DATA-03/D-12)."
    )
