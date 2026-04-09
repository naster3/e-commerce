"""Helpers de parsing para las rutas de catalogo."""

from __future__ import annotations

from fastapi import Request


def parse_float(request: Request, key: str) -> float | None:
    raw = request.query_params.get(key)
    if raw in (None, ""):
        return None
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"El parametro '{key}' debe ser numerico") from exc


def parse_int(request: Request, key: str, *, default: int | None = None) -> int | None:
    raw = request.query_params.get(key)
    if raw in (None, ""):
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"El parametro '{key}' debe ser un entero valido") from exc
