"""
Infrastructure - Capa de infraestructura (persistencia, adaptadores externos)
"""
from infrastructure.db import engine, SessionLocal, get_db, get_db_context
from infrastructure.models import Base, OrderModel, OrderItemModel, OutboxEventModel, IdempotencyKeyModel
from infrastructure.repositories import OrderRepository
from infrastructure.outbox import OutboxRepository
from infrastructure.auth import require_auth, require_roles, generate_jwt
from infrastructure.runtime import RuntimeState, bootstrap_background_workers, shutdown_background_workers

__all__ = [
    'engine', 'SessionLocal', 'get_db', 'get_db_context',
    'Base', 'OrderModel', 'OrderItemModel', 'OutboxEventModel', 'IdempotencyKeyModel',
    'OrderRepository', 'OutboxRepository',
    'require_auth', 'require_roles', 'generate_jwt',
    'RuntimeState', 'bootstrap_background_workers', 'shutdown_background_workers',
]
