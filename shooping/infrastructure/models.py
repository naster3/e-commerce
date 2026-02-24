# MIT License - Shopping Cart Service
"""
Modelos ORM de SQLAlchemy para el carrito de compras.
"""
from datetime import datetime, UTC
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, relationship, mapped_column


class Base(DeclarativeBase):
    """Base declarativa para SQLAlchemy 2.0"""
    pass


class CartModel(Base):
    """Modelo ORM para Cart"""
    __tablename__ = "carts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(String(255), nullable=True, index=True)
    currency = Column(String(3), nullable=False, default="DOP")
    status = Column(String(20), nullable=False, default="active", index=True)
    
    # Totales calculados
    discount_total = Column(Numeric(10, 2), nullable=False, default=Decimal("0.00"))
    tax_total = Column(Numeric(10, 2), nullable=False, default=Decimal("0.00"))
    shipping_total = Column(Numeric(10, 2), nullable=False, default=Decimal("0.00"))
    
    # Metadata adicional - renombrado para evitar conflicto con SQLAlchemy
    meta_data = Column("metadata", JSON, nullable=False, default=dict)
    
    # Timestamps
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )
    
    # Relaciones
    items = relationship("CartItemModel", back_populates="cart", cascade="all, delete-orphan", lazy="selectin")
    
    def __repr__(self):
        return f"<CartModel(id={self.id}, user_id={self.user_id}, status={self.status})>"


class CartItemModel(Base):
    """Modelo ORM para CartItem"""
    __tablename__ = "cart_items"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    cart_id = Column(UUID(as_uuid=True), ForeignKey("carts.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Datos del producto
    sku = Column(String(100), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    qty = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    
    # Descuentos (guardados como JSON array)
    discounts = Column(JSON, nullable=False, default=list)
    
    # Metadata adicional - renombrado para evitar conflicto con SQLAlchemy
    meta_data = Column("metadata", JSON, nullable=False, default=dict)
    
    # Relaciones
    cart = relationship("CartModel", back_populates="items")
    
    def __repr__(self):
        return f"<CartItemModel(id={self.id}, sku={self.sku}, qty={self.qty})>"
