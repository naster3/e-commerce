"""Retry helpers for NotificationService."""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from config.settings import settings


class NotificationRetryMixin:
    # Declared for static type-checkers; concrete values are set by NotificationService.
    notification_repo: Any
    logger: logging.Logger

    def send_notification(self, notification: Any) -> bool: ...

    def retry_notification(self, notification_id: UUID) -> bool:
        """Retry a failed notification."""
        notification = self.notification_repo.find_by_id(notification_id)

        if not notification:
            self.logger.error("Notification %s not found", notification_id)
            return False

        if not notification.can_retry():
            self.logger.warning("Notification %s cannot be retried", notification_id)
            return False

        return self.send_notification(notification)

    def process_retries(self):
        """Process retryable notifications (called by background worker)."""
        retryable = self.notification_repo.find_retryable(limit=100)

        for notification in retryable:
            if notification.attempts < len(settings.RETRY_DELAYS):
                delay = settings.RETRY_DELAYS[notification.attempts]
            else:
                delay = settings.RETRY_DELAYS[-1]

            if notification.updated_at:
                now_utc = datetime.now(UTC)
                updated_at = notification.updated_at
                if updated_at.tzinfo is None:
                    updated_at = updated_at.replace(tzinfo=UTC)
                time_since_update = (now_utc - updated_at).total_seconds()
                if time_since_update < delay:
                    continue

            self.logger.info(
                "Retrying notification %s (attempt %s)",
                notification.id,
                notification.attempts + 1,
            )
            self.send_notification(notification)


