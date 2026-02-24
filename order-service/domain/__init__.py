"""
Dominio - Capa de lógica de negocio
"""
from domain.entities import Order, OrderItem, Customer
from domain.value_objects import OrderId, Money, Email, Address, OrderStatus
from domain.events import (
    DomainEvent, OrderPlaced, OrderPaid, OrderShipped, 
    OrderDelivered, OrderCancelled
)
from domain.exceptions import (
    DomainException, InvalidOrderStateTransition,
    OrderAlreadyCancelled, OrderCannotBeCancelled, InvalidOrderTotal
)

__all__ = [
    'Order', 'OrderItem', 'Customer',
    'OrderId', 'Money', 'Email', 'Address', 'OrderStatus',
    'DomainEvent', 'OrderPlaced', 'OrderPaid', 'OrderShipped',
    'OrderDelivered', 'OrderCancelled',
    'DomainException', 'InvalidOrderStateTransition',
    'OrderAlreadyCancelled', 'OrderCannotBeCancelled', 'InvalidOrderTotal'
]
