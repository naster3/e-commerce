"""
Eventos de dominio para Order
Representan hechos que ocurrieron en el dominio
"""
from dataclasses import dataclass, field
from datetime import datetime, UTC
from typing import Dict, Any
import uuid


@dataclass
class DomainEvent:
    """Evento base del dominio"""
    event_id: str = field(default_factory=lambda: f"evt_{uuid.uuid4().hex[:16]}")
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    aggregate_id: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Serializa el evento a diccionario"""
        return {
            'eventId': self.event_id,
            'type': self.__class__.__name__,
            'occurredAt': self.occurred_at.isoformat(),
            'aggregateId': self.aggregate_id,
            'data': self.get_data()
        }
    
    def get_data(self) -> Dict[str, Any]:
        """Datos específicos del evento - sobreescribir en subclases"""
        return {}


@dataclass
class OrderPlaced(DomainEvent):
    """Orden fue creada"""
    customer_email: str = ""
    total_amount: str = ""
    currency: str = "USD"
    
    def get_data(self) -> Dict[str, Any]:
        return {
            'customerEmail': self.customer_email,
            'totalAmount': self.total_amount,
            'currency': self.currency
        }


@dataclass
class OrderPaid(DomainEvent):
    """Orden fue pagada"""
    payment_method: str = ""
    amount_paid: str = ""
    
    def get_data(self) -> Dict[str, Any]:
        return {
            'paymentMethod': self.payment_method,
            'amountPaid': self.amount_paid
        }


@dataclass
class OrderShipped(DomainEvent):
    """Orden fue enviada"""
    tracking_number: str = ""
    carrier: str = ""
    
    def get_data(self) -> Dict[str, Any]:
        return {
            'trackingNumber': self.tracking_number,
            'carrier': self.carrier
        }


@dataclass
class OrderDelivered(DomainEvent):
    """Orden fue entregada"""
    delivered_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    
    def get_data(self) -> Dict[str, Any]:
        return {
            'deliveredAt': self.delivered_at.isoformat()
        }


@dataclass
class OrderCancelled(DomainEvent):
    """Orden fue cancelada"""
    reason: str = ""
    
    def get_data(self) -> Dict[str, Any]:
        return {
            'reason': self.reason
        }
