"""Background runtime bootstrap for order-service."""

from __future__ import annotations

import importlib.util
import logging
import os
import sys
import threading
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

from .db import get_db_context
from .outbox import OutboxRepository

ROOT_DIR = Path(__file__).resolve().parents[2]


def _ensure_shared_package() -> None:
    existing = sys.modules.get("shared")
    if isinstance(existing, ModuleType):
        return

    shared_init = ROOT_DIR / "shared" / "__init__.py"
    spec = importlib.util.spec_from_file_location(
        "shared",
        str(shared_init),
        submodule_search_locations=[str(shared_init.parent)],
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load shared package from {shared_init}")

    module = importlib.util.module_from_spec(spec)
    sys.modules["shared"] = module
    spec.loader.exec_module(module)


_ensure_shared_package()

from shared.runtime import can_start_in_debug_reloader, env_flag


@dataclass
class RuntimeState:
    """Runtime state placeholder for async workers."""

    outbox_dispatcher_enabled: bool = False
    started: bool = False
    worker_thread: threading.Thread | None = None
    stop_event: threading.Event | None = None


def _parse_int_env(name: str, default: int, min_value: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        value = int(raw)
    except ValueError:
        return default
    return value if value >= min_value else default


def _parse_float_env(name: str, default: float, min_value: float) -> float:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        value = float(raw)
    except ValueError:
        return default
    return value if value >= min_value else default


def _can_start_workers() -> bool:
    """Avoid double worker startup when the development reloader is enabled."""
    return can_start_in_debug_reloader(
        env_flag("APP_DEBUG", default=env_flag("DEBUG", default=False))
    )


def _dispatch_outbox_batch(batch_size: int, logger: logging.Logger) -> int:
    """Process one outbox batch and mark processed events."""
    with get_db_context() as db:
        outbox_repo = OutboxRepository(db)
        events = outbox_repo.get_unprocessed_events(limit=batch_size)

        processed = 0
        for event in events:
            event_id_raw = getattr(event, "event_id", "")
            event_id = event_id_raw if isinstance(event_id_raw, str) else str(event_id_raw)
            # Placeholder dispatch: event is acknowledged in outbox so retries can be built later.
            logger.info(
                "Dispatching outbox event %s type=%s aggregate=%s",
                event_id,
                event.event_type,
                event.aggregate_id,
            )
            outbox_repo.mark_as_processed(event_id)
            processed += 1
        return processed


def _dispatcher_loop(
    *,
    stop_event: threading.Event,
    poll_seconds: float,
    batch_size: int,
    max_backoff_seconds: float,
    logger: logging.Logger,
) -> None:
    failure_count = 0
    while not stop_event.is_set():
        try:
            _dispatch_outbox_batch(batch_size=batch_size, logger=logger)
            failure_count = 0
            stop_event.wait(poll_seconds)
        except Exception as exc:  # pragma: no cover - defensive runtime logging
            failure_count += 1
            backoff_seconds = min(
                max_backoff_seconds,
                poll_seconds * (2 ** min(failure_count - 1, 6)),
            )
            logger.error("Outbox dispatcher iteration failed: %s", exc, exc_info=True)
            stop_event.wait(backoff_seconds)


def bootstrap_background_workers(logger: logging.Logger | None = None) -> RuntimeState:
    """
    Bootstrap point for async infrastructure.

    This service already persists domain events in an outbox table; this hook keeps
    startup wiring centralized so an outbox dispatcher can be plugged in later.
    """
    logger = logger or logging.getLogger(__name__)
    enabled = env_flag("ORDER_OUTBOX_DISPATCHER_ENABLED", default=False)
    state = RuntimeState(outbox_dispatcher_enabled=enabled, started=False)

    if enabled:
        if not _can_start_workers():
            logger.info("Skipping outbox dispatcher in reloader parent process")
            return state

        batch_size = _parse_int_env("ORDER_OUTBOX_BATCH_SIZE", default=50, min_value=1)
        poll_seconds = _parse_float_env("ORDER_OUTBOX_POLL_SECONDS", default=2.0, min_value=0.1)
        max_backoff_seconds = _parse_float_env(
            "ORDER_OUTBOX_MAX_BACKOFF_SECONDS",
            default=30.0,
            min_value=poll_seconds,
        )

        stop_event = threading.Event()
        worker_thread = threading.Thread(
            target=_dispatcher_loop,
            kwargs={
                "stop_event": stop_event,
                "poll_seconds": poll_seconds,
                "batch_size": batch_size,
                "max_backoff_seconds": max_backoff_seconds,
                "logger": logger,
            },
            name="order-outbox-dispatcher",
            daemon=True,
        )
        worker_thread.start()

        state.started = True
        state.worker_thread = worker_thread
        state.stop_event = stop_event
        logger.info(
            "Outbox dispatcher started (batch=%s poll_seconds=%s max_backoff=%s)",
            batch_size,
            poll_seconds,
            max_backoff_seconds,
        )
    return state


def shutdown_background_workers(
    state: RuntimeState | None,
    logger: logging.Logger | None = None,
) -> None:
    """Shutdown hook placeholder for async infrastructure."""
    logger = logger or logging.getLogger(__name__)
    if state and state.stop_event:
        state.stop_event.set()
    if state and state.worker_thread and state.worker_thread.is_alive():
        state.worker_thread.join(timeout=5)
    logger.debug("order-service background runtime shutdown complete")
