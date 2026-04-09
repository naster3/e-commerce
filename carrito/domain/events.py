# MIT License - Shopping Cart Service
"""
Domain Events para el servicio de carrito.
"""
from dataclasses import dataclass, field
from datetime import datetime, UTC
from typing import Optional
from uuid import UUID


@dataclass
class DomainEvent:
    """Base para todos los domain events"""
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass
class CartCreated(DomainEvent):
    """Event: Se creó un nuevo carrito"""
    cart_id: Optional[UUID] = None
    user_id: Optional[str] = None
    currency: str = "DOP"


@dataclass
class CartUpdated(DomainEvent):
    """Event: Se actualizó el carrito"""
    cart_id: Optional[UUID] = None
    user_id: Optional[str] = None
    action: str = ""  # 'item_added', 'item_removed', 'item_updated', 'merged'
    details: dict = field(default_factory=dict)


@dataclass
class CartCheckedOut(DomainEvent):
    """Event: Se hizo checkout del carrito"""
    cart_id: Optional[UUID] = None
    user_id: Optional[str] = None
    grand_total: str = "0.00"  # Enviamos como string para serialización
    items_count: int = 0
