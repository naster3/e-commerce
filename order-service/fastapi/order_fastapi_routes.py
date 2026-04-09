"""Facade del router de ordenes.

Este modulo conserva el punto de entrada historico `create_orders_router`
pero delega el registro real de endpoints a archivos mas pequenos.
"""

from __future__ import annotations

from fastapi import APIRouter

from order_fastapi_mutations import register_order_mutation_routes
from order_fastapi_queries import register_order_query_routes


def create_orders_router(
    *,
    require_auth,
    require_internal_roles,
    get_order_service,
    get_logger,
    create_session,
    create_uow,
) -> APIRouter:
    """Construye el router publico del servicio de ordenes."""

    router = APIRouter(prefix="/api/v1/orders", tags=["orders"])

    register_order_mutation_routes(
        router,
        require_auth=require_auth,
        get_order_service=get_order_service,
        get_logger=get_logger,
        create_session=create_session,
        create_uow=create_uow,
    )
    register_order_query_routes(
        router,
        require_auth=require_auth,
        require_internal_roles=require_internal_roles,
        get_order_service=get_order_service,
        create_session=create_session,
    )

    return router
