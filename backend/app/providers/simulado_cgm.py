"""Proveedor simulado: lee el JSON CGM y ejecuta el generador calibrado.

Única puerta de la fuente (DATA-03). La ruta del JSON se resuelve desde
`Path(__file__)` hacia la raíz del repo — NUNCA desde el CWD, que cambia
según desde dónde se invoque uv o pytest (hallazgo de revisión).
"""
import json
from datetime import date
from pathlib import Path

from app.config import get_settings
from app.providers.base import FuenteNoDisponible, ProveedorEventos
from app.schemas.proveedor import (
    ActorVialDTO,
    AgregadoDTO,
    EventoDTO,
    InterseccionDTO,
)
from app.services.generador import SEMILLA_POR_DEFECTO, GeneradorCalibrado

# backend/app/providers/simulado_cgm.py → raíz del repo (3 niveles arriba).
RAIZ_REPO = Path(__file__).resolve().parents[3]
RUTA_JSON_DEFAULT = RAIZ_REPO / "Idea" / "Context" / "Datos" / "datos-cgm-jun-ago-2026.json"


def num(valor: object) -> float | None:
    """None-safe: conserva números, convierte strings numéricos, marca faltantes.

    Misma tolerancia de `_extraer_cgm.py` — el JSON trae celdas TTC null y TTC=0.
    """
    if valor is None:
        return None
    if isinstance(valor, bool):  # bool es int: excluir explícitamente
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    try:
        return float(str(valor).replace(",", "."))
    except (ValueError, TypeError):
        return None


class ProveedorSimuladoCGM(ProveedorEventos):
    """Implementación simulada sobre `Idea/Context/Datos/datos-cgm-jun-ago-2026.json`."""

    def __init__(
        self,
        ruta_json: Path | None = None,
        semilla: int = SEMILLA_POR_DEFECTO,
    ) -> None:
        self._ruta = Path(ruta_json) if ruta_json else RUTA_JSON_DEFAULT
        try:
            with self._ruta.open(encoding="utf-8") as archivo:
                self._datos = json.load(archivo)
        except (OSError, json.JSONDecodeError) as error:
            # WR-06: fallo de instalación con mensaje operable, no traceback crudo.
            raise FuenteNoDisponible(
                "No se pudo leer el archivo de datos de la fuente simulada: "
                f"{self._ruta}. Verifique la instalación del repositorio."
            ) from error
        self._generador = GeneradorCalibrado(semilla=semilla)

    def nombre(self) -> str:
        return "simulado"

    def cargar_intersecciones(self) -> list[InterseccionDTO]:
        return [
            InterseccionDTO(nombre=item["interseccion"])
            for item in self._datos["intersecciones"]
        ]

    def cargar_actores(self) -> list[ActorVialDTO]:
        return [
            ActorVialDTO(
                nombre=item["actor"],
                peso_relativo=num(item["peso_relativo"]) or 0.0,
            )
            for item in self._datos["pesos_severidad_actores"]
        ]

    def cargar_agregados(self) -> list[AgregadoDTO]:
        filas: list[AgregadoDTO] = []
        for inter in self._datos["intersecciones"]:
            for periodo in inter["periodos"]:
                es_promedio = bool(periodo.get("es_promedio", False))
                for actor in periodo["actores"]:
                    filas.append(
                        AgregadoDTO(
                            interseccion=inter["interseccion"],
                            periodo_etiqueta=periodo["etiqueta"],
                            fecha_inicio=date.fromisoformat(periodo["fecha_inicio"]),
                            fecha_fin=date.fromisoformat(periodo["fecha_fin"]),
                            es_promedio=es_promedio,
                            total_near_misses=int(periodo["total_near_misses"]),
                            actor=actor["actor"],
                            volumen=int(actor["volumen"]),
                            velocidad_kmh=num(actor.get("velocidad_kmh")),
                            ttc_segundos=num(actor.get("ttc_segundos")),
                            peso_relativo=num(actor.get("peso_relativo")) or 0.0,
                        )
                    )
        return filas

    def cargar_eventos(self) -> list[EventoDTO]:
        # Pitfall 3: el generador itera SOLO periodos con es_promedio != true.
        return self._generador.generar(self.cargar_agregados(), fuente=self.nombre())
