"""
Entidades del dominio Order
Order es el Aggregate Root
"""
from dataclasses import dataclass, field
from datetime import datetime, UTC
from typing import List, Dict, Any, Optional
from decimal import Decimal
import uuid

from .value_objects import OrderId, Money, Email, Address, OrderStatus
from .events import (
    DomainEvent, OrderPlaced, OrderPaid, OrderShipped, 
    OrderDelivered, OrderCancelled
)
from .exceptions import (
    InvalidOrderStateTransition, OrderAlreadyCancelled,
    OrderCannotBeCancelled, InvalidOrderTotal
)


@dataclass
class OrderItem:
    """Item dentro de una orden"""
    sku: str
    name: str
    quantity: int
    unit_price: Money
    
    def __post_init__(self):
        if self.quantity <= 0:
            raise ValueError("Cantidad debe ser mayor a 0")
        if self.unit_price.amount <= 0:
            raise ValueError("Precio unitario debe ser mayor a 0")
    
    @property
    def subtotal(self) -> Money:
        """Calcula el subtotal del item"""
        return self.unit_price.multiply(self.quantity)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'sku': self.sku,
            'name': self.name,
            'qty': self.quantity,
            'unitPrice': float(self.unit_price.amount),
            'subtotal': float(self.subtotal.amount)
        }


@dataclass
class Customer:
    """Información del cliente"""
    email: Email
    name: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'email': self.email.value,
            'name': self.name
        }


class Order:
    """
    Aggregate Root - Orden de compra
    Encapsula la lógica de negocio y transiciones de estado
    """
    
    def __init__(
        self,
        order_id: OrderId,
        customer: Customer,
        items: List[OrderItem],
        shipping_address: Address,
        billing_address: Address,
        payment_method: str,
        created_at: Optional[datetime] = None
    ):
        self.id = order_id
        self.customer = customer
        self.items = items
        self.shipping_address = shipping_address
        self.billing_address = billing_address
        self.payment_method = payment_method
        self.status = OrderStatus.CREATED
        self.created_at = created_at or datetime.now(UTC)
        self.updated_at = self.created_at
        self.tracking_number: Optional[str] = None
        
        # Eventos de dominio pendientes
        self._domain_events: List[DomainEvent] = []
        
        # Validar total
        self._validate_items()
    
    def _validate_items(self):
        """Valida que haya items y que sean válidos"""
        if not self.items:
            raise ValueError("La orden debe tener al menos un item")
    
    @property
    def total(self) -> Money:
        """Calcula el total de la orden"""
        result = Money(Decimal("0"), "USD")
        for item in self.items:
            result = result.add(item.subtotal)
        return result
    
    def _add_event(self, event: DomainEvent):
        """Agrega un evento de dominio"""
        event.aggregate_id = self.id.value
        self._domain_events.append(event)
    
    def get_domain_events(self) -> List[DomainEvent]:
        """Obtiene los eventos de dominio pendientes"""
        return self._domain_events.copy()
    
    def clear_domain_events(self):
        """Limpia los eventos de dominio"""
        self._domain_events.clear()
    
    def place(self):
        """Coloca la orden (transición inicial)"""
        if self.status != OrderStatus.CREATED:
            raise InvalidOrderStateTransition(self.status, OrderStatus.PENDING_PAYMENT)
        
        self.status = OrderStatus.PENDING_PAYMENT
        self.updated_at = datetime.now(UTC)
        
        # Emitir evento
        self._add_event(OrderPlaced(
            aggregate_id=self.id.value,
            customer_email=self.customer.email.value,
            total_amount=str(self.total.amount),
            currency=self.total.currency
        ))
    
    def pay(self, payment_provider_response: Dict[str, Any]):
        """Marca la orden como pagada"""
        if self.status != OrderStatus.PENDING_PAYMENT:
            raise InvalidOrderStateTransition(self.status, OrderStatus.PAID)
        
        self.status = OrderStatus.PAID
        self.updated_at = datetime.now(UTC)
        
        # Emitir evento
        self._add_event(OrderPaid(
            aggregate_id=self.id.value,
            payment_method=self.payment_method,
            amount_paid=str(self.total.amount)
        ))
    
    def start_fulfillment(self):
        """Inicia el proceso de fulfillment"""
        if self.status != OrderStatus.PAID:
            raise InvalidOrderStateTransition(self.status, OrderStatus.FULFILLMENT_IN_PROGRESS)
        
        self.status = OrderStatus.FULFILLMENT_IN_PROGRESS
        self.updated_at = datetime.now(UTC)
    
    def ship(self, tracking_number: str, carrier: str):
        """Marca la orden como enviada"""
        if self.status not in [OrderStatus.PAID, OrderStatus.FULFILLMENT_IN_PROGRESS]:
            raise InvalidOrderStateTransition(self.status, OrderStatus.SHIPPED)
        
        self.status = OrderStatus.SHIPPED
        self.tracking_number = tracking_number
        self.updated_at = datetime.now(UTC)
        
        # Emitir evento
        self._add_event(OrderShipped(
            aggregate_id=self.id.value,
            tracking_number=tracking_number,
            carrier=carrier
        ))
    
    def deliver(self):
        """Marca la orden como entregada"""
        if self.status != OrderStatus.SHIPPED:
            raise InvalidOrderStateTransition(self.status, OrderStatus.DELIVERED)
        
        self.status = OrderStatus.DELIVERED
        self.updated_at = datetime.now(UTC)
        
        # Emitir evento
        self._add_event(OrderDelivered(
            aggregate_id=self.id.value
        ))
    
    def cancel(self, reason: str = ""):
        """Cancela la orden"""
        # No se puede cancelar si ya está cancelada
        if self.status == OrderStatus.CANCELLED:
            raise OrderAlreadyCancelled()
        
        # No se puede cancelar si ya fue enviada o entregada
        if self.status in [OrderStatus.SHIPPED, OrderStatus.DELIVERED]:
            raise OrderCannotBeCancelled(self.status)
        
        self.status = OrderStatus.CANCELLED
        self.updated_at = datetime.now(UTC)
        
        # Emitir evento
        self._add_event(OrderCancelled(
            aggregate_id=self.id.value,
            reason=reason or "Cancelada por el cliente"
        ))
    
    def to_dict(self) -> Dict[str, Any]:
        """Serializa la orden a diccionario"""
        return {
            'id': self.id.value,
            'status': self.status.value,
            'currency': self.total.currency,
            'total': float(self.total.amount),
            'customer': self.customer.to_dict(),
            'shippingAddress': {
                'street': self.shipping_address.street,
                'city': self.shipping_address.city,
                'state': self.shipping_address.state,
                'zipCode': self.shipping_address.zipCode,
                'country': self.shipping_address.country,
                'phone': self.shipping_address.phone
            },
            'billingAddress': {
                'street': self.billing_address.street,
                'city': self.billing_address.city,
                'state': self.billing_address.state,
                'zipCode': self.billing_address.zipCode,
                'country': self.billing_address.country,
                'phone': self.billing_address.phone
            },
            'items': [item.to_dict() for item in self.items],
            'paymentMethod': self.payment_method,
            'trackingNumber': self.tracking_number,
            'createdAt': self.created_at.isoformat(),
            'updatedAt': self.updated_at.isoformat()
        }
    
    @staticmethod
    def generate_id() -> OrderId:
        """Genera un nuevo OrderId"""
        return OrderId(f"ord_{uuid.uuid4().hex[:16]}")
