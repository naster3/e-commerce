"""Helpers livianos para construir respuestas JSON HTTP."""

from __future__ import annotations

from typing import Any

from fastapi.responses import JSONResponse


def json_response(
    payload: dict[str, Any],
    status_code: int = 200,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    """Construye una respuesta JSON opcionalmente con headers extra."""

    response = JSONResponse(content=payload, status_code=status_code)
    if headers:
        for key, value in headers.items():
            response.headers[key] = value
    return response


def error_payload(
    *,
    code: str,
    message: str,
    trace_id: str | None = None,
    details: Any = None,
) -> dict[str, Any]:
    """Crea un payload de error simple y consistente."""

    payload: dict[str, Any] = {
        "code": code,
        "message": message,
    }
    if trace_id is not None:
        payload["trace_id"] = trace_id
    if details is not None:
        payload["details"] = details
    return payload
