"""
Schemas de validacion para el servicio de pagos.
Usa Pydantic para validacion robusta de datos.
"""

from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Any, Dict, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class PaymentStatusEnum(str, Enum):
    """Estados de pago."""

    PENDING = "PENDING"
    APPROVED = "APPROVED"
    DECLINED = "DECLINED"
    REFUNDED = "REFUNDED"
    ERROR = "ERROR"
    CANCELLED = "CANCELLED"


class PaymentGatewayEnum(str, Enum):
    """Pasarelas disponibles."""

    STRIPE = "STRIPE"
    AZUL = "AZUL"


class PaymentCreateRequest(BaseModel):
    """Schema para crear un nuevo pago."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "user_id": "user_123",
                "order_id": "order_456",
                "amount": 99.99,
                "currency": "USD",
                "gateway": "STRIPE",
                "customer_email": "cliente@example.com",
                "customer_name": "Juan Perez",
                "description": "Pago de orden #456",
                "payment_method_token": "pm_1234567890",
            }
        }
    )

    user_id: str = Field(..., min_length=1, description="ID del usuario")
    order_id: str = Field(..., min_length=1, description="ID de la orden")
    amount: Decimal = Field(..., gt=0, description="Monto del pago")
    currency: str = Field(default="USD", min_length=3, max_length=3)
    gateway: PaymentGatewayEnum = Field(..., description="Pasarela de pago")
    customer_email: Optional[EmailStr] = None
    customer_name: Optional[str] = None
    description: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    payment_method_token: Optional[str] = None

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value: Decimal) -> Decimal:
        if value <= 0:
            raise ValueError("El monto debe ser mayor a 0")
        if value > Decimal("1000000"):
            raise ValueError("El monto excede el limite permitido")
        return value.quantize(Decimal("0.01"))

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        normalized = (value or "").upper()
        allowed_currencies = {"USD", "DOP", "EUR"}
        if normalized not in allowed_currencies:
            raise ValueError("Moneda no soportada. Use: USD, DOP, EUR")
        return normalized


class PaymentConfirmRequest(BaseModel):
    """Schema para confirmar un pago."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "payment_id": "550e8400-e29b-41d4-a716-446655440000",
                "payment_method_token": "pm_1234567890",
            }
        }
    )

    payment_id: str = Field(..., description="ID del pago")
    payment_method_token: Optional[str] = None

    @field_validator("payment_id")
    @classmethod
    def validate_payment_id(cls, value: str) -> str:
        UUID(value)
        return value


class PaymentRefundRequest(BaseModel):
    """Schema para reembolsar un pago."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "payment_id": "550e8400-e29b-41d4-a716-446655440000",
                "amount": 50.00,
                "reason": "Producto defectuoso",
            }
        }
    )

    payment_id: str = Field(..., description="ID del pago")
    amount: Optional[Decimal] = Field(
        None,
        gt=0,
        description="Monto a reembolsar (parcial o total)",
    )
    reason: Optional[str] = Field(None, description="Razon del reembolso")

    @field_validator("payment_id")
    @classmethod
    def validate_payment_id(cls, value: str) -> str:
        UUID(value)
        return value

    @field_validator("amount")
    @classmethod
    def validate_refund_amount(cls, value: Optional[Decimal]) -> Optional[Decimal]:
        if value is not None and value <= 0:
            raise ValueError("El monto de reembolso debe ser mayor a 0")
        return value.quantize(Decimal("0.01")) if value else None


class PaymentCancelRequest(BaseModel):
    """Schema para cancelar un pago."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "payment_id": "550e8400-e29b-41d4-a716-446655440000",
                "reason": "Cliente solicito cancelacion",
            }
        }
    )

    payment_id: str = Field(..., description="ID del pago")
    reason: Optional[str] = None

    @field_validator("payment_id")
    @classmethod
    def validate_payment_id(cls, value: str) -> str:
        UUID(value)
        return value


class PaymentResponse(BaseModel):
    """Schema de respuesta de pago."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    trace_id: str
    user_id: str
    order_id: str
    amount: float
    currency: str
    gateway: str
    status: str
    gateway_payment_id: Optional[str]
    gateway_transaction_id: Optional[str]
    customer_email: Optional[str]
    customer_name: Optional[str]
    description: Optional[str]
    metadata: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: Optional[datetime]
    processed_at: Optional[datetime]
    error_code: Optional[str]
    error_message: Optional[str]
    refunded_amount: Optional[float]
    refund_reason: Optional[str]
    refunded_at: Optional[datetime]


class PaymentListResponse(BaseModel):
    """Schema para listado de pagos."""

    payments: list[PaymentResponse]
    total: int
    page: int
    page_size: int


class WebhookEvent(BaseModel):
    """Schema para eventos de webhook."""

    event_type: str
    event_id: str
    data: Dict[str, Any]
    timestamp: Optional[datetime]


class HealthCheckResponse(BaseModel):
    """Schema para health check."""

    status: str
    version: str
    timestamp: datetime
    services: Dict[str, str]


class ErrorResponse(BaseModel):
    """Schema para respuestas de error."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "error": "PAYMENT_DECLINED",
                "message": "El pago fue rechazado por fondos insuficientes",
                "trace_id": "abc123",
            }
        }
    )

    error: str
    message: str
    details: Optional[Dict[str, Any]] = None
    trace_id: Optional[str] = None
