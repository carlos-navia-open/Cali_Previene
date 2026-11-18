"""Factory del conmutador de fuente (DATA-03, D-12).

Un solo punto de configuración: `FUENTE_EVENTOS` decide qué proveedor
instancia la ingesta. Ningún otro módulo decide qué fuente opera.
"""
from app.config import Settings, get_settings
from app.providers.base import ProveedorEventos


def get_proveedor(settings: Settings | None = None) -> ProveedorEventos:
    """Devuelve el proveedor según `FUENTE_EVENTOS`; lanza ValueError si no existe."""
    if settings is None:
        settings = get_settings()
    if settings.fuente_eventos == "simulado":
        from app.providers.simulado_cgm import ProveedorSimuladoCGM

        return ProveedorSimuladoCGM()
    raise ValueError(
        f"Fuente de eventos no soportada: {settings.fuente_eventos!r}. "
        "Valores válidos: 'simulado' (DATA-03/D-12)."
    )
