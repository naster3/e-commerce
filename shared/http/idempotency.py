"""Helpers comunes para contratos HTTP idempotentes."""

from __future__ import annotations

import hashlib
import json
from typing import Any

from fastapi import Request


def get_idempotency_key(request: Request) -> str | None:
    """Lee y normaliza ``Idempotency-Key`` desde los headers."""

    value = request.headers.get("Idempotency-Key")
    if not value:
        return None
    value = value.strip()
    return value or None


def request_hash(payload: dict[str, Any]) -> str:
    """Construye una huella estable del payload JSON."""

    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def missing_idempotency_payload(
    *,
    error: str,
    message: str = "Header Idempotency-Key es requerido",
    trace_id: str | None = None,
) -> dict[str, Any]:
    """Payload uniforme cuando una mutacion exige clave de idempotencia."""

    payload: dict[str, Any] = {"error": error, "message": message}
    if trace_id is not None:
        payload["trace_id"] = trace_id
    return payload


def idempotency_conflict_payload(
    *,
    error: str,
    message: str = "La clave de idempotencia ya fue usada para otra solicitud",
    trace_id: str | None = None,
) -> dict[str, Any]:
    """Payload uniforme cuando una clave ya fue usada con otro body."""

    payload: dict[str, Any] = {"error": error, "message": message}
    if trace_id is not None:
        payload["trace_id"] = trace_id
    return payload
