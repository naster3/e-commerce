"""Fachada del router HTTP del carrito."""

from __future__ import annotations

from fastapi import APIRouter

try:
    from .cart_read_routes import register_read_routes
    from .cart_write_routes import register_write_routes
except ImportError:
    from carrito.fastapi.cart_read_routes import register_read_routes
    from carrito.fastapi.cart_write_routes import register_write_routes


def create_cart_router(
    *,
    get_cart_service,
    require_auth,
    cart_to_response,
    handle_error,
    parse_json_body,
) -> APIRouter:
    router = APIRouter(prefix="/api/v1", tags=["cart"])
    register_read_routes(
        router,
        get_cart_service=get_cart_service,
        require_auth=require_auth,
        cart_to_response=cart_to_response,
        handle_error=handle_error,
    )
    register_write_routes(
        router,
        get_cart_service=get_cart_service,
        require_auth=require_auth,
        cart_to_response=cart_to_response,
        handle_error=handle_error,
        parse_json_body=parse_json_body,
    )

    return router
