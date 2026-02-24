"""Shared Flask middleware and response helpers."""

from __future__ import annotations

import logging
import uuid
from typing import Any, Dict, Optional, Tuple

from flask import Flask, g, jsonify, request


def current_trace_id() -> str:
    """Return request trace id, creating one if needed."""
    trace_id = getattr(g, "trace_id", None)
    if trace_id:
        return trace_id
    return _extract_trace_id()


def register_trace_middleware(app: Flask, service_name: str) -> None:
    """Register trace id middleware and request logging."""
    logger = logging.getLogger(f"{service_name}.http")

    @app.before_request
    def _attach_trace_id() -> None:
        g.trace_id = _extract_trace_id()

    @app.after_request
    def _set_trace_headers(response):
        trace_id = current_trace_id()
        response.headers["X-Trace-ID"] = trace_id
        response.headers["X-Service-Name"] = service_name
        logger.info("%s %s -> %s [%s]", request.method, request.path, response.status_code, trace_id)
        return response


def register_fallback_error_handler(app: Flask, service_name: str) -> None:
    """Register a fallback JSON error handler for uncaught exceptions."""
    logger = logging.getLogger(f"{service_name}.errors")

    @app.errorhandler(Exception)
    def _handle_unexpected_error(error: Exception):
        logger.exception("Unhandled exception: %s", error)
        return error_response(
            error="INTERNAL_ERROR",
            message="Unexpected server error",
            status_code=500,
        )


def error_response(
    *,
    error: str,
    message: str,
    status_code: int,
    details: Optional[Any] = None,
    extra: Optional[Dict[str, Any]] = None,
) -> Tuple[Any, int]:
    """Create a standardized JSON error response."""
    payload: Dict[str, Any] = {
        "error": error,
        "message": message,
        "trace_id": current_trace_id(),
    }
    if details is not None:
        payload["details"] = details
    if extra:
        payload.update(extra)
    return jsonify(payload), status_code


def _extract_trace_id() -> str:
    for header in ("X-Trace-ID", "X-Correlation-ID", "X-Request-ID"):
        value = request.headers.get(header)
        if value:
            return value
    return f"TRC-{uuid.uuid4().hex[:16].upper()}"

