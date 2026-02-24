"""Read/query routes for shopping carts."""

from __future__ import annotations

from uuid import UUID

from flask import jsonify

from infrastructure.security.auth import require_auth

from .blueprint import carts_bp
from .common import cart_to_response, get_cart_service, handle_error


@carts_bp.route("/carts/<cart_id>", methods=["GET"])
@require_auth
def get_cart(cart_id: str):
    """Get cart details by id."""
    try:
        cart_uuid = UUID(cart_id)
        service = get_cart_service()
        cart = service.get_cart(cart_uuid)
        return jsonify(cart_to_response(cart)), 200
    except Exception as exc:
        return handle_error(exc)


@carts_bp.route("/carts/<cart_id>/prices", methods=["GET"])
@require_auth
def calculate_prices(cart_id: str):
    """Recalculate taxes and totals for a cart."""
    try:
        cart_uuid = UUID(cart_id)
        service = get_cart_service()
        cart = service.calculate_prices(cart_uuid)
        return jsonify(cart_to_response(cart)), 200
    except Exception as exc:
        return handle_error(exc)

