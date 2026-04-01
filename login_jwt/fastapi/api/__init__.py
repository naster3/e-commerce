"""FastAPI API surface for the auth service.

This package contains HTTP-facing composition only:
- app factory
- routers

Infrastructure and business logic remain one level above in ``fastapi/`` so
tests and services can import them without traversing HTTP-specific modules.
"""

from .app import create_app

__all__ = ["create_app"]

