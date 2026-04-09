"""Helpers compartidos de la capa HTTP del servicio."""

from __future__ import annotations

from datetime import datetime

from shared.http import parse_int_query_value


def parse_iso_datetime_param(raw_value: str | None):
    if raw_value is None:
        return None
    try:
        return datetime.fromisoformat(raw_value)
    except ValueError:
        return None


def parse_int_query_param(raw_value: str | None, *, default: int, min_value: int):
    return parse_int_query_value(
        raw_value,
        default=default,
        min_value=min_value,
        invalid_message="must be an integer",
        min_message_template="must be >= {min_value}",
    )
