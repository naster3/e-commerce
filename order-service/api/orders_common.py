"""Shared request parsing helpers for orders API."""

from __future__ import annotations

import sys
from pathlib import Path

from flask import request

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http import (
    parse_int_query_param as shared_parse_int_query_param,
    parse_json_body as shared_parse_json_body,
)


def get_idempotency_key():
    """Get idempotency key from request headers."""
    return request.headers.get("Idempotency-Key")


def is_idempotency_conflict(exc: ValueError) -> bool:
    message = str(exc).lower()
    return "idempotencia" in message or "idempotency" in message


def parse_positive_int_query_param(
    name: str,
    *,
    default: int,
    min_value: int = 1,
    max_value: int | None = None,
):
    return shared_parse_int_query_param(
        name,
        default=default,
        min_value=min_value,
        max_value=max_value,
    )


def parse_json_body(*, required: bool):
    """
    Parse request JSON body.
    Returns (data, error_response) where error_response is (payload, status).
    """
    data, error = shared_parse_json_body(
        required=required,
        error_code="InvalidJSON",
        invalid_json_message="El cuerpo debe ser un JSON valido",
        invalid_type_message="El cuerpo JSON debe ser un objeto",
        include_trace_id=False,
    )
    return data, error
