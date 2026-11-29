"""Proveedor simulado: lee el JSON CGM y ejecuta el generador calibrado.

Única puerta de la fuente (DATA-03). La ruta del JSON se resuelve desde
`Path(__file__)` hacia la raíz del repo — NUNCA desde el CWD, que cambia
según desde dónde se invoque uv o pytest (hallazgo de revisión).

Ajuste 1 (2026-11-26): la extracción jun–ago del CGM NO trae peatones, pero
la plataforma real sí registra casi-accidentes con peatón invadido. Este
proveedor agrega al Peatón como actor sintético (fila por celda
intersección×periodo) SIN editar el JSON original — los supuestos viven en
constantes con nombre aquí y quedan documentados en docs/datos/generador.md
y en el memo .planning/decisions/2026-11-26-ajustes-comparacion-plataforma-real.md.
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

# ---------------------------------------------------------------- ajuste 1 (2026-11-26)
# Constantes con nombre del actor sintético Peatón (misma disciplina que
# CAUSAS_SEMILLA: una sola fuente de cada número — supuestos documentados,
# NUNCA cifras presentadas como reales).
# Nombre EXACTO del catálogo (con tilde): la cascada resuelve por nombre
# exacto y falla ruidoso (ActorPrioritarioAusente) si falta.
ACTOR_PEATON = "Peatón"
# Peso de severidad relativo: "actor vulnerable sin carrocería" [POR CONFIRMAR].
PESO_PEATON = 0.8
# Evidencia real (semana 19–25 nov 2026): PET medio 0,59 s en esta intersección.
INTERSECCION_EVIDENCIA_PEATON = "Calle 25 - Avenida 2N"
PET_PEATON_EVIDENCIA = 0.59
# Supuesto documentado mientras llegan más datos: PET medio 0,90 s en las demás.
PET_PEATON_RESTO = 0.90
# Supuesto documentado: volumen de peatones ≈ 8 % del vehicular de la celda.
FRACCION_VOLUMEN_PEATON = 0.08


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
        """Catálogo de actores: el JSON (6 actores vehiculares) + Peatón sintético.

        Ajuste 1 (2026-11-26): el catálogo pasa de 6 a 7 actores — el Peatón
        se agrega al final con el peso de severidad documentado arriba.
        """
        return [
            ActorVialDTO(
                nombre=item["actor"],
                peso_relativo=num(item["peso_relativo"]) or 0.0,
            )
            for item in self._datos["pesos_severidad_actores"]
        ] + [
            ActorVialDTO(nombre=ACTOR_PEATON, peso_relativo=PESO_PEATON)
        ]

    def cargar_agregados(self) -> list[AgregadoDTO]:
        """Celdas intersección×periodo×actor del JSON + fila sintética de Peatón.

        Ajuste 1 (2026-11-26): tras las filas vehiculares de CADA celda
        (incluido el periodo "Promedio del periodo", para que el catálogo
        quede completo en todas las celdas) se agrega UNA fila de Peatón con
        los supuestos documentados en las constantes de módulo. El volumen es
        ≈ 8 % del vehicular de ESA celda (mínimo 1 para no dejar celdas sin
        eventos) y el PET medio sale de la evidencia real o del supuesto
        según la intersección. El JSON original NO se edita.
        """
        filas: list[AgregadoDTO] = []
        for inter in self._datos["intersecciones"]:
            for periodo in inter["periodos"]:
                es_promedio = bool(periodo.get("es_promedio", False))
                volumen_vehicular_celda = 0
                for actor in periodo["actores"]:
                    volumen_vehicular_celda += int(actor["volumen"])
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
                # Fila sintética de Peatón (ajuste 1, 2026-11-26): hereda las
                # coordenadas de la celda anfitriona (periodo, fechas, total
                # near misses, es_promedio) y la marca de simulado la pone el
                # generador a nivel de evento (EventoDTO.es_simulado).
                filas.append(
                    AgregadoDTO(
                        interseccion=inter["interseccion"],
                        periodo_etiqueta=periodo["etiqueta"],
                        fecha_inicio=date.fromisoformat(periodo["fecha_inicio"]),
                        fecha_fin=date.fromisoformat(periodo["fecha_fin"]),
                        es_promedio=es_promedio,
                        total_near_misses=int(periodo["total_near_misses"]),
                        actor=ACTOR_PEATON,
                        volumen=max(
                            1,
                            round(FRACCION_VOLUMEN_PEATON * volumen_vehicular_celda),
                        ),
                        velocidad_kmh=None,
                        ttc_segundos=(
                            PET_PEATON_EVIDENCIA
                            if inter["interseccion"] == INTERSECCION_EVIDENCIA_PEATON
                            else PET_PEATON_RESTO
                        ),
                        peso_relativo=PESO_PEATON,
                    )
                )
        return filas

    def cargar_eventos(self) -> list[EventoDTO]:
        # Pitfall 3: el generador itera SOLO periodos con es_promedio != true.
        return self._generador.generar(self.cargar_agregados(), fuente=self.nombre())
