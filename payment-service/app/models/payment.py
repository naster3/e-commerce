"""
Modelos de base de datos para el servicio de pagos.
Usa SQLAlchemy para ORM.
"""
from datetime import datetime, UTC
from enum import Enum
from decimal import Decimal
from sqlalchemy import (
    Column,
    String,
    DateTime,
    Enum as SQLEnum,
    Text,
    JSON,
    Integer,
    Numeric,
    UniqueConstraint,
)
from sqlalchemy.orm import declarative_base
from sqlalchemy.dialects.postgresql import UUID
import uuid


Base = declarative_base()


class PaymentStatus(str, Enum):
    """Estados posibles de un pago"""
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    DECLINED = "DECLINED"
    REFUNDED = "REFUNDED"
    ERROR = "ERROR"
    CANCELLED = "CANCELLED"


class PaymentGateway(str, Enum):
    """Pasarelas de pago disponibles"""
    STRIPE = "STRIPE"
    AZUL = "AZUL"


class Payment(Base):
    """
    Modelo de pago.
    Almacena información de transacciones de pago.
    """
    __tablename__ = "payments"
    
    # Identificadores
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trace_id = Column(String(100), unique=True, nullable=False, index=True)
    
    # Referencias externas
    user_id = Column(String(100), nullable=False, index=True)
    order_id = Column(String(100), nullable=False, index=True)
    
    # Información de pago
    amount = Column(Numeric(12, 2), nullable=False)
    currency = Column(String(3), default="USD")
    gateway = Column(SQLEnum(PaymentGateway), nullable=False)
    status = Column(
        SQLEnum(PaymentStatus),
        default=PaymentStatus.PENDING,
        nullable=False,
        index=True
    )
    
    # IDs de la pasarela
    gateway_payment_id = Column(String(255), index=True)
    gateway_transaction_id = Column(String(255))
    
    # Información adicional
    description = Column(Text)
    extra_data = Column(JSON, default=dict)  # Renombrado de 'metadata' para evitar conflicto con SQLAlchemy
    
    # Información del cliente
    customer_email = Column(String(255))
    customer_name = Column(String(255))
    
    # Auditoría
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )
    processed_at = Column(DateTime(timezone=True))
    
    # Información de error
    error_code = Column(String(50))
    error_message = Column(Text)
    
    # Reembolsos
    refunded_amount = Column(Numeric(12, 2), default=Decimal("0.00"))
    refund_reason = Column(Text)
    refunded_at = Column(DateTime(timezone=True))
    
    def __repr__(self):
        return f"<Payment {self.id} - {self.status} - ${self.amount}>"
    
    def to_dict(self):
        """Convierte el modelo a diccionario"""
        amount_raw = getattr(self, "amount", None)
        refunded_amount_raw = getattr(self, "refunded_amount", None)

        return {
            "id": str(self.id),
            "trace_id": self.trace_id,
            "user_id": self.user_id,
            "order_id": self.order_id,
            "amount": float(str(amount_raw)) if amount_raw is not None else None,
            "currency": self.currency,
            "gateway": self.gateway.value if self.gateway is not None else None,
            "status": self.status.value if self.status is not None else None,
            "gateway_payment_id": self.gateway_payment_id,
            "gateway_transaction_id": self.gateway_transaction_id,
            "description": self.description,
            "metadata": self.extra_data,  # Expuesto como 'metadata' en la API
            "customer_email": self.customer_email,
            "customer_name": self.customer_name,
            "created_at": self.created_at.isoformat() if self.created_at is not None else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at is not None else None,
            "processed_at": self.processed_at.isoformat() if self.processed_at is not None else None,
            "error_code": self.error_code,
            "error_message": self.error_message,
            "refunded_amount": float(str(refunded_amount_raw)) if refunded_amount_raw is not None else None,
            "refund_reason": self.refund_reason,
            "refunded_at": self.refunded_at.isoformat() if self.refunded_at is not None else None
        }


class PaymentEvent(Base):
    """
    Modelo para eventos de pago.
    Registra todos los cambios de estado y eventos importantes.
    """
    __tablename__ = "payment_events"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    payment_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    event_type = Column(String(50), nullable=False)
    status = Column(SQLEnum(PaymentStatus))
    data = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False)
    
    def __repr__(self):
        return f"<PaymentEvent {self.id} - {self.event_type}>"
    
    def to_dict(self):
        return {
            "id": self.id,
            "payment_id": str(self.payment_id),
            "event_type": self.event_type,
            "status": self.status.value if self.status is not None else None,
            "data": self.data,
            "created_at": self.created_at.isoformat() if self.created_at is not None else None
        }


class IdempotencyKey(Base):
    """Persisted idempotency responses for mutation endpoints."""

    __tablename__ = "idempotency_keys"
    __table_args__ = (
        UniqueConstraint("idempotency_key", "method", "path", name="uq_idempotency_key_scope"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    idempotency_key = Column(String(255), nullable=False, index=True)
    method = Column(String(16), nullable=False)
    path = Column(String(255), nullable=False)
    request_hash = Column(String(64), nullable=False)
    response_status = Column(Integer, nullable=False)
    response_body = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False)
