"""Servicio de pagos y orquestacion de casos de uso."""

from __future__ import annotations

import logging
import uuid
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any, List, Optional, cast

from sqlalchemy.orm import Session

from ...infrastructure.gateways import GatewayFactory
from ...models import Payment, PaymentGateway as PaymentGatewayEnum, PaymentStatus
from ...schemas import PaymentCreateRequest
from .external_services import ExternalServices
from .payment_notifications import notify_payment_approved, notify_payment_failed, notify_payment_refunded
from .payment_service_support import (
    create_payment_event,
    get_payment_or_raise,
    model_to_dict,
    sanitize_for_event,
    status_from_gateway,
    to_decimal,
)


logger = logging.getLogger(__name__)


class PaymentService:
    """Servicio principal para gestionar pagos."""

    def __init__(self, db: Session):
        self.db = db
        self.external_services = ExternalServices()

    def create_payment(self, request: PaymentCreateRequest, trace_id: Optional[str] = None) -> Payment:
        try:
            if not trace_id:
                trace_id = f"PAY-{uuid.uuid4().hex[:16].upper()}"

            safe_request = sanitize_for_event(model_to_dict(request))
            logger.info("[%s] Creando pago: %s", trace_id, safe_request)

            if not self.external_services.validate_user(request.user_id, trace_id):
                raise ValueError(f"Usuario {request.user_id} no válido")

            order_data = self.external_services.validate_order(request.order_id, trace_id)
            if not order_data:
                raise ValueError(f"Orden {request.order_id} no encontrada")

            order_amount = to_decimal(order_data.get("amount", 0))
            request_amount = to_decimal(request.amount)
            if abs(order_amount - request_amount) > Decimal("0.01"):
                raise ValueError(
                    f"El monto del pago ({float(request_amount)}) no coincide "
                    f"con el monto de la orden ({float(order_amount)})"
                )

            gateway = GatewayFactory.get_gateway(request.gateway.value)
            if not gateway:
                raise ValueError(f"Gateway {request.gateway.value} no disponible")

            payment = Payment(
                trace_id=trace_id,
                user_id=request.user_id,
                order_id=request.order_id,
                amount=request_amount,
                currency=request.currency,
                gateway=PaymentGatewayEnum[request.gateway.value],
                status=PaymentStatus.PENDING,
                customer_email=request.customer_email,
                customer_name=request.customer_name,
                description=request.description,
                extra_data=request.metadata or {},
            )
            payment_row = cast(Any, payment)

            self.db.add(payment)
            self.db.flush()
            payment_id = cast(uuid.UUID, payment.id)
            create_payment_event(
                self.db,
                payment_id,
                "PAYMENT_CREATED",
                PaymentStatus.PENDING,
                {"request": safe_request},
            )

            result = gateway.create_payment(
                amount=float(request_amount),
                currency=request.currency,
                payment_method_token=request.payment_method_token,
                customer_email=request.customer_email,
                description=request.description,
                metadata={
                    **(request.metadata or {}),
                    "trace_id": trace_id,
                    "order_id": request.order_id,
                    "user_id": request.user_id,
                },
            )

            payment_row.gateway_payment_id = result.payment_id
            payment_row.gateway_transaction_id = result.transaction_id

            if result.success:
                next_status = status_from_gateway(result.status)
                payment_row.status = next_status
                if result.status == "APPROVED":
                    payment_row.processed_at = datetime.now(UTC)

                logger.info("[%s] Pago creado exitosamente: %s", trace_id, result.payment_id)
                create_payment_event(
                    self.db,
                    payment_id,
                    "PAYMENT_GATEWAY_SUCCESS",
                    next_status,
                    {"gateway_response": sanitize_for_event(result.to_dict())},
                )
                if result.status == "APPROVED":
                    notify_payment_approved(
                        self.external_services,
                        payment,
                        trace_id,
                        amount_to_float=lambda value: float(to_decimal(value)),
                    )
            else:
                next_status = status_from_gateway(result.status)
                payment_row.status = next_status
                payment_row.error_code = result.error_code
                payment_row.error_message = result.error_message
                logger.warning("[%s] Pago rechazado/error: %s - %s", trace_id, result.error_code, result.error_message)
                create_payment_event(
                    self.db,
                    payment_id,
                    "PAYMENT_GATEWAY_ERROR",
                    next_status,
                    {"error": sanitize_for_event(result.to_dict())},
                )
                notify_payment_failed(
                    self.external_services,
                    payment,
                    trace_id,
                    amount_to_float=lambda value: float(to_decimal(value)),
                )

            self.db.commit()
            return payment
        except Exception as exc:
            self.db.rollback()
            logger.error("[%s] Error creando pago: %s", trace_id, str(exc))
            raise

    def confirm_payment(self, payment_id: str, payment_method_token: Optional[str] = None) -> Payment:
        try:
            payment = get_payment_or_raise(self.db, payment_id)
            payment_row = cast(Any, payment)
            current_status = cast(PaymentStatus, payment.status)
            if current_status != PaymentStatus.PENDING:
                raise ValueError(
                    f"El pago debe estar en estado PENDING para confirmarse. "
                    f"Estado actual: {current_status}"
                )

            gateway = GatewayFactory.get_gateway(payment.gateway.value)
            if not gateway:
                raise ValueError(f"Gateway {payment.gateway.value} no disponible")

            gateway_payment_id = cast(str, payment.gateway_payment_id)
            payment_trace_id = cast(str, payment.trace_id)
            result = gateway.confirm_payment(gateway_payment_id, payment_method_token)
            payment_uuid = cast(uuid.UUID, payment.id)
            next_status = status_from_gateway(result.status)
            payment_row.status = next_status
            if result.success and result.status == "APPROVED":
                payment_row.processed_at = datetime.now(UTC)
                notify_payment_approved(
                    self.external_services,
                    payment,
                    payment_trace_id,
                    amount_to_float=lambda value: float(to_decimal(value)),
                )
            elif not result.success:
                payment_row.error_code = result.error_code
                payment_row.error_message = result.error_message
                notify_payment_failed(
                    self.external_services,
                    payment,
                    payment_trace_id,
                    amount_to_float=lambda value: float(to_decimal(value)),
                )

            create_payment_event(
                self.db,
                payment_uuid,
                "PAYMENT_CONFIRMED",
                next_status,
                {"result": sanitize_for_event(result.to_dict())},
            )
            self.db.commit()
            return payment
        except Exception:
            self.db.rollback()
            raise

    def cancel_payment(self, payment_id: str, reason: Optional[str] = None) -> Payment:
        try:
            payment = get_payment_or_raise(self.db, payment_id)
            payment_row = cast(Any, payment)
            current_status = cast(PaymentStatus, payment.status)
            if current_status not in [PaymentStatus.PENDING, PaymentStatus.APPROVED]:
                raise ValueError(f"El pago no puede ser cancelado en estado {current_status}")

            gateway = GatewayFactory.get_gateway(payment.gateway.value)
            if not gateway:
                raise ValueError(f"Gateway {payment.gateway.value} no disponible")

            gateway_payment_id = cast(str, payment.gateway_payment_id)
            result = gateway.cancel_payment(gateway_payment_id, reason)
            payment_uuid = cast(uuid.UUID, payment.id)
            if result.success:
                next_status = PaymentStatus.CANCELLED
                payment_row.status = next_status
                logger.info("[%s] Pago cancelado exitosamente", payment.trace_id)
            else:
                next_status = current_status
                payment_row.error_code = result.error_code
                payment_row.error_message = result.error_message
                logger.error("[%s] Error cancelando pago: %s", payment.trace_id, result.error_message)

            create_payment_event(
                self.db,
                payment_uuid,
                "PAYMENT_CANCELLED",
                next_status,
                {"reason": reason, "result": sanitize_for_event(result.to_dict())},
            )
            self.db.commit()
            return payment
        except Exception:
            self.db.rollback()
            raise

    def refund_payment(self, payment_id: str, amount: Optional[float] = None, reason: Optional[str] = None) -> Payment:
        try:
            payment = get_payment_or_raise(self.db, payment_id)
            payment_row = cast(Any, payment)
            current_status = cast(PaymentStatus, payment.status)
            if current_status != PaymentStatus.APPROVED:
                raise ValueError(
                    f"Solo se pueden reembolsar pagos APPROVED. "
                    f"Estado actual: {current_status}"
                )

            refund_amount = to_decimal(amount) if amount else to_decimal(payment.amount)
            available_for_refund = to_decimal(payment.amount) - to_decimal(payment.refunded_amount)
            if refund_amount > available_for_refund:
                raise ValueError(
                    f"Monto de reembolso ({float(refund_amount)}) excede el disponible "
                    f"({float(available_for_refund)})"
                )

            gateway = GatewayFactory.get_gateway(payment.gateway.value)
            if not gateway:
                raise ValueError(f"Gateway {payment.gateway.value} no disponible")

            gateway_payment_id = cast(str, payment.gateway_payment_id)
            payment_trace_id = cast(str, payment.trace_id)
            result = gateway.refund_payment(gateway_payment_id, float(refund_amount), reason)
            payment_uuid = cast(uuid.UUID, payment.id)
            if result.success:
                payment_row.refunded_amount = to_decimal(payment.refunded_amount) + refund_amount
                payment_row.refund_reason = reason
                payment_row.refunded_at = datetime.now(UTC)
                if to_decimal(payment.refunded_amount) >= to_decimal(payment.amount):
                    next_status = PaymentStatus.REFUNDED
                    payment_row.status = next_status
                else:
                    next_status = current_status

                logger.info("[%s] Reembolso exitoso: $%s de $%s", payment.trace_id, refund_amount, payment.amount)
                notify_payment_refunded(
                    self.external_services,
                    payment,
                    payment_trace_id,
                    amount_to_float=lambda value: float(to_decimal(value)),
                )
            else:
                next_status = current_status
                payment_row.error_code = result.error_code
                payment_row.error_message = result.error_message
                logger.error("[%s] Error en reembolso: %s", payment.trace_id, result.error_message)

            create_payment_event(
                self.db,
                payment_uuid,
                "PAYMENT_REFUNDED",
                next_status,
                {"amount": refund_amount, "reason": reason, "result": sanitize_for_event(result.to_dict())},
            )
            self.db.commit()
            return payment
        except Exception:
            self.db.rollback()
            raise

    def get_payment(self, payment_id: str) -> Payment:
        return get_payment_or_raise(self.db, payment_id)

    def get_payments_by_user(self, user_id: str, limit: int = 50, offset: int = 0) -> List[Payment]:
        return (
            self.db.query(Payment)
            .filter(Payment.user_id == user_id)
            .order_by(Payment.created_at.desc())
            .limit(limit)
            .offset(offset)
            .all()
        )

    def get_payments_by_order(self, order_id: str) -> List[Payment]:
        return (
            self.db.query(Payment)
            .filter(Payment.order_id == order_id)
            .order_by(Payment.created_at.desc())
            .all()
        )

    def _sanitize_for_event(self, value):
        return sanitize_for_event(value)
