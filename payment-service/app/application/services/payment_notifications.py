"""Notificaciones derivadas del flujo de pagos."""

from __future__ import annotations

import logging


logger = logging.getLogger(__name__)


def notify_payment_approved(external_services, payment, trace_id: str, *, amount_to_float) -> None:
    try:
        external_services.update_order_payment_status(
            order_id=payment.order_id,
            payment_id=str(payment.id),
            payment_status="APPROVED",
            trace_id=trace_id,
        )
        external_services.send_payment_notification(
            payment_id=str(payment.id),
            user_id=payment.user_id,
            order_id=payment.order_id,
            status="APPROVED",
            amount=amount_to_float(payment.amount),
            currency=payment.currency,
            customer_email=payment.customer_email,
            trace_id=trace_id,
        )
    except Exception as exc:
        logger.error("[%s] Error enviando notificacion: %s", trace_id, str(exc))


def notify_payment_failed(external_services, payment, trace_id: str, *, amount_to_float) -> None:
    try:
        external_services.send_payment_notification(
            payment_id=str(payment.id),
            user_id=payment.user_id,
            order_id=payment.order_id,
            status=payment.status.value,
            amount=amount_to_float(payment.amount),
            currency=payment.currency,
            customer_email=payment.customer_email,
            error_message=payment.error_message,
            trace_id=trace_id,
        )
    except Exception as exc:
        logger.error("[%s] Error enviando notificacion: %s", trace_id, str(exc))


def notify_payment_refunded(external_services, payment, trace_id: str, *, amount_to_float) -> None:
    try:
        external_services.send_payment_notification(
            payment_id=str(payment.id),
            user_id=payment.user_id,
            order_id=payment.order_id,
            status="REFUNDED",
            amount=amount_to_float(payment.refunded_amount),
            currency=payment.currency,
            customer_email=payment.customer_email,
            trace_id=trace_id,
        )
    except Exception as exc:
        logger.error("[%s] Error enviando notificacion: %s", trace_id, str(exc))
