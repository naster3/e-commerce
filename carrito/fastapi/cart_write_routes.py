"""Rutas mutantes del servicio de carrito."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from carrito.schemas import CartCreateSchema, CartItemCreateSchema, CartItemUpdateSchema, MergeCartsSchema

from .cart_route_utils import parse_uuid


def register_write_routes(
    router: APIRouter,
    *,
    get_cart_service,
    require_auth,
    cart_to_response,
    handle_error,
    parse_json_body,
) -> None:
    @router.post("/carts")
    async def create_cart(request: Request, _user=Depends(require_auth)):
        try:
            data = await parse_json_body(request, required=False)
            schema = CartCreateSchema(**data)
            cart = get_cart_service().create_cart(user_id=schema.user_id, currency=schema.currency)
            return JSONResponse(status_code=201, content=cart_to_response(cart))
        except Exception as exc:
            return handle_error(exc, getattr(request.state, "trace_id", None))

    @router.post("/carts/{cart_id}/items")
    async def add_item(cart_id: str, request: Request, _user=Depends(require_auth)):
        try:
            data = await parse_json_body(request, required=True)
            schema = CartItemCreateSchema(**data)
            cart = get_cart_service().add_item_to_cart(
                cart_id=parse_uuid(cart_id),
                sku=schema.sku,
                name=schema.name,
                qty=schema.qty,
                unit_price=schema.unit_price,
                metadata=schema.metadata,
            )
            return cart_to_response(cart)
        except Exception as exc:
            return handle_error(exc, getattr(request.state, "trace_id", None))

    @router.patch("/carts/{cart_id}/items/{item_id}")
    async def update_item(cart_id: str, item_id: str, request: Request, _user=Depends(require_auth)):
        try:
            data = await parse_json_body(request, required=True)
            schema = CartItemUpdateSchema(**data)
            cart = get_cart_service().update_item_quantity(
                parse_uuid(cart_id),
                parse_uuid(item_id),
                schema.qty,
            )
            return cart_to_response(cart)
        except Exception as exc:
            return handle_error(exc, getattr(request.state, "trace_id", None))

    @router.delete("/carts/{cart_id}/items/{item_id}")
    async def remove_item(cart_id: str, item_id: str, request: Request, _user=Depends(require_auth)):
        try:
            cart = get_cart_service().remove_item_from_cart(parse_uuid(cart_id), parse_uuid(item_id))
            return cart_to_response(cart)
        except Exception as exc:
            return handle_error(exc, getattr(request.state, "trace_id", None))

    @router.post("/carts/{cart_id}/merge")
    async def merge_carts(cart_id: str, request: Request, _user=Depends(require_auth)):
        try:
            data = await parse_json_body(request, required=True)
            schema = MergeCartsSchema(**data)
            cart = get_cart_service().merge_carts(parse_uuid(cart_id), schema.source_cart_id)
            return cart_to_response(cart)
        except Exception as exc:
            return handle_error(exc, getattr(request.state, "trace_id", None))

    @router.post("/carts/{cart_id}/checkout")
    async def checkout(cart_id: str, request: Request, _user=Depends(require_auth)):
        try:
            cart = get_cart_service().checkout(parse_uuid(cart_id))
            return cart_to_response(cart)
        except Exception as exc:
            return handle_error(exc, getattr(request.state, "trace_id", None))
