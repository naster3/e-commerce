"""Modular cart routes package."""

from .blueprint import carts_bp

# Route registration side effects.
from . import commands as _commands  # noqa: F401
from . import queries as _queries  # noqa: F401

__all__ = ["carts_bp"]

