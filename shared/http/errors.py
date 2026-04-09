"""Helpers comunes para respuestas de error HTTP simples."""

from __future__ import annotations

from typing import Any

from fastapi.encoders import jsonable_encoder
from pydantic import ValidationError

from .responses import json_response


def error_response(
    *,
    error: str,
    message: str,
    status_code: int,
    trace_id: str | None = None,
    details: Any = None,
    field_name: str = "error",
) -> Any:
    return json_response(
        {
            field_name: error,
            "message": message,
            **({"trace_id": trace_id} if trace_id is not None else {}),
            **({"details": details} if details is not None else {}),
        },
        status_code,
    )


def validation_error_response(
    exc: ValidationError,
    *,
    trace_id: str | None = None,
    error: str = "VALIDATION_ERROR",
    message: str = "Datos de entrada invalidos",
    status_code: int = 400,
    field_name: str = "error",
) -> Any:
    return error_response(
        error=error,
        message=message,
        status_code=status_code,
        trace_id=trace_id,
        details=jsonable_encoder(exc.errors()),
        field_name=field_name,
    )


def value_error_response(
    exc: ValueError,
    *,
    trace_id: str | None = None,
    error: str = "INVALID_INPUT",
    status_code: int = 400,
    field_name: str = "error",
) -> Any:
    return error_response(
        error=error,
        message=str(exc),
        status_code=status_code,
        trace_id=trace_id,
        field_name=field_name,
    )


def internal_error_response(
    *,
    trace_id: str | None = None,
    error: str = "INTERNAL_ERROR",
    message: str = "Error interno del servidor",
    status_code: int = 500,
    field_name: str = "error",
) -> Any:
    return error_response(
        error=error,
        message=message,
        status_code=status_code,
        trace_id=trace_id,
        field_name=field_name,
    )
