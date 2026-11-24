"""DTOs de parámetros de bandas (Pydantic v2) — D-16/D-17 (COMP-03)."""
from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class ParametrosBandasDTO(BaseModel):
    """Umbrales de bandas — la validación 0 < crítico < alto vive en Pydantic
    y responde 422 automática con el mensaje operable."""

    critico_max: float = Field(gt=0)
    alto_max: float = Field(gt=0)

    @model_validator(mode="after")
    def _validar_orden(self) -> "ParametrosBandasDTO":
        if self.alto_max <= self.critico_max:
            raise ValueError(
                "El umbral alto debe ser mayor que el crítico (0 < crítico < alto)."
            )
        return self
