"""RabbitMQ runtime bootstrap helpers for notification-service."""

from __future__ import annotations

import logging
import sys
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, TYPE_CHECKING

from application.services.notification_service import NotificationService

if TYPE_CHECKING:
    from infrastructure.mq.consumer import RabbitMQConsumer
    from infrastructure.mq.publisher import RabbitMQPublisher

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.runtime import can_start_in_debug_reloader, env_flag


@dataclass
class MQRuntimeState:
    """Runtime state for RabbitMQ resources."""

    consumer_enabled: bool = False
    publisher_enabled: bool = False
    consumer: Optional["RabbitMQConsumer"] = None
    consumer_thread: Optional[threading.Thread] = None
    publisher: Optional["RabbitMQPublisher"] = None


def _is_enabled(env_name: str, default: bool = False) -> bool:
    return env_flag(env_name, default=default)


def _can_start_background_workers(debug: bool) -> bool:
    """
    Avoid double-start when Flask debug reloader is active.
    Child process has WERKZEUG_RUN_MAIN=true.
    """
    return can_start_in_debug_reloader(debug)


def _build_event_callback(
    notification_service: NotificationService,
    logger: logging.Logger,
):
    def callback(event_data) -> bool:
        try:
            notification = notification_service.create_notification(event_data)
            if not notification:
                # Duplicate/preference skip is treated as handled.
                return True
            return notification_service.send_notification(notification)
        except Exception as exc:  # pragma: no cover - defensive
            logger.error("Error processing MQ event: %s", exc)
            return False

    return callback


def bootstrap_mq_runtime(
    *,
    notification_service: NotificationService,
    logger: Optional[logging.Logger] = None,
    debug: bool = False,
) -> MQRuntimeState:
    """Initialize publisher/consumer wiring according to environment flags."""
    logger = logger or logging.getLogger(__name__)
    state = MQRuntimeState(
        consumer_enabled=_is_enabled("NOTIFICATION_MQ_CONSUMER_ENABLED", default=False),
        publisher_enabled=_is_enabled("NOTIFICATION_MQ_PUBLISHER_ENABLED", default=False),
    )

    if not state.consumer_enabled and not state.publisher_enabled:
        return state

    if not _can_start_background_workers(debug):
        logger.info("Skipping MQ bootstrap in Flask reloader parent process")
        return state

    if state.publisher_enabled:
        try:
            from infrastructure.mq.publisher import get_publisher

            state.publisher = get_publisher()
            logger.info("RabbitMQ publisher initialized")
        except Exception as exc:
            logger.warning("RabbitMQ publisher initialization failed: %s", exc)

    if state.consumer_enabled:
        try:
            from infrastructure.mq.consumer import create_consumer

            callback = _build_event_callback(notification_service, logger)
            state.consumer = create_consumer(callback)
            state.consumer_thread = threading.Thread(
                target=state.consumer.start_consuming,
                name="notification-rmq-consumer",
                daemon=True,
            )
            state.consumer_thread.start()
            logger.info("RabbitMQ consumer thread started")
        except Exception as exc:
            logger.warning("RabbitMQ consumer initialization failed: %s", exc)
            state.consumer = None
            state.consumer_thread = None

    return state


def shutdown_mq_runtime(
    state: Optional[MQRuntimeState],
    logger: Optional[logging.Logger] = None,
) -> None:
    """Gracefully stop MQ resources."""
    if not state:
        return

    logger = logger or logging.getLogger(__name__)

    if state.consumer:
        try:
            state.consumer.stop_consuming()
        except Exception as exc:
            logger.debug("Error stopping RabbitMQ consumer: %s", exc)
        try:
            state.consumer.close()
        except Exception as exc:
            logger.debug("Error closing RabbitMQ consumer: %s", exc)

    if state.publisher:
        try:
            from infrastructure.mq.publisher import close_publisher

            close_publisher()
        except Exception as exc:
            logger.debug("Error closing RabbitMQ publisher: %s", exc)
