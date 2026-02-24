"""Shared Flask request parsing helpers."""

from __future__ import annotations

from typing import Any, Callable

from flask import Request, request

from .middleware import current_trace_id


def parse_json_body(
    *,
    required: bool,
    error_code: str = "INVALID_JSON",
    invalid_json_message: str = "El cuerpo debe ser un JSON valido",
    invalid_type_message: str = "El cuerpo JSON debe ser un objeto",
    include_trace_id: bool = True,
    trace_id_getter: Callable[[], str] = current_trace_id,
    request_obj: Request | None = None,
) -> tuple[dict[str, Any], tuple[dict[str, Any], int] | None]:
    """
    Parse request JSON body as dict.

    Returns:
        (data, None) on success.
        ({}, (payload, 400)) when JSON is invalid.
    """
    source_request = request_obj or request
    data = source_request.get_json(silent=True)

    if data is None:
        if required or source_request.data:
            payload = {
                "error": error_code,
                "message": invalid_json_message,
            }
            if include_trace_id:
                payload["trace_id"] = trace_id_getter()
            return {}, (payload, 400)
        return {}, None

    if not isinstance(data, dict):
        payload = {
            "error": error_code,
            "message": invalid_type_message,
        }
        if include_trace_id:
            payload["trace_id"] = trace_id_getter()
        return {}, (payload, 400)

    return data, None


def get_json_dict_or_empty() -> dict[str, Any]:
    """Best-effort JSON dict parsing; return empty dict when invalid or missing."""
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def parse_int_query_param(
    name: str,
    *,
    default: int,
    min_value: int = 0,
    max_value: int | None = None,
) -> tuple[int | None, str | None]:
    """Parse integer query parameter with optional min/max constraints."""
    raw_value = request.args.get(name)
    if raw_value is None:
        return default, None

    try:
        value = int(raw_value)
    except ValueError:
        return None, f"Parametro '{name}' debe ser un numero entero"

    if value < min_value:
        return None, f"Parametro '{name}' debe ser >= {min_value}"

    if max_value is not None and value > max_value:
        return None, f"Parametro '{name}' debe ser <= {max_value}"

    return value, None
