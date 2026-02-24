"""
Value Objects del dominio Order
Objetos inmutables que representan conceptos del negocio
"""
from dataclasses import dataclass
from enum import Enum
from decimal import Decimal
from typing import Optional


class OrderStatus(Enum):
    """Estados posibles de una orden"""
    CREATED = "CREATED"
    PENDING_PAYMENT = "PENDING_PAYMENT"
    PAID = "PAID"
    FULFILLMENT_IN_PROGRESS = "FULFILLMENT_IN_PROGRESS"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"

    def can_transition_to(self, new_status: 'OrderStatus') -> bool:
        """Valida si es posible transicionar al nuevo estado"""
        transitions = {
            self.CREATED: [self.PENDING_PAYMENT, self.CANCELLED],
            self.PENDING_PAYMENT: [self.PAID, self.CANCELLED],
            self.PAID: [self.FULFILLMENT_IN_PROGRESS, self.CANCELLED],
            self.FULFILLMENT_IN_PROGRESS: [self.SHIPPED, self.CANCELLED],
            self.SHIPPED: [self.DELIVERED],
            self.DELIVERED: [],
            self.CANCELLED: []
        }
        return new_status in transitions.get(self, [])


@dataclass(frozen=True)
class OrderId:
    """Identificador único de orden"""
    value: str

    def __post_init__(self):
        if not self.value or not self.value.startswith('ord_'):
            raise ValueError("OrderId debe comenzar con 'ord_'")


@dataclass(frozen=True)
class Money:
    """Representa un monto monetario"""
    amount: Decimal
    currency: str = "USD"

    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("El monto no puede ser negativo")
        if not self.currency or len(self.currency) != 3:
            raise ValueError("Moneda debe ser código ISO de 3 letras")

    def add(self, other: 'Money') -> 'Money':
        if self.currency != other.currency:
            raise ValueError("No se pueden sumar monedas diferentes")
        return Money(self.amount + other.amount, self.currency)

    def multiply(self, factor: int) -> 'Money':
        return Money(self.amount * Decimal(factor), self.currency)


@dataclass(frozen=True)
class Email:
    """Email validado"""
    value: str

    def __post_init__(self):
        if not self.value or '@' not in self.value:
            raise ValueError("Email inválido")


@dataclass(frozen=True)
class Address:
    """Dirección de envío o facturación"""
    street: str
    city: str
    state: str
    zipCode: str
    country: str
    phone: Optional[str] = None

    def __post_init__(self):
        if not all([self.street, self.city, self.state, self.zipCode, self.country]):
            raise ValueError("Dirección incompleta")
