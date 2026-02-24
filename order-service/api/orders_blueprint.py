"""Orders blueprint wiring and modular route registration."""

from __future__ import annotations

import logging

from flask import Blueprint

from application.services import OrderService
from application.unit_of_work import UnitOfWork
from infrastructure.db import SessionLocal
from infrastructure.payment.mock import MockPaymentProvider
from infrastructure.shipping.mock import MockShippingProvider

logger = logging.getLogger(__name__)

orders_bp = Blueprint("orders", __name__, url_prefix="/api/v1/orders")

# Service wiring kept at module scope for test monkeypatch compatibility.
payment_provider = MockPaymentProvider(success_rate=0.95)
shipping_provider = MockShippingProvider()
order_service = OrderService(payment_provider, shipping_provider)

# Route registration
from api.orders_routes import commands as _commands  # noqa: E402,F401
from api.orders_routes import queries as _queries  # noqa: E402,F401

__all__ = [
    "orders_bp",
    "logger",
    "SessionLocal",
    "UnitOfWork",
    "order_service",
]
