"""Helpers pequeños para validar payloads en la capa de aplicacion."""

from __future__ import annotations

from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

from .exceptions import ServiceValidationError

SchemaModel = TypeVar("SchemaModel", bound=BaseModel)
RequestPayload = dict[str, Any] | BaseModel


def get_field(data: RequestPayload, field_name: str) -> Any:
    """Lee un campo sin importar si el payload es dict o modelo Pydantic."""

    if isinstance(data, BaseModel):
        return getattr(data, field_name, None)
    return data.get(field_name)


def validate_payload(
    schema: type[SchemaModel],
    data: dict[str, Any] | BaseModel,
) -> SchemaModel:
    """Normaliza la entrada y la devuelve como schema validado."""

    if isinstance(data, BaseModel):
        if isinstance(data, schema):
            return data
        data = data.model_dump(exclude_none=True)

    try:
        return schema.model_validate(data)
    except ValidationError as exc:
        errors: dict[str, list[str]] = {}
        for item in exc.errors():
            field = str(item["loc"][-1]) if item.get("loc") else "body"
            errors.setdefault(field, []).append(item["msg"])
        raise ServiceValidationError(errors) from exc
