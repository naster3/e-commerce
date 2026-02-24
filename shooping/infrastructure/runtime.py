# MIT License - Shopping Cart Service
"""Background/runtime bootstrap for cart service."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from infrastructure.message_bus import message_bus


@dataclass
class RuntimeState:
    """Runtime state for cart-service async hooks."""

    event_handlers_registered: int = 0
    started: bool = False


def bootstrap_background_workers(logger: logging.Logger | None = None) -> RuntimeState:
    """
    Bootstrap point for messaging/runtime dependencies.

    Cart service currently uses in-process message bus handlers; this keeps the
    same startup pattern as other services and allows external consumers later.
    """
    logger = logger or logging.getLogger(__name__)
    handlers = sum(len(handler_list) for handler_list in message_bus.handlers.values())
    state = RuntimeState(event_handlers_registered=handlers, started=True)
    logger.info("Cart message bus initialized with %s handler(s)", handlers)
    return state


def shutdown_background_workers(
    _state: RuntimeState | None,
    logger: logging.Logger | None = None,
) -> None:
    """Shutdown hook for runtime dependencies."""
    logger = logger or logging.getLogger(__name__)
    logger.debug("cart-service background runtime shutdown complete")
