"""Shared helpers for the notification FastAPI service."""

from __future__ import annotations

from datetime import datetime


def parse_iso_datetime_param(raw_value: str | None):
    if raw_value is None:
        return None
    try:
        return datetime.fromisoformat(raw_value)
    except ValueError:
        return None


def parse_int_query_param(raw_value: str | None, *, default: int, min_value: int):
    if raw_value in (None, ""):
        return default, None
    try:
        value = int(raw_value)
    except ValueError:
        return None, "must be an integer"
    if value < min_value:
        return None, f"must be >= {min_value}"
    return value, None
