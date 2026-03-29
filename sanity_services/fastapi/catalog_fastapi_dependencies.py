"""Shared FastAPI dependencies for the catalog service."""

from __future__ import annotations

from sanity_services.application.services.product_service import ProductService
from sanity_services.domain.validators.product_validator import ProductValidator
from sanity_services.infrastructure.sanity.client import sanity_service


product_service = ProductService(sanity_service)
validator = ProductValidator()
