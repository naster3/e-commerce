"""Dependencies and helpers for native FastAPI payment service."""

from __future__ import annotations

import hashlib
import json
from typing import Any

from fastapi import Request
from sqlalchemy.orm import Session

from ..config import settings
from ..models import IdempotencyKey
from ..utils import database as database_utils
from ..utils.auth import _auth as payment_auth
from shared.security.asgi import require_auth_dependency


require_auth = require_auth_dependency(payment_auth, unauthorized_message="Autenticacion requerida")


def get_db():
    session = database_utils.SessionLocal()
    try:
        yield session
    finally:
        session.close()


async def parse_json_body(request: Request, *, required: bool) -> tuple[dict[str, Any] | None, tuple[dict[str, Any], int] | None]:
    if not required and not request.headers.get("content-length"):
        return {}, None
    try:
        data = await request.json()
    except Exception:
        return None, ({
            "error": "INVALID_JSON",
            "message": "El cuerpo debe ser un JSON valido",
            "trace_id": getattr(request.state, "trace_id", None),
        }, 400)
    if data is None and required:
        return None, ({
            "error": "INVALID_JSON",
            "message": "El cuerpo JSON es requerido",
            "trace_id": getattr(request.state, "trace_id", None),
        }, 400)
    if not isinstance(data, dict):
        return None, ({
            "error": "INVALID_JSON",
            "message": "El cuerpo JSON debe ser un objeto",
            "trace_id": getattr(request.state, "trace_id", None),
        }, 400)
    return data, None


def parse_int_query_param(raw_value: str | None, *, default: int, min_value: int = 0, max_value: int | None = None):
    if raw_value in (None, ""):
        return default, None
    try:
        value = int(raw_value)
    except ValueError:
        return None, "El parametro debe ser un entero valido"
    if value < min_value:
        return None, f"El parametro debe ser >= {min_value}"
    if max_value is not None and value > max_value:
        return None, f"El parametro debe ser <= {max_value}"
    return value, None


def get_idempotency_key(request: Request) -> str | None:
    value = request.headers.get("Idempotency-Key")
    if not value:
        return None
    value = value.strip()
    return value or None


def request_hash(payload: dict[str, Any]) -> str:
    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def find_idempotency_record(
    db: Session,
    *,
    idempotency_key: str,
    method: str,
    path: str,
) -> IdempotencyKey | None:
    try:
        return (
            db.query(IdempotencyKey)
            .filter(IdempotencyKey.idempotency_key == idempotency_key)
            .filter(IdempotencyKey.method == method)
            .filter(IdempotencyKey.path == path)
            .first()
        )
    except Exception:
        return None


def save_idempotency_record(
    db: Session,
    *,
    idempotency_key: str,
    method: str,
    path: str,
    request_hash_value: str,
    response_status: int,
    response_body: dict[str, Any],
) -> None:
    record = IdempotencyKey(
        idempotency_key=idempotency_key,
        method=method,
        path=path,
        request_hash=request_hash_value,
        response_status=response_status,
        response_body=response_body,
    )
    db.add(record)
    db.commit()


def enforce_idempotency(
    db: Session,
    *,
    request: Request,
    payload: dict[str, Any],
) -> tuple[str | None, str | None, tuple[dict[str, Any], int] | None]:
    if not settings.ENFORCE_IDEMPOTENCY:
        return None, None, None

    trace_id = getattr(request.state, "trace_id", None)
    idempotency_key = get_idempotency_key(request)
    if not idempotency_key:
        return None, None, ({
            "error": "MISSING_IDEMPOTENCY_KEY",
            "message": "Header Idempotency-Key es requerido",
            "trace_id": trace_id,
        }, 400)

    req_hash = request_hash(payload)
    record = find_idempotency_record(
        db,
        idempotency_key=idempotency_key,
        method=request.method,
        path=request.url.path,
    )
    if record is None:
        return idempotency_key, req_hash, None

    stored_hash = str(record.request_hash)
    if stored_hash != req_hash:
        return idempotency_key, req_hash, ({
            "error": "IDEMPOTENCY_CONFLICT",
            "message": "La clave de idempotencia ya fue usada para otra solicitud",
            "trace_id": trace_id,
        }, 409)

    cached_body = dict(record.response_body or {})
    cached_body["trace_id"] = trace_id
    return idempotency_key, req_hash, (cached_body, int(record.response_status))


def maybe_store_idempotency(
    db: Session,
    *,
    request: Request,
    idempotency_key: str | None,
    req_hash: str | None,
    payload: dict[str, Any],
    status_code: int,
) -> None:
    if not settings.ENFORCE_IDEMPOTENCY or not idempotency_key or not req_hash:
        return
    if 200 <= status_code < 500:
        save_idempotency_record(
            db,
            idempotency_key=idempotency_key,
            method=request.method,
            path=request.url.path,
            request_hash_value=req_hash,
            response_status=status_code,
            response_body=payload,
        )
