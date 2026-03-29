# MIT License - Shopping Cart Service
"""
Servicios de aplicación (Use Cases) para el carrito de compras.
"""
from decimal import Decimal
from typing import Optional
from uuid import UUID

from ..domain import (
    Cart,
    CartItem,
    CartStatus,
    Money,
    SKU,
    CartNotFoundException,
    CartItemNotFoundException,
)
from ..domain.events import CartCheckedOut, CartCreated, CartUpdated
from ..infrastructure import UnitOfWork
from ..infrastructure.cache import cache_client
from ..infrastructure.message_bus import message_bus


class CartService:
    """Servicio de aplicación para operaciones de carrito"""
    
    def __init__(self, uow: UnitOfWork):
        self.uow = uow
    
    def create_cart(self, user_id: Optional[str] = None, currency: str = "DOP") -> Cart:
        """Crea un nuevo carrito"""
        with self.uow:
            cart = Cart(user_id=user_id, currency=currency)
            cart = self.uow.carts.save(cart)
            self.uow.commit()
            
            # Publicar evento
            message_bus.publish(CartCreated(
                cart_id=cart.id,
                user_id=cart.user_id,
                currency=cart.currency
            ))
            
            return cart
    
    def get_cart(self, cart_id: UUID) -> Cart:
        """Obtiene un carrito por ID"""
        # Intentar obtener del cache
        cache_key = f"cart:{cart_id}"
        cached = cache_client.get(cache_key)
        
        if cached:
            # Reconstruir cart desde cache (simplificado)
            pass  # Por ahora, siempre consultar BD
        
        with self.uow:
            cart = self.uow.carts.find_by_id(cart_id)
            if not cart:
                raise CartNotFoundException(str(cart_id))
            return cart
    
    def add_item_to_cart(
        self,
        cart_id: UUID,
        sku: str,
        name: str,
        qty: int,
        unit_price: Decimal,
        currency: Optional[str] = None,
        metadata: Optional[dict] = None
    ) -> Cart:
        """Agrega un item al carrito"""
        with self.uow:
            cart = self.uow.carts.find_by_id(cart_id)
            if not cart:
                raise CartNotFoundException(str(cart_id))

            # El item siempre debe respetar la moneda real del carrito.
            item_currency = cart.currency
            item = CartItem(
                sku=SKU(sku),
                name=name,
                qty=qty,
                unit_price=Money(unit_price, item_currency),
                metadata=metadata or {}
            )
            
            cart.add_item(item)
            cart = self.uow.carts.save(cart)
            self.uow.commit()
            
            # Publicar evento
            message_bus.publish(CartUpdated(
                cart_id=cart.id,
                user_id=cart.user_id,
                action="item_added",
                details={"sku": sku, "qty": qty}
            ))
            
            return cart
    
    def update_item_quantity(self, cart_id: UUID, item_id: UUID, new_qty: int) -> Cart:
        """Actualiza la cantidad de un item"""
        with self.uow:
            cart = self.uow.carts.find_by_id(cart_id)
            if not cart:
                raise CartNotFoundException(str(cart_id))
            
            item = cart.find_item_by_id(item_id)
            if not item:
                raise CartItemNotFoundException(str(item_id))
            
            old_qty = item.qty
            item.update_quantity(new_qty)
            cart = self.uow.carts.save(cart)
            self.uow.commit()
            
            # Publicar evento
            message_bus.publish(CartUpdated(
                cart_id=cart.id,
                user_id=cart.user_id,
                action="item_updated",
                details={"item_id": str(item_id), "old_qty": old_qty, "new_qty": new_qty}
            ))
            
            return cart
    
    def remove_item_from_cart(self, cart_id: UUID, item_id: UUID) -> Cart:
        """Elimina un item del carrito"""
        with self.uow:
            cart = self.uow.carts.find_by_id(cart_id)
            if not cart:
                raise CartNotFoundException(str(cart_id))
            
            removed = cart.remove_item(item_id)
            if not removed:
                raise CartItemNotFoundException(str(item_id))
            
            cart = self.uow.carts.save(cart)
            self.uow.commit()
            
            # Publicar evento
            message_bus.publish(CartUpdated(
                cart_id=cart.id,
                user_id=cart.user_id,
                action="item_removed",
                details={"item_id": str(item_id)}
            ))
            
            return cart
    
    def merge_carts(self, target_cart_id: UUID, source_cart_id: UUID) -> Cart:
        """Fusiona dos carritos (útil al hacer login)"""
        with self.uow:
            target_cart = self.uow.carts.find_by_id(target_cart_id)
            source_cart = self.uow.carts.find_by_id(source_cart_id)
            
            if not target_cart:
                raise CartNotFoundException(str(target_cart_id))
            if not source_cart:
                raise CartNotFoundException(str(source_cart_id))
            
            target_cart.merge_with(source_cart)
            
            # Marcar source cart como merged
            source_cart.status = CartStatus.MERGED
            
            self.uow.carts.save(target_cart)
            self.uow.carts.save(source_cart)
            self.uow.commit()
            
            # Publicar evento
            message_bus.publish(CartUpdated(
                cart_id=target_cart.id,
                user_id=target_cart.user_id,
                action="merged",
                details={"source_cart_id": str(source_cart_id)}
            ))
            
            return target_cart
    
    def calculate_prices(self, cart_id: UUID) -> Cart:
        """Recalcula precios, impuestos y totales del carrito"""
        with self.uow:
            cart = self.uow.carts.find_by_id(cart_id)
            if not cart:
                raise CartNotFoundException(str(cart_id))
            
            # Calcular impuestos (ITBIS 18% en República Dominicana)
            # Solo se aplica al subtotal, no al envío
            tax_rate = Decimal("0.18")
            cart.tax_total = Money(
                cart.subtotal.amount * tax_rate,
                cart.currency
            )
            
            cart = self.uow.carts.save(cart)
            self.uow.commit()
            
            return cart
    
    def checkout(self, cart_id: UUID) -> Cart:
        """Procesa el checkout del carrito"""
        with self.uow:
            cart = self.uow.carts.find_by_id(cart_id)
            if not cart:
                raise CartNotFoundException(str(cart_id))
            
            if not cart.can_checkout():
                raise ValueError("El carrito no puede proceder a checkout")
            
            cart.mark_as_checked_out()
            cart = self.uow.carts.save(cart)
            self.uow.commit()
            
            # Publicar evento
            message_bus.publish(CartCheckedOut(
                cart_id=cart.id,
                user_id=cart.user_id,
                grand_total=str(cart.grand_total.amount),
                items_count=len(cart.items)
            ))
            
            return cart
    
    def get_or_create_cart_for_user(self, user_id: str) -> Cart:
        """Obtiene el carrito activo de un usuario o crea uno nuevo"""
        with self.uow:
            cart = self.uow.carts.find_by_user_id(user_id, CartStatus.ACTIVE)
            if cart:
                return cart
            
            # Crear nuevo carrito
            cart = Cart(user_id=user_id)
            cart = self.uow.carts.save(cart)
            self.uow.commit()
            
            message_bus.publish(CartCreated(
                cart_id=cart.id,
                user_id=cart.user_id,
                currency=cart.currency
            ))
            
            return cart
