"""Helpers pequenos para leer y validar payloads en la capa de aplicacion.

Estas utilidades permiten que los casos de uso acepten tanto diccionarios
crudos como modelos Pydantic ya construidos por la capa HTTP, sin duplicar
conversiones ni acoplar la aplicacion a un unico borde de entrada.
"""

from __future__ import annotations

from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

from .exceptions import ServiceValidationError

SchemaModel = TypeVar("SchemaModel", bound=BaseModel)
RequestPayload = dict[str, Any] | BaseModel


def get_field(data: RequestPayload, field_name: str) -> Any:
    """Leer un campo sin importar si el payload es dict o modelo Pydantic.

    Esto evita ramificar codigo de negocio solo para acceder a un dato que
    puede llegar desde FastAPI como modelo o desde otro caller como ``dict``.
    """

    if isinstance(data, BaseModel):
        return getattr(data, field_name, None)
    return data.get(field_name)


def validate_payload(
    schema: type[SchemaModel],
    data: dict[str, Any] | BaseModel,
) -> SchemaModel:
    """Normalizar la entrada y devolverla como schema validado.

    Si ya recibimos una instancia del schema esperado, la reutilizamos. Si el
    payload llega como otro modelo Pydantic, primero lo convertimos a ``dict``
    para que el schema destino aplique sus propias reglas de validacion.
    """

    if isinstance(data, BaseModel):
        if isinstance(data, schema):
            return data
        # Excluimos ``None`` para no pisar defaults del schema de destino con
        # campos vacios que el caller en realidad no envio.
        data = data.model_dump(exclude_none=True)

    try:
        return schema.model_validate(data)
    except ValidationError as exc:
        # Traducimos el shape de errores de Pydantic al contrato estable de la
        # capa de aplicacion, para no propagar detalles del framework.
        errors: dict[str, list[str]] = {}
        for item in exc.errors():
            field = str(item["loc"][-1]) if item.get("loc") else "body"
            errors.setdefault(field, []).append(item["msg"])
        raise ServiceValidationError(errors) from exc
