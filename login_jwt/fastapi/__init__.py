"""FastAPI implementation package for the auth service.

The package is split in two layers:
- ``fastapi.api``: HTTP-facing composition and routers
- ``fastapi`` root: shared auth infrastructure, schemas and services
"""

from .api.app import create_app

__all__ = ["create_app"]
