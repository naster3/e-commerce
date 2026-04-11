"""Fachada principal del router de catalogo."""

from __future__ import annotations

from fastapi import APIRouter

try:
    from .collection import register_collection_routes
    from .item import register_item_routes
except ImportError:
    from sanity_services.fastapi.routes.collection import register_collection_routes
    from sanity_services.fastapi.routes.item import register_item_routes


def create_catalog_router(
    *,
    product_service,
    validator,
    sanity_service,
    logger,
    debug_query_enabled: bool | None = None,
    debug_enabled: bool | None = None,
) -> APIRouter:
    if debug_query_enabled is None:
        debug_query_enabled = bool(debug_enabled)

    router = APIRouter(prefix="/api/products", tags=["catalog"])
    register_collection_routes(
        router,
        product_service=product_service,
        validator=validator,
        sanity_service=sanity_service,
        logger=logger,
        debug_query_enabled=debug_query_enabled,
    )
    register_item_routes(
        router,
        product_service=product_service,
        validator=validator,
        logger=logger,
    )
    return router
