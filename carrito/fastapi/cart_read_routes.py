"""Rutas de lectura del servicio de carrito."""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Request

from .cart_route_utils import parse_uuid


def register_read_routes(
    router: APIRouter,
    *,
    get_cart_service,
    require_auth,
    cart_to_response,
    handle_error,
) -> None:
    @router.get("/health")
    async def health_check():
        return {
            "status": "healthy",
            "version": "1.0.0",
            "timestamp": datetime.now(UTC).isoformat(),
        }

    @router.get("/carts/{cart_id}")
    async def get_cart(cart_id: str, request: Request, _user=Depends(require_auth)):
        try:
            cart = get_cart_service().get_cart(parse_uuid(cart_id))
            return cart_to_response(cart)
        except Exception as exc:
            return handle_error(exc, getattr(request.state, "trace_id", None))

    @router.get("/carts/{cart_id}/prices")
    async def calculate_prices(cart_id: str, request: Request, _user=Depends(require_auth)):
        try:
            cart = get_cart_service().calculate_prices(parse_uuid(cart_id))
            return cart_to_response(cart)
        except Exception as exc:
            return handle_error(exc, getattr(request.state, "trace_id", None))
