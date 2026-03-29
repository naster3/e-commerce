"""Shared FastAPI dependencies for the shopping cart service."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from shooping.application import CartService
from shooping.domain import CartItemNotFoundException, CartNotFoundException, DomainException
from shooping.infrastructure import SQLAlchemyUnitOfWork, db_config
from shooping.infrastructure.security.auth import _auth as cart_auth
from shared.security.asgi import require_auth_dependency


logger = logging.getLogger(__name__)
require_auth = require_auth_dependency(cart_auth, unauthorized_message="Autenticacion requerida")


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
    base: dict[str, Any] = {}
    if trace_id:
        base["trace_id"] = trace_id

    if isinstance(error, ValidationError):
        return JSONResponse(
            status_code=400,
            content={
                **base,
                "code": "VALIDATION_ERROR",
                "message": "Error de validacion",
                "details": error.errors(),
            },
        )

    if isinstance(error, (CartNotFoundException, CartItemNotFoundException)):
        return JSONResponse(status_code=404, content={**base, "code": error.code, "message": error.message})

    if isinstance(error, DomainException):
        return JSONResponse(status_code=400, content={**base, "code": error.code, "message": error.message})

    if isinstance(error, ValueError):
        return JSONResponse(status_code=400, content={**base, "code": "INVALID_INPUT", "message": str(error)})

    logger.error("Unhandled cart FastAPI error: %s", error, exc_info=True)
    return JSONResponse(
        status_code=500,
        content={**base, "code": "INTERNAL_ERROR", "message": "Error interno del servidor"},
    )


async def parse_json_body(request: Request, *, required: bool) -> dict[str, Any]:
    if not required and not request.headers.get("content-length"):
        return {}

    try:
        payload = await request.json()
    except Exception as exc:
        raise ValueError("El cuerpo debe ser un JSON valido") from exc

    if payload is None:
        if required:
            raise ValueError("El cuerpo es requerido")
        return {}
    if not isinstance(payload, dict):
        raise ValueError("El cuerpo JSON debe ser un objeto")
    return payload
