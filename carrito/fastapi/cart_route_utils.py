"""Helpers compartidos para las rutas del carrito."""

from __future__ import annotations

from uuid import UUID


def parse_uuid(value: str) -> UUID:
    return UUID(value)
