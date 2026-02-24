"""Runtime dependency accessors for orders routes."""

from __future__ import annotations

from api import orders_blueprint as _orders_blueprint_module


def _blueprint_module():
    # Keep a direct module reference resolved during app bootstrap.
    # This avoids runtime import failures inside the monolith after module purge.
    return _orders_blueprint_module


def get_logger():
    return _blueprint_module().logger


def get_order_service():
    return _blueprint_module().order_service


def create_session():
    return _blueprint_module().SessionLocal()


def create_uow(db_session):
    return _blueprint_module().UnitOfWork(db_session)
