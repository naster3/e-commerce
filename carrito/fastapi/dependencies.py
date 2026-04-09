"""Shared FastAPI dependencies for the shopping cart service."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from carrito.application import CartService
from carrito.domain import CartItemNotFoundException, CartNotFoundException, DomainException
from carrito.infrastructure import SQLAlchemyUnitOfWork, db_config
from carrito.infrastructure.security.auth import _auth as cart_auth
from shared.http import (
    error_response,
    internal_error_response,
    parse_json_object,
    validation_error_response,
    value_error_response,
)
from shared.security.asgi import build_auth_dependencies


logger = logging.getLogger(__name__)
require_auth = build_auth_dependencies(
    cart_auth,
    unauthorized_message="Autenticacion requerida",
).require_auth


def get_cart_service() -> CartService:
    uow = SQLAlchemyUnitOfWork(db_config.SessionLocal)
    return CartService(uow)


def money_to_response(money) -> dict[str, str]:
    return {"amount": f"{money.amount:.2f}", "currency": money.currency}


def cart_to_response(cart) -> dict[str, Any]:
    items = [
        {
            "id": str(item.id),
            "sku": str(item.sku),
            "name": item.name,
            "qty": item.qty,
            "unit_price": money_to_response(item.unit_price),
            "total": money_to_response(item.total),
            "metadata": item.metadata,
        }
        for item in cart.items
    ]
    return {
        "id": str(cart.id),
        "user_id": cart.user_id,
        "currency": cart.currency,
        "items": items,
        "subtotal": money_to_response(cart.subtotal),
        "discount_total": money_to_response(cart.discount_total),
        "tax_total": money_to_response(cart.tax_total),
        "shipping_total": money_to_response(cart.shipping_total),
        "grand_total": money_to_response(cart.grand_total),
        "status": cart.status.value,
        "items_count": len(cart.items),
        "created_at": cart.created_at.isoformat(),
        "updated_at": cart.updated_at.isoformat(),
    }


def handle_error(error: Exception, trace_id: str | None = None) -> JSONResponse:
    if isinstance(error, ValidationError):
        return validation_error_response(
            error,
            trace_id=trace_id,
            message="Error de validacion",
            field_name="code",
        )

    if isinstance(error, (CartNotFoundException, CartItemNotFoundException)):
        return error_response(error=error.code, message=error.message, status_code=404, trace_id=trace_id, field_name="code")

    if isinstance(error, DomainException):
        return error_response(error=error.code, message=error.message, status_code=400, trace_id=trace_id, field_name="code")

    if isinstance(error, ValueError):
        return value_error_response(error, trace_id=trace_id, field_name="code")

    logger.error("Unhandled cart FastAPI error: %s", error, exc_info=True)
    return internal_error_response(trace_id=trace_id, field_name="code")


async def parse_json_body(request: Request, *, required: bool) -> dict[str, Any]:
    try:
        return await parse_json_object(
            request,
            required=required,
            missing_message="El cuerpo es requerido",
        )
    except ValueError as exc:
        raise ValueError(str(exc)) from exc
