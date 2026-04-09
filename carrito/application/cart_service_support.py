"""Helpers de soporte para el servicio de carrito."""

from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from ..domain import CartItemNotFoundException, CartNotFoundException, Money
from ..domain.events import CartCheckedOut, CartCreated, CartUpdated
from ..infrastructure.message_bus import message_bus


def load_cart(uow, cart_id: UUID):
    cart = uow.carts.find_by_id(cart_id)
    if not cart:
        raise CartNotFoundException(str(cart_id))
    return cart


def load_cart_with_item(uow, cart_id: UUID, item_id: UUID):
    cart = load_cart(uow, cart_id)
    item = cart.find_item_by_id(item_id)
    if not item:
        raise CartItemNotFoundException(str(item_id))
    return cart, item


def save_cart(uow, cart):
    cart = uow.carts.save(cart)
    uow.commit()
    return cart


def publish_cart_created(cart) -> None:
    message_bus.publish(
        CartCreated(
            cart_id=cart.id,
            user_id=cart.user_id,
            currency=cart.currency,
        )
    )


def publish_cart_updated(cart, *, action: str, details: dict) -> None:
    message_bus.publish(
        CartUpdated(
            cart_id=cart.id,
            user_id=cart.user_id,
            action=action,
            details=details,
        )
    )


def publish_cart_checked_out(cart) -> None:
    message_bus.publish(
        CartCheckedOut(
            cart_id=cart.id,
            user_id=cart.user_id,
            grand_total=str(cart.grand_total.amount),
            items_count=len(cart.items),
        )
    )


def apply_cart_tax(cart, *, tax_rate: Decimal) -> None:
    cart.tax_total = Money(cart.subtotal.amount * tax_rate, cart.currency)
