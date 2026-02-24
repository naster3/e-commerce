"""Write/command routes for shopping carts."""

from __future__ import annotations

from uuid import UUID

from flask import jsonify

from infrastructure.security.auth import require_auth
from schemas import CartCreateSchema, CartItemCreateSchema, CartItemUpdateSchema, MergeCartsSchema

from .blueprint import carts_bp
from .common import cart_to_response, get_cart_service, handle_error, parse_json_body


@carts_bp.route("/carts", methods=["POST"])
@require_auth
def create_cart():
    """Create a new shopping cart."""
    try:
        data = parse_json_body(required=False)
        schema = CartCreateSchema(**data)

        service = get_cart_service()
        cart = service.create_cart(user_id=schema.user_id, currency=schema.currency)
        return jsonify(cart_to_response(cart)), 201
    except Exception as exc:
        return handle_error(exc)


@carts_bp.route("/carts/<cart_id>/items", methods=["POST"])
@require_auth
def add_item(cart_id: str):
    """Add an item to a cart."""
    try:
        cart_uuid = UUID(cart_id)
        data = parse_json_body(required=True)
        schema = CartItemCreateSchema(**data)

        service = get_cart_service()
        cart = service.add_item_to_cart(
            cart_id=cart_uuid,
            sku=schema.sku,
            name=schema.name,
            qty=schema.qty,
            unit_price=schema.unit_price,
            metadata=schema.metadata,
        )

        return jsonify(cart_to_response(cart)), 200
    except Exception as exc:
        return handle_error(exc)


@carts_bp.route("/carts/<cart_id>/items/<item_id>", methods=["PATCH"])
@require_auth
def update_item(cart_id: str, item_id: str):
    """Update item quantity in a cart."""
    try:
        cart_uuid = UUID(cart_id)
        item_uuid = UUID(item_id)
        data = parse_json_body(required=True)
        schema = CartItemUpdateSchema(**data)

        service = get_cart_service()
        cart = service.update_item_quantity(cart_uuid, item_uuid, schema.qty)
        return jsonify(cart_to_response(cart)), 200
    except Exception as exc:
        return handle_error(exc)


@carts_bp.route("/carts/<cart_id>/items/<item_id>", methods=["DELETE"])
@require_auth
def remove_item(cart_id: str, item_id: str):
    """Remove an item from a cart."""
    try:
        cart_uuid = UUID(cart_id)
        item_uuid = UUID(item_id)

        service = get_cart_service()
        cart = service.remove_item_from_cart(cart_uuid, item_uuid)
        return jsonify(cart_to_response(cart)), 200
    except Exception as exc:
        return handle_error(exc)


@carts_bp.route("/carts/<cart_id>/merge", methods=["POST"])
@require_auth
def merge_carts(cart_id: str):
    """Merge source cart into target cart."""
    try:
        target_cart_id = UUID(cart_id)
        data = parse_json_body(required=True)
        schema = MergeCartsSchema(**data)

        service = get_cart_service()
        cart = service.merge_carts(target_cart_id, schema.source_cart_id)
        return jsonify(cart_to_response(cart)), 200
    except Exception as exc:
        return handle_error(exc)


@carts_bp.route("/carts/<cart_id>/checkout", methods=["POST"])
@require_auth
def checkout(cart_id: str):
    """Checkout a cart."""
    try:
        cart_uuid = UUID(cart_id)
        service = get_cart_service()
        cart = service.checkout(cart_uuid)
        return jsonify(cart_to_response(cart)), 200
    except Exception as exc:
        return handle_error(exc)

