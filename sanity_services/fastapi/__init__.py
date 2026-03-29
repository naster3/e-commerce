"""FastAPI package for the catalog service."""

from .app import app, create_app, product_service

__all__ = ["app", "create_app", "product_service"]
