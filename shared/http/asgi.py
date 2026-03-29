"""ASGI helpers for trace propagation and JSON envelopes."""

from __future__ import annotations

import logging
import uuid
from contextvars import ContextVar
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

_trace_id_var: ContextVar[str | None] = ContextVar("trace_id", default=None)


def generate_trace_id() -> str:
    return f"TRC-{uuid.uuid4().hex[:16].upper()}"


def current_trace_id() -> str:
    return _trace_id_var.get() or generate_trace_id()


def _extract_trace_id(request: Request) -> str:
    for header in ("X-Trace-ID", "X-Correlation-ID", "X-Request-ID"):
        value = request.headers.get(header)
        if value:
            return value
    return generate_trace_id()


class TraceMiddleware(BaseHTTPMiddleware):
    """Attach a stable trace id to ASGI requests and responses."""

    def __init__(self, app, *, service_name: str) -> None:
        super().__init__(app)
        self.service_name = service_name
        self.logger = logging.getLogger(f"{service_name}.http")

    async def dispatch(self, request: Request, call_next):
        trace_id = _extract_trace_id(request)
        request.state.trace_id = trace_id
        token = _trace_id_var.set(trace_id)
        try:
            response = await call_next(request)
        finally:
            _trace_id_var.reset(token)

        response.headers["X-Trace-ID"] = trace_id
        response.headers["X-Service-Name"] = self.service_name
        self.logger.info(
            "%s %s -> %s [%s]",
            request.method,
            request.url.path,
            response.status_code,
            trace_id,
        )
        return response


def register_trace_middleware(app: FastAPI, service_name: str) -> None:
    app.add_middleware(TraceMiddleware, service_name=service_name)


def success_envelope(
    *,
    data: Any = None,
    message: str = "Success",
    status_code: int = 200,
    metadata: dict[str, Any] | None = None,
) -> JSONResponse:
    payload: dict[str, Any] = {
        "success": True,
        "message": message,
        "data": data,
        "trace_id": current_trace_id(),
    }
    if metadata:
        payload["metadata"] = metadata
    return JSONResponse(status_code=status_code, content=payload)


def error_envelope(
    *,
    message: str = "Error",
    status_code: int = 500,
    errors: Any = None,
) -> JSONResponse:
    payload: dict[str, Any] = {
        "success": False,
        "message": message,
        "trace_id": current_trace_id(),
    }
    if errors is not None:
        payload["errors"] = errors
    return JSONResponse(status_code=status_code, content=payload)
