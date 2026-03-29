"""Compatibility entrypoint for the native FastAPI catalog service."""

from __future__ import annotations

from sanity_services.fastapi import app, create_app, product_service

__all__ = ["app", "create_app", "product_service"]
