"""Shared parsers for notification query params."""

from __future__ import annotations

from datetime import datetime
import sys
from pathlib import Path

from flask import request

ROOT_DIR = Path(__file__).resolve().parents[4]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http import parse_int_query_param as shared_parse_int_query_param


def parse_iso_datetime_param(param_name: str):
    """Parse ISO datetime query parameter, returning None when invalid/missing."""
    raw_value = request.args.get(param_name)
    if raw_value is None:
        return None
    try:
        return datetime.fromisoformat(raw_value)
    except ValueError:
        return None


def parse_int_query_param(param_name: str, default: int, min_value: int):
    """Parse integer query param and enforce minimum value."""
    value, error = shared_parse_int_query_param(
        param_name,
        default=default,
        min_value=min_value,
    )
    if error is None:
        return value, None
    if "numero entero" in error:
        return None, f"Invalid {param_name}: must be an integer"
    if ">=" in error:
        return None, f"Invalid {param_name}: must be >= {min_value}"
    return None, f"Invalid {param_name}"
