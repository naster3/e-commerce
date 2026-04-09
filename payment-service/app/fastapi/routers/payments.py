"""Fachada del router de pagos."""

from __future__ import annotations

from fastapi import APIRouter, Request

from ...application.services import PaymentService
from .payment_read_routes import register_payment_read_routes
from .payment_write_routes import register_payment_write_routes


router = APIRouter(prefix="/api/payments", tags=["payments"])


def _trace_id(request: Request) -> str | None:
    return getattr(request.state, "trace_id", None)


register_payment_write_routes(
    router,
    trace_id_getter=_trace_id,
    payment_service_factory=lambda db: PaymentService(db),
)
register_payment_read_routes(
    router,
    trace_id_getter=_trace_id,
    payment_service_factory=lambda db: PaymentService(db),
)
