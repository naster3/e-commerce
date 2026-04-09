"""Helpers compartidos para parsear cuerpos JSON en requests ASGI."""

from __future__ import annotations

from typing import Any

from fastapi import Request


class JsonBodyError(ValueError):
    """Error de validacion para cuerpos JSON malformados o incompatibles."""


async def parse_json_object(
    request: Request,
    *,
    required: bool,
    invalid_message: str = "El cuerpo debe ser un JSON valido",
    missing_message: str = "El cuerpo JSON es requerido",
    object_message: str = "El cuerpo JSON debe ser un objeto",
) -> dict[str, Any]:
    """Parsea un cuerpo JSON y garantiza que el resultado sea un objeto."""

    if not required and not request.headers.get("content-length"):
        return {}

    try:
        payload = await request.json()
    except Exception as exc:
        raise JsonBodyError(invalid_message) from exc

    if payload is None:
        if required:
            raise JsonBodyError(missing_message)
        return {}

    if not isinstance(payload, dict):
        raise JsonBodyError(object_message)

    return payload
