"""Framework-neutral service wiring for the order service."""

from __future__ import annotations

import logging

from application.services import OrderService
from application.unit_of_work import UnitOfWork
from infrastructure.db import SessionLocal
from infrastructure.payment.mock import MockPaymentProvider
from infrastructure.shipping.mock import MockShippingProvider


logger = logging.getLogger(__name__)
payment_provider = MockPaymentProvider(success_rate=0.95)
shipping_provider = MockShippingProvider()
order_service = OrderService(payment_provider, shipping_provider)


def get_logger():
    return logger


def get_order_service():
    return order_service


def create_session():
    return SessionLocal()


def create_uow(db_session):
    return UnitOfWork(db_session)
