"""Helpers compartidos para configuracion de CORS."""

from __future__ import annotations

from typing import Iterable


def split_csv(raw_value: str) -> list[str]:
    return [item.strip() for item in raw_value.split(",") if item.strip()]


def resolve_cors_origins(raw_value: str, *, default: Iterable[str] = ()) -> list[str]:
    return split_csv(raw_value) or list(default)
