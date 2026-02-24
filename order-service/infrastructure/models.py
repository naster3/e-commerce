"""
Modelos de persistencia con SQLAlchemy
"""
from sqlalchemy import Column, String, Numeric, DateTime, Text, ForeignKey, Integer, Index
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime, UTC

Base = declarative_base()
utc_now = lambda: datetime.now(UTC)


class OrderModel(Base):
    """Modelo de persistencia para Order"""
    __tablename__ = 'orders'
    
    id = Column(String(50), primary_key=True)
    status = Column(String(50), nullable=False, index=True)
    
    # Customer
    customer_email = Column(String(255), nullable=False, index=True)
    customer_name = Column(String(255), nullable=False)
    
    # Addresses (JSON almacenado como texto)
    shipping_address = Column(Text, nullable=False)
    billing_address = Column(Text, nullable=False)
    
    # Payment
    payment_method = Column(String(100), nullable=False)
    
    # Totals
    currency = Column(String(3), nullable=False, default='USD')
    total = Column(Numeric(10, 2), nullable=False)
    
    # Tracking
    tracking_number = Column(String(255), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, nullable=False, default=utc_now, index=True)
    updated_at = Column(DateTime, nullable=False, default=utc_now, onupdate=utc_now)
    
    # Relationships
    items = relationship("OrderItemModel", back_populates="order", cascade="all, delete-orphan")
    
    # Índices compuestos
    __table_args__ = (
        Index('idx_status_created', 'status', 'created_at'),
        Index('idx_customer_created', 'customer_email', 'created_at'),
    )


class OrderItemModel(Base):
    """Modelo de persistencia para OrderItem"""
    __tablename__ = 'order_items'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(String(50), ForeignKey('orders.id'), nullable=False)
    
    sku = Column(String(100), nullable=False)
    name = Column(String(255), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    subtotal = Column(Numeric(10, 2), nullable=False)
    
    # Relationship
    order = relationship("OrderModel", back_populates="items")


class OutboxEventModel(Base):
    """Modelo para el patrón Outbox"""
    __tablename__ = 'outbox_events'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(String(50), unique=True, nullable=False, index=True)
    event_type = Column(String(100), nullable=False)
    aggregate_id = Column(String(50), nullable=False, index=True)
    payload = Column(Text, nullable=False)  # JSON serializado
    occurred_at = Column(DateTime, nullable=False, default=utc_now)
    processed_at = Column(DateTime, nullable=True)
    
    __table_args__ = (
        Index('idx_processed_occurred', 'processed_at', 'occurred_at'),
    )


class IdempotencyKeyModel(Base):
    """Modelo para idempotencia"""
    __tablename__ = 'idempotency_keys'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    idempotency_key = Column(String(255), unique=True, nullable=False, index=True)
    request_method = Column(String(10), nullable=False)
    request_path = Column(String(500), nullable=False)
    response_status = Column(Integer, nullable=False)
    response_body = Column(Text, nullable=False)  # JSON serializado
    created_at = Column(DateTime, nullable=False, default=utc_now, index=True)
