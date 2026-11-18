"""Frontera única de ingesta (DATA-03): contrato `ProveedorEventos`.

Toda escritura de catálogos, agregados y eventos a la BD pasa por esta
interfaz. Ningún router ni script toca la fuente directamente (D-12).
"""
from abc import ABC, abstractmethod

from app.schemas.proveedor import (
    ActorVialDTO,
    AgregadoDTO,
    EventoDTO,
    InterseccionDTO,
)


class ProveedorEventos(ABC):
    """Frontera única de ingesta. Cambiar de fuente no toca interfaz ni API."""

    @abstractmethod
    def nombre(self) -> str:
        """Identificador de la fuente (alimenta `fuente` en BD y API)."""

    @abstractmethod
    def cargar_intersecciones(self) -> list[InterseccionDTO]:
        """Catálogo de intersecciones (D-15)."""

    @abstractmethod
    def cargar_actores(self) -> list[ActorVialDTO]:
        """Catálogo de actores viales con peso relativo (D-15)."""

    @abstractmethod
    def cargar_agregados(self) -> list[AgregadoDTO]:
        """Agregados intersección × periodo × actor (D-18). Un proveedor real puede devolver []."""

    @abstractmethod
    def cargar_eventos(self) -> list[EventoDTO]:
        """Eventos individuales. El simulado los genera a partir de los agregados."""
