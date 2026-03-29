# MIT License - Shopping Cart Service
"""
Capa de infraestructura.
"""
from .cache import CacheClient, cache_client
from .db import DatabaseConfig, db_config, get_db_session
from .message_bus import MessageBus, message_bus
from .models import Base, CartItemModel, CartModel
from .repositories import CartRepository, SQLAlchemyCartRepository
from .runtime import RuntimeState, bootstrap_background_workers, shutdown_background_workers
from .security import (
    generate_jwt,
    get_trace_id,
    verify_api_key,
    verify_jwt,
)
from .unit_of_work import SQLAlchemyUnitOfWork, UnitOfWork

__all__ = [
    "Base",
    "CartModel",
    "CartItemModel",
    "DatabaseConfig",
    "db_config",
    "get_db_session",
    "CartRepository",
    "SQLAlchemyCartRepository",
    "UnitOfWork",
    "SQLAlchemyUnitOfWork",
    "CacheClient",
    "cache_client",
    "MessageBus",
    "message_bus",
    "RuntimeState",
    "bootstrap_background_workers",
    "shutdown_background_workers",
    "generate_jwt",
    "verify_jwt",
    "verify_api_key",
    "get_trace_id",
]
