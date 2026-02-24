"""Shared helpers for cart route modules."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from flask import jsonify
from pydantic import ValidationError

ROOT_DIR = Path(__file__).resolve().parents[4]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http import parse_json_body as shared_parse_json_body

from application import CartService
from domain import CartItemNotFoundException, CartNotFoundException, DomainException, Money
from infrastructure import SQLAlchemyUnitOfWork, db_config
from infrastructure.security.auth import get_trace_id


def get_cart_service() -> CartService:
    """Factory to build CartService with UnitOfWork."""
    uow = SQLAlchemyUnitOfWork(db_config.SessionLocal)
    return CartService(uow)


def parse_json_body(*, required: bool) -> dict[str, Any]:
    """Parse and validate JSON body shape."""
    data, error = shared_parse_json_body(
        required=required,
        error_code="INVALID_INPUT",
        invalid_json_message="El cuerpo debe ser un JSON valido",
        invalid_type_message="El cuerpo JSON debe ser un objeto",
        include_trace_id=False,
    )
    if error:
        payload, _status_code = error
        raise ValueError(payload["message"])
    return data


def money_to_response(money: Money) -> dict[str, str]:
    """Serialize Money with two decimal places."""
    return {"amount": f"{money.amount:.2f}", "currency": money.currency}


def cart_to_response(cart) -> dict[str, Any]:
    """Convert Cart entity to API response dict."""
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


def handle_error(error: Exception):
    """Map known exceptions into stable JSON HTTP responses."""
    base = {"trace_id": get_trace_id()}

    if isinstance(error, ValidationError):
        return (
            jsonify(
                {
                    **base,
                    "code": "VALIDATION_ERROR",
                    "message": "Error de validacion",
                    "details": error.errors(),
                }
            ),
            400,
        )

    if isinstance(error, CartNotFoundException):
        return jsonify({**base, "code": error.code, "message": error.message}), 404

    if isinstance(error, CartItemNotFoundException):
        return jsonify({**base, "code": error.code, "message": error.message}), 404

    if isinstance(error, DomainException):
        return jsonify({**base, "code": error.code, "message": error.message}), 400

    if isinstance(error, ValueError):
        return (
            jsonify({**base, "code": "INVALID_INPUT", "message": str(error)}),
            400,
        )

    return (
        jsonify(
            {
                **base,
                "code": "INTERNAL_ERROR",
                "message": "Error interno del servidor",
            }
        ),
        500,
    )
