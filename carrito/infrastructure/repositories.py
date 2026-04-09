# MIT License - Shopping Cart Service
"""
Repositorios para persistencia de entidades.
"""
from abc import ABC, abstractmethod
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any, List, Optional
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from ..domain import Cart, CartItem, CartStatus, Money, SKU
from ..domain.exceptions import CartItemNotFoundException, CartNotFoundException
from .models import CartItemModel, CartModel


class CartRepository(ABC):
    """Interfaz abstracta para el repositorio de carritos"""
    
    @abstractmethod
    def save(self, cart: Cart) -> Cart:
        """Guarda o actualiza un carrito"""
        pass
    
    @abstractmethod
    def find_by_id(self, cart_id: UUID) -> Optional[Cart]:
        """Busca un carrito por ID"""
        pass
    
    @abstractmethod
    def find_by_user_id(self, user_id: str, status: CartStatus = CartStatus.ACTIVE) -> Optional[Cart]:
        """Busca el carrito activo de un usuario"""
        pass
    
    @abstractmethod
    def delete(self, cart_id: UUID) -> bool:
        """Elimina un carrito"""
        pass


class SQLAlchemyCartRepository(CartRepository):
    """Implementación del repositorio usando SQLAlchemy"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def save(self, cart: Cart) -> Cart:
        """Guarda o actualiza un carrito"""
        cart_model = self.session.query(CartModel).filter_by(id=cart.id).first()
        
        if cart_model:
            # Actualizar carrito existente
            cart_model = self._update_cart_model(cart_model, cart)
        else:
            # Crear nuevo carrito
            cart_model = self._to_model(cart)
            self.session.add(cart_model)
        
        self.session.flush()
        return self._to_entity(cart_model)
    
    def find_by_id(self, cart_id: UUID) -> Optional[Cart]:
        """Busca un carrito por ID"""
        cart_model = self.session.query(CartModel).filter_by(id=cart_id).first()
        if not cart_model:
            return None
        return self._to_entity(cart_model)
    
    def find_by_user_id(self, user_id: str, status: CartStatus = CartStatus.ACTIVE) -> Optional[Cart]:
        """Busca el carrito activo de un usuario"""
        cart_model = (
            self.session.query(CartModel)
            .filter_by(user_id=user_id, status=status.value)
            .order_by(CartModel.updated_at.desc())
            .first()
        )
        if not cart_model:
            return None
        return self._to_entity(cart_model)
    
    def delete(self, cart_id: UUID) -> bool:
        """Elimina un carrito"""
        cart_model = self.session.query(CartModel).filter_by(id=cart_id).first()
        if not cart_model:
            return False
        self.session.delete(cart_model)
        self.session.flush()
        return True
    
    def _to_model(self, cart: Cart) -> CartModel:
        """Convierte entidad Cart a modelo ORM"""
        cart_model = CartModel(
            id=cart.id,
            user_id=cart.user_id,
            currency=cart.currency,
            status=cart.status.value,
            discount_total=cart.discount_total.amount,
            tax_total=cart.tax_total.amount,
            shipping_total=cart.shipping_total.amount,
            meta_data=cart.metadata,
            created_at=cart.created_at,
            updated_at=cart.updated_at
        )
        
        # Agregar items
        for item in cart.items:
            item_model = CartItemModel(
                id=item.id,
                cart_id=cart.id,
                sku=str(item.sku),
                name=item.name,
                qty=item.qty,
                unit_price=item.unit_price.amount,
                discounts=[
                    {"amount": str(d.amount), "currency": d.currency}
                    for d in item.discounts
                ],
                meta_data=item.metadata 
            )
            cart_model.items.append(item_model)
        
        return cart_model
    
    def _update_cart_model(self, cart_model: CartModel, cart: Cart) -> CartModel:
        """Actualiza un modelo existente con datos de la entidad"""
        setattr(cart_model, "user_id", cart.user_id)
        setattr(cart_model, "currency", cart.currency)
        setattr(cart_model, "status", cart.status.value)
        setattr(cart_model, "discount_total", cart.discount_total.amount)
        setattr(cart_model, "tax_total", cart.tax_total.amount)
        setattr(cart_model, "shipping_total", cart.shipping_total.amount)
        setattr(cart_model, "meta_data", cart.metadata)
        setattr(cart_model, "updated_at", cart.updated_at)
        
        # Actualizar items (eliminar todos y recrear para simplificar)
        cart_model.items = []
        for item in cart.items:
            item_model = CartItemModel(
                id=item.id,
                cart_id=cart.id,
                sku=str(item.sku),
                name=item.name,
                qty=item.qty,
                unit_price=item.unit_price.amount,
                discounts=[
                    {"amount": str(d.amount), "currency": d.currency}
                    for d in item.discounts
                ],
               meta_data=item.metadata
            )
            cart_model.items.append(item_model)
        
        return cart_model
    
    def _to_entity(self, cart_model: CartModel) -> Cart:
        """Convierte modelo ORM a entidad Cart"""
        def _normalize_uuid(value: Any, *, fallback: Optional[UUID] = None) -> Optional[UUID]:
            if isinstance(value, UUID):
                return value
            if isinstance(value, str):
                try:
                    return UUID(value)
                except ValueError:
                    return fallback
            return fallback

        def _normalize_decimal(value: Any, *, fallback: str = "0.00") -> Decimal:
            if isinstance(value, Decimal):
                return value
            if isinstance(value, (int, float, str)):
                try:
                    return Decimal(str(value))
                except Exception:
                    return Decimal(fallback)
            return Decimal(fallback)

        cart_id_value = _normalize_uuid(getattr(cart_model, "id", None), fallback=uuid4()) or uuid4()
        user_id_raw = getattr(cart_model, "user_id", None)
        user_id_value = user_id_raw if isinstance(user_id_raw, str) else None
        currency_raw = getattr(cart_model, "currency", "DOP")
        currency_value = currency_raw if isinstance(currency_raw, str) else str(currency_raw)
        discount_total_value = _normalize_decimal(getattr(cart_model, "discount_total", Decimal("0.00")))
        tax_total_value = _normalize_decimal(getattr(cart_model, "tax_total", Decimal("0.00")))
        shipping_total_value = _normalize_decimal(getattr(cart_model, "shipping_total", Decimal("0.00")))
        status_raw = getattr(cart_model, "status", CartStatus.ACTIVE.value)
        status_value = status_raw if isinstance(status_raw, str) else str(status_raw)
        created_at_raw = getattr(cart_model, "created_at", None)
        created_at_value = created_at_raw if isinstance(created_at_raw, datetime) else datetime.now(UTC)
        updated_at_raw = getattr(cart_model, "updated_at", None)
        updated_at_value = updated_at_raw if isinstance(updated_at_raw, datetime) else created_at_value
        metadata_raw = getattr(cart_model, "meta_data", None)
        metadata_value = metadata_raw if isinstance(metadata_raw, dict) else {}

        items = []
        for item_model in cart_model.items:
            item_id_value = _normalize_uuid(getattr(item_model, "id", None), fallback=uuid4()) or uuid4()
            discounts_raw = getattr(item_model, "discounts", [])
            discounts_source = discounts_raw if isinstance(discounts_raw, list) else []
            discounts = [
                Money(_normalize_decimal(d.get("amount")), str(d.get("currency", currency_value)))
                for d in discounts_source
                if isinstance(d, dict)
            ]
            unit_price_value = _normalize_decimal(getattr(item_model, "unit_price", Decimal("0.00")))
            sku_raw = getattr(item_model, "sku", "")
            sku_value = sku_raw if isinstance(sku_raw, str) else str(sku_raw)
            name_raw = getattr(item_model, "name", "")
            name_value = name_raw if isinstance(name_raw, str) else str(name_raw)
            qty_raw = getattr(item_model, "qty", 1)
            qty_value = qty_raw if isinstance(qty_raw, int) and qty_raw > 0 else 1
            item_metadata_raw = getattr(item_model, "meta_data", None)
            item_metadata_value = item_metadata_raw if isinstance(item_metadata_raw, dict) else {}
            
            item = CartItem(
                id=item_id_value,
                cart_id=cart_id_value,
                sku=SKU(sku_value),
                name=name_value,
                qty=qty_value,
                unit_price=Money(unit_price_value, currency_value),
                discounts=discounts,
                metadata=item_metadata_value
            )
            items.append(item)
        
        cart = Cart(
            id=cart_id_value,
            user_id=user_id_value,
            currency=currency_value,
            items=items,
            discount_total=Money(discount_total_value, currency_value),
            tax_total=Money(tax_total_value, currency_value),
            shipping_total=Money(shipping_total_value, currency_value),
            status=CartStatus(status_value),
            created_at=created_at_value,
            updated_at=updated_at_value,
            metadata=metadata_value
        )
        
        return cart
