"""Shopping cart FastAPI routes."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from shooping.schemas import CartCreateSchema, CartItemCreateSchema, CartItemUpdateSchema, MergeCartsSchema


def create_cart_router(
    *,
    get_cart_service,
    require_auth,
    cart_to_response,
    handle_error,
    parse_json_body,
) -> APIRouter:
    router = APIRouter(prefix="/api/v1", tags=["cart"])

    @router.get("/health")
    async def health_check():
        return {
            "status": "healthy",
            "version": "1.0.0",
            "timestamp": datetime.now(UTC).isoformat(),
        }

    @router.post("/carts")
    async def create_cart(request: Request, _user=Depends(require_auth)):
        try:
            data = await parse_json_body(request, required=False)
            schema = CartCreateSchema(**data)
            cart = get_cart_service().create_cart(user_id=schema.user_id, currency=schema.currency)
            return JSONResponse(status_code=201, content=cart_to_response(cart))
        except Exception as exc:
            return handle_error(exc, getattr(request.state, "trace_id", None))

    @router.get("/carts/{cart_id}")
    async def get_cart(cart_id: str, request: Request, _user=Depends(require_auth)):
        try:
            cart_uuid = UUID(cart_id)
            cart = get_cart_service().get_cart(cart_uuid)
            return cart_to_response(cart)
        except Exception as exc:
            return handle_error(exc, getattr(request.state, "trace_id", None))

    @router.post("/carts/{cart_id}/items")
    async def add_item(cart_id: str, request: Request, _user=Depends(require_auth)):
        try:
            cart_uuid = UUID(cart_id)
            data = await parse_json_body(request, required=True)
            schema = CartItemCreateSchema(**data)
            cart = get_cart_service().add_item_to_cart(
                cart_id=cart_uuid,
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
            cart_uuid = UUID(cart_id)
            item_uuid = UUID(item_id)
            data = await parse_json_body(request, required=True)
            schema = CartItemUpdateSchema(**data)
            cart = get_cart_service().update_item_quantity(cart_uuid, item_uuid, schema.qty)
            return cart_to_response(cart)
        except Exception as exc:
            return handle_error(exc, getattr(request.state, "trace_id", None))

    @router.delete("/carts/{cart_id}/items/{item_id}")
    async def remove_item(cart_id: str, item_id: str, request: Request, _user=Depends(require_auth)):
        try:
            cart_uuid = UUID(cart_id)
            item_uuid = UUID(item_id)
            cart = get_cart_service().remove_item_from_cart(cart_uuid, item_uuid)
            return cart_to_response(cart)
        except Exception as exc:
            return handle_error(exc, getattr(request.state, "trace_id", None))

    @router.post("/carts/{cart_id}/merge")
    async def merge_carts(cart_id: str, request: Request, _user=Depends(require_auth)):
        try:
            target_cart_id = UUID(cart_id)
            data = await parse_json_body(request, required=True)
            schema = MergeCartsSchema(**data)
            cart = get_cart_service().merge_carts(target_cart_id, schema.source_cart_id)
            return cart_to_response(cart)
        except Exception as exc:
            return handle_error(exc, getattr(request.state, "trace_id", None))

    @router.get("/carts/{cart_id}/prices")
    async def calculate_prices(cart_id: str, request: Request, _user=Depends(require_auth)):
        try:
            cart_uuid = UUID(cart_id)
            cart = get_cart_service().calculate_prices(cart_uuid)
            return cart_to_response(cart)
        except Exception as exc:
            return handle_error(exc, getattr(request.state, "trace_id", None))

    @router.post("/carts/{cart_id}/checkout")
    async def checkout(cart_id: str, request: Request, _user=Depends(require_auth)):
        try:
            cart_uuid = UUID(cart_id)
            cart = get_cart_service().checkout(cart_uuid)
            return cart_to_response(cart)
        except Exception as exc:
            return handle_error(exc, getattr(request.state, "trace_id", None))

    return router
