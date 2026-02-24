"""Shared JSON response envelope helpers."""

from __future__ import annotations

from typing import Any

from flask import jsonify

from .middleware import current_trace_id


def success_envelope(
    *,
    data: Any = None,
    message: str = "Success",
    status_code: int = 200,
    metadata: dict[str, Any] | None = None,
    include_trace_id: bool = True,
):
    """Return a success JSON response using a stable envelope."""
    payload: dict[str, Any] = {
        "success": True,
        "message": message,
        "data": data,
    }
    if metadata:
        payload["metadata"] = metadata
    if include_trace_id:
        payload["trace_id"] = current_trace_id()
    return jsonify(payload), status_code


def error_envelope(
    *,
    message: str = "Error",
    status_code: int = 500,
    errors: Any = None,
    include_trace_id: bool = True,
):
    """Return an error JSON response using a stable envelope."""
    payload: dict[str, Any] = {
        "success": False,
        "message": message,
    }
    if errors is not None:
        payload["errors"] = errors
    if include_trace_id:
        payload["trace_id"] = current_trace_id()
    return jsonify(payload), status_code
