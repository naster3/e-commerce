# MIT License - Shopping Cart Service
"""
Capa de infraestructura.
"""
from infrastructure.cache import cache_client, CacheClient
from infrastructure.db import DatabaseConfig, db_config, get_db_session
from infrastructure.message_bus import message_bus, MessageBus
from infrastructure.models import Base, CartItemModel, CartModel
from infrastructure.repositories import CartRepository, SQLAlchemyCartRepository
from infrastructure.runtime import RuntimeState, bootstrap_background_workers, shutdown_background_workers
from infrastructure.security import (
    generate_jwt,
    get_trace_id,
    require_auth,
    verify_api_key,
    verify_jwt,
)
from infrastructure.unit_of_work import SQLAlchemyUnitOfWork, UnitOfWork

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
    "require_auth",
]
