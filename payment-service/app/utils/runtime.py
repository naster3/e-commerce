"""Background runtime bootstrap for payment-service."""

from __future__ import annotations

import logging
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.runtime import env_flag


@dataclass
class RuntimeState:
    """Runtime state placeholder for async workers."""

    workers_enabled: bool = False
    started: bool = False


def bootstrap_background_workers(logger: logging.Logger | None = None) -> RuntimeState:
    """
    Centralized hook for future async workers.

    Payment service currently handles operations synchronously; this keeps startup
    wiring ready for queue consumers/schedulers without spreading logic in app.py.
    """
    logger = logger or logging.getLogger(__name__)
    enabled = env_flag("PAYMENT_ASYNC_WORKERS_ENABLED", default=False)
    state = RuntimeState(workers_enabled=enabled, started=False)

    if enabled:
        logger.info("PAYMENT_ASYNC_WORKERS_ENABLED=true but no worker is configured yet")
    return state


def shutdown_background_workers(
    _state: RuntimeState | None,
    logger: logging.Logger | None = None,
) -> None:
    """Shutdown hook placeholder for async infrastructure."""
    logger = logger or logging.getLogger(__name__)
    logger.debug("payment-service background runtime shutdown complete")
