# MIT License - Shopping Cart Service
"""Servicios de aplicacion para el carrito de compras."""

from __future__ import annotations

from decimal import Decimal
from typing import Optional
from uuid import UUID

from .cart_service_support import (
    apply_cart_tax,
    load_cart,
    load_cart_with_item,
    publish_cart_checked_out,
    publish_cart_created,
    publish_cart_updated,
    save_cart,
)
from ..domain import Cart, CartItem, CartStatus, Money, SKU
from ..infrastructure import UnitOfWork
from ..infrastructure.cache import cache_client


class CartService:
    """Servicio de aplicacion para operaciones del carrito."""

    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    def create_cart(self, user_id: Optional[str] = None, currency: str = "DOP") -> Cart:
        """Crea un nuevo carrito."""
        with self.uow:
            cart = Cart(user_id=user_id, currency=currency)
            cart = save_cart(self.uow, cart)
            publish_cart_created(cart)
            return cart

    def get_cart(self, cart_id: UUID) -> Cart:
        """Obtiene un carrito por ID."""
        cache_key = f"cart:{cart_id}"
        cached = cache_client.get(cache_key)
        if cached:
            # La reconstruccion desde cache sigue pendiente, por eso siempre caemos a BD.
            pass

        with self.uow:
            return load_cart(self.uow, cart_id)

    def add_item_to_cart(
        self,
        cart_id: UUID,
        sku: str,
        name: str,
        qty: int,
        unit_price: Decimal,
        currency: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> Cart:
        """Agrega un item al carrito."""
        with self.uow:
            cart = load_cart(self.uow, cart_id)

            # El item siempre debe respetar la moneda real del carrito.
            item_currency = cart.currency
            item = CartItem(
                sku=SKU(sku),
                name=name,
                qty=qty,
                unit_price=Money(unit_price, item_currency),
                metadata=metadata or {},
            )

            cart.add_item(item)
            cart = save_cart(self.uow, cart)
            publish_cart_updated(cart, action="item_added", details={"sku": sku, "qty": qty})
            return cart

    def update_item_quantity(self, cart_id: UUID, item_id: UUID, new_qty: int) -> Cart:
        """Actualiza la cantidad de un item."""
        with self.uow:
            cart, item = load_cart_with_item(self.uow, cart_id, item_id)
            old_qty = item.qty
            item.update_quantity(new_qty)
            cart = save_cart(self.uow, cart)
            publish_cart_updated(
                cart,
                action="item_updated",
                details={"item_id": str(item_id), "old_qty": old_qty, "new_qty": new_qty},
            )
            return cart

    def remove_item_from_cart(self, cart_id: UUID, item_id: UUID) -> Cart:
        """Elimina un item del carrito."""
        with self.uow:
            cart, _item = load_cart_with_item(self.uow, cart_id, item_id)
            cart.remove_item(item_id)
            cart = save_cart(self.uow, cart)
            publish_cart_updated(cart, action="item_removed", details={"item_id": str(item_id)})
            return cart

    def merge_carts(self, target_cart_id: UUID, source_cart_id: UUID) -> Cart:
        """Fusiona dos carritos, util al iniciar sesion."""
        with self.uow:
            target_cart = load_cart(self.uow, target_cart_id)
            source_cart = load_cart(self.uow, source_cart_id)

            target_cart.merge_with(source_cart)
            source_cart.status = CartStatus.MERGED

            self.uow.carts.save(target_cart)
            self.uow.carts.save(source_cart)
            self.uow.commit()

            publish_cart_updated(target_cart, action="merged", details={"source_cart_id": str(source_cart_id)})
            return target_cart

    def calculate_prices(self, cart_id: UUID) -> Cart:
        """Recalcula impuestos y totales del carrito."""
        with self.uow:
            cart = load_cart(self.uow, cart_id)
            apply_cart_tax(cart, tax_rate=Decimal("0.18"))
            cart = save_cart(self.uow, cart)
            return cart

    def checkout(self, cart_id: UUID) -> Cart:
        """Procesa el checkout del carrito."""
        with self.uow:
            cart = load_cart(self.uow, cart_id)
            if not cart.can_checkout():
                raise ValueError("El carrito no puede proceder a checkout")

            cart.mark_as_checked_out()
            cart = save_cart(self.uow, cart)
            publish_cart_checked_out(cart)
            return cart

    def get_or_create_cart_for_user(self, user_id: str) -> Cart:
        """Obtiene el carrito activo de un usuario o crea uno nuevo."""
        with self.uow:
            cart = self.uow.carts.find_by_user_id(user_id, CartStatus.ACTIVE)
            if cart:
                return cart

            cart = Cart(user_id=user_id)
            cart = save_cart(self.uow, cart)
            publish_cart_created(cart)
            return cart
