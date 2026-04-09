# MIT License - Shopping Cart Service
"""
Capa de dominio del servicio de carrito.
"""
from .entities import Cart, CartItem, CartStatus, Money, SKU
from .events import CartCheckedOut, CartCreated, CartUpdated, DomainEvent
from .exceptions import (
    CartAlreadyCheckedOutException,
    CartItemNotFoundException,
    CartNotFoundException,
    CurrencyMismatchException,
    DomainException,
    InvalidCartStateException,
    InvalidQuantityException,
    InvalidSKUException,
    MaxQuantityExceededException,
)

__all__ = [
    # Entities
    "Cart",
    "CartItem",
    "CartStatus",
    "Money",
    "SKU",
    # Events
    "DomainEvent",
    "CartCreated",
    "CartUpdated",
    "CartCheckedOut",
    # Exceptions
    "DomainException",
    "CartNotFoundException",
    "CartItemNotFoundException",
    "InvalidQuantityException",
    "MaxQuantityExceededException",
    "CurrencyMismatchException",
    "CartAlreadyCheckedOutException",
    "InvalidCartStateException",
    "InvalidSKUException",
]
