# MIT License - Shopping Cart Service
"""
Entidades de dominio del servicio de carrito de compras.
"""
from dataclasses import dataclass, field
from datetime import datetime, UTC
from decimal import Decimal
from enum import Enum
from typing import List, Optional
from uuid import UUID, uuid4

from domain.exceptions import (
    CurrencyMismatchException,
    InvalidQuantityException,
    MaxQuantityExceededException,
)


class CartStatus(str, Enum):
    """Estados del carrito"""
    ACTIVE = "active"
    MERGED = "merged"
    CHECKED_OUT = "checked_out"


@dataclass
class Money:
    """Value Object para representar dinero con currency"""
    amount: Decimal
    currency: str = "DOP"  # Peso Dominicano por defecto

    def __post_init__(self):
        if not isinstance(self.amount, Decimal):
            self.amount = Decimal(str(self.amount))
        self.currency = self.currency.upper()

    def __add__(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError(f"No se puede sumar {self.currency} con {other.currency}")
        return Money(self.amount + other.amount, self.currency)

    def __sub__(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError(f"No se puede restar {self.currency} con {other.currency}")
        return Money(self.amount - other.amount, self.currency)

    def __mul__(self, multiplier: int) -> "Money":
        return Money(self.amount * Decimal(str(multiplier)), self.currency)

    def __eq__(self, other) -> bool:
        if not isinstance(other, Money):
            return False
        return self.amount == other.amount and self.currency == other.currency

    def __repr__(self) -> str:
        return f"{self.currency} {self.amount:.2f}"

    @classmethod
    def zero(cls, currency: str = "DOP") -> "Money":
        """Retorna Money con valor cero"""
        return cls(Decimal("0.00"), currency)


@dataclass
class SKU:
    """Value Object para SKU de producto"""
    code: str

    def __post_init__(self):
        if not self.code or len(self.code) < 3:
            raise ValueError("SKU invalido")
        self.code = self.code.upper()

    def __str__(self) -> str:
        return self.code

    def __eq__(self, other) -> bool:
        if not isinstance(other, SKU):
            return False
        return self.code == other.code


@dataclass
class CartItem:
    """Entidad: Item del carrito"""
    sku: SKU
    name: str
    qty: int
    unit_price: Money
    id: UUID = field(default_factory=uuid4)
    cart_id: Optional[UUID] = None
    discounts: List[Money] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.qty <= 0:
            raise InvalidQuantityException(self.qty, "La cantidad debe ser mayor a 0")
        if self.qty > 10:  # max_qty_por_item
            raise MaxQuantityExceededException(10)

    @property
    def total(self) -> Money:
        """Calcula el total del item (precio * cantidad - descuentos)"""
        subtotal = self.unit_price * self.qty
        total_discount = Money.zero(self.unit_price.currency)
        for discount in self.discounts:
            total_discount = total_discount + discount
        return subtotal - total_discount

    def update_quantity(self, new_qty: int):
        """Actualiza la cantidad del item"""
        if new_qty <= 0:
            raise InvalidQuantityException(new_qty, "La cantidad debe ser mayor a 0")
        if new_qty > 10:
            raise MaxQuantityExceededException(10)
        self.qty = new_qty


@dataclass
class Cart:
    """Entidad raiz: Carrito de compras"""
    id: UUID = field(default_factory=uuid4)
    user_id: Optional[str] = None
    currency: str = "DOP"
    items: List[CartItem] = field(default_factory=list)
    discount_total: Money = field(default_factory=lambda: Money.zero("DOP"))
    tax_total: Money = field(default_factory=lambda: Money.zero("DOP"))
    shipping_total: Money = field(default_factory=lambda: Money.zero("DOP"))
    status: CartStatus = CartStatus.ACTIVE
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    metadata: dict = field(default_factory=dict)

    def __post_init__(self):
        # Asegurar que discount_total tenga la currency correcta
        if self.discount_total.currency != self.currency:
            self.discount_total = Money.zero(self.currency)
        if self.tax_total.currency != self.currency:
            self.tax_total = Money.zero(self.currency)
        if self.shipping_total.currency != self.currency:
            self.shipping_total = Money.zero(self.currency)

    @property
    def subtotal(self) -> Money:
        """Suma de todos los items"""
        if not self.items:
            return Money.zero(self.currency)
        return sum((item.total for item in self.items), Money.zero(self.currency))

    @property
    def grand_total(self) -> Money:
        """Total final: subtotal - descuentos + impuestos + envio"""
        return (
            self.subtotal
            - self.discount_total
            + self.tax_total
            + self.shipping_total
        )

    def add_item(self, item: CartItem) -> CartItem:
        """Agrega un item al carrito o actualiza cantidad si ya existe"""
        if item.unit_price.currency != self.currency:
            raise CurrencyMismatchException(self.currency, item.unit_price.currency)

        # Buscar si ya existe un item con el mismo SKU
        existing_item = self.find_item_by_sku(item.sku)
        if existing_item:
            new_qty = existing_item.qty + item.qty
            if new_qty > 10:
                raise MaxQuantityExceededException(10)
            existing_item.update_quantity(new_qty)
            self.updated_at = datetime.now(UTC)
            return existing_item

        item.cart_id = self.id
        self.items.append(item)
        self.updated_at = datetime.now(UTC)
        return item

    def remove_item(self, item_id: UUID) -> bool:
        """Elimina un item del carrito"""
        initial_length = len(self.items)
        self.items = [item for item in self.items if item.id != item_id]
        if len(self.items) < initial_length:
            self.updated_at = datetime.now(UTC)
            return True
        return False

    def find_item_by_id(self, item_id: UUID) -> Optional[CartItem]:
        """Busca un item por ID"""
        return next((item for item in self.items if item.id == item_id), None)

    def find_item_by_sku(self, sku: SKU) -> Optional[CartItem]:
        """Busca un item por SKU"""
        return next((item for item in self.items if item.sku == sku), None)

    def clear(self):
        """Vacia el carrito"""
        self.items = []
        self.discount_total = Money.zero(self.currency)
        self.tax_total = Money.zero(self.currency)
        self.shipping_total = Money.zero(self.currency)
        self.updated_at = datetime.now(UTC)

    def merge_with(self, other_cart: "Cart"):
        """Fusiona este carrito con otro (usado al hacer login)"""
        if other_cart.currency != self.currency:
            raise ValueError("No se pueden fusionar carritos con diferentes currencies")

        for item in other_cart.items:
            try:
                self.add_item(
                    CartItem(
                        sku=item.sku,
                        name=item.name,
                        qty=item.qty,
                        unit_price=item.unit_price,
                        discounts=item.discounts,
                        metadata=item.metadata,
                    )
                )
            except MaxQuantityExceededException:
                # Si excede el maximo, simplemente usa el maximo
                existing = self.find_item_by_sku(item.sku)
                if existing:
                    existing.update_quantity(10)

        self.updated_at = datetime.now(UTC)

    def can_checkout(self) -> bool:
        """Verifica si el carrito puede proceder a checkout"""
        return (
            self.status == CartStatus.ACTIVE
            and len(self.items) > 0
            and self.grand_total.amount > Decimal("0")
        )

    def mark_as_checked_out(self):
        """Marca el carrito como checked out"""
        if not self.can_checkout():
            raise ValueError("El carrito no puede ser marcado como checked out")
        self.status = CartStatus.CHECKED_OUT
        self.updated_at = datetime.now(UTC)
