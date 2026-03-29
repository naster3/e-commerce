"""
Infrastructure - Capa de infraestructura (persistencia, adaptadores externos)
"""
from .auth import generate_jwt
from .db import SessionLocal, engine, get_db, get_db_context
from .models import Base, IdempotencyKeyModel, OrderItemModel, OrderModel, OutboxEventModel
from .outbox import OutboxRepository
from .repositories import OrderRepository
from .runtime import RuntimeState, bootstrap_background_workers, shutdown_background_workers

__all__ = [
    'engine', 'SessionLocal', 'get_db', 'get_db_context',
    'Base', 'OrderModel', 'OrderItemModel', 'OutboxEventModel', 'IdempotencyKeyModel',
    'OrderRepository', 'OutboxRepository',
    'generate_jwt',
    'RuntimeState', 'bootstrap_background_workers', 'shutdown_background_workers',
]
