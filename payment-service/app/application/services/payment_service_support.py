"""Helpers internos para mantener `PaymentService` enfocado."""

from __future__ import annotations

import uuid
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any, Dict

from ...models import Payment, PaymentEvent, PaymentStatus

SENSITIVE_EVENT_KEYS = {
    "payment_method_token",
    "cardnumber",
    "expiration",
    "cvc",
    "client_secret",
    "authhash",
    "authorization",
}


def get_payment_or_raise(db, payment_id: str) -> Payment:
    try:
        payment_uuid = uuid.UUID(str(payment_id))
    except (ValueError, TypeError, AttributeError):
        raise ValueError(f"Pago {payment_id} no encontrado")

    payment = db.query(Payment).filter(Payment.id == payment_uuid).first()
    if not payment:
        raise ValueError(f"Pago {payment_id} no encontrado")
    return payment


def create_payment_event(db, payment_id: uuid.UUID, event_type: str, status: PaymentStatus, data: Dict[str, Any]) -> None:
    event = PaymentEvent(
        payment_id=payment_id,
        event_type=event_type,
        status=status,
        data=sanitize_for_event(data),
    )
    db.add(event)


def status_from_gateway(status: str) -> PaymentStatus:
    try:
        return PaymentStatus[status]
    except KeyError:
        return PaymentStatus.ERROR


def to_decimal(value: Any) -> Decimal:
    if isinstance(value, Decimal):
        return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    try:
        return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, TypeError, ValueError):
        return Decimal("0.00")


def model_to_dict(model: Any) -> Dict[str, Any]:
    if hasattr(model, "model_dump"):
        return model.model_dump()
    if hasattr(model, "dict"):
        return model.dict()
    return {}


def sanitize_for_event(value: Any) -> Any:
    if isinstance(value, dict):
        sanitized: Dict[str, Any] = {}
        for key, raw in value.items():
            if key.lower() in SENSITIVE_EVENT_KEYS:
                sanitized[key] = "***"
            else:
                sanitized[key] = sanitize_for_event(raw)
        return sanitized
    if isinstance(value, list):
        return [sanitize_for_event(item) for item in value]
    if isinstance(value, Decimal):
        return float(value)
    return value
