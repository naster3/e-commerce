"""Dependencies and helpers for native FastAPI payment service."""

from __future__ import annotations

from typing import Any, cast

from fastapi import Request
from sqlalchemy.orm import Session

from ..config import settings
from ..models import IdempotencyKey
from ..utils import database as database_utils
from ..utils.auth import _auth as payment_auth
from shared.http import (
    JsonBodyError,
    get_idempotency_key,
    idempotency_conflict_payload,
    missing_idempotency_payload,
    parse_int_query_value,
    parse_json_object,
    request_hash,
)
from shared.security.asgi import build_auth_dependencies

require_auth = build_auth_dependencies(
    payment_auth,
    unauthorized_message="Autenticacion requerida",
).require_auth


def get_db():
    session = database_utils.SessionLocal()
    try:
        yield session
    finally:
        session.close()


async def parse_json_body(request: Request, *, required: bool) -> tuple[dict[str, Any] | None, tuple[dict[str, Any], int] | None]:
    try:
        data = await parse_json_object(request, required=required)
    except JsonBodyError as exc:
        return None, ({
            "error": "INVALID_JSON",
            "message": str(exc),
            "trace_id": getattr(request.state, "trace_id", None),
        }, 400)
    return data, None


def parse_int_query_param(raw_value: str | None, *, default: int, min_value: int = 0, max_value: int | None = None):
    return parse_int_query_value(
        raw_value,
        default=default,
        min_value=min_value,
        max_value=max_value,
        invalid_message="El parametro debe ser un entero valido",
        min_message_template="El parametro debe ser >= {min_value}",
        max_message_template="El parametro debe ser <= {max_value}",
    )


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
        return None, None, (
            missing_idempotency_payload(error="MISSING_IDEMPOTENCY_KEY", trace_id=trace_id),
            400,
        )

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
        return idempotency_key, req_hash, (
            idempotency_conflict_payload(error="IDEMPOTENCY_CONFLICT", trace_id=trace_id),
            409,
        )

    cached_response_body = cast(Any, record.response_body)
    cached_body = dict(cached_response_body or {})
    cached_body["trace_id"] = trace_id
    cached_status = cast(Any, record.response_status)
    return idempotency_key, req_hash, (cached_body, int(cached_status))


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
