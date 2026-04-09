import logging
from datetime import UTC, datetime
from typing import Any, Dict, List, Optional

from application.services.notification_delivery import NotificationDeliveryMixin
from application.services.notification_providers import (
    build_email_providers,
    build_sms_providers,
)
from application.services.notification_retry import NotificationRetryMixin
from application.services.preference_service import PreferenceService
from application.services.template_service import TemplateService
from domain.entities.notification import Notification, NotificationStatus
from domain.repositories.notification_repo import NotificationRepository
from domain.value_objects.channel import Channel
from domain.value_objects.locale import Locale
from infrastructure.cache.redis_client import redis_client


class NotificationService(NotificationDeliveryMixin, NotificationRetryMixin):
    """
    Core service for processing and sending notifications.
    Implements provider selection, fallback, and retry logic.
    """

    def __init__(
        self,
        notification_repo: NotificationRepository,
        template_service: Optional[TemplateService] = None,
        preference_service: Optional[PreferenceService] = None,
    ):
        self.notification_repo = notification_repo
        self.template_service = template_service
        self.preference_service = preference_service
        self.logger = logging.getLogger(__name__)
        self.email_providers = build_email_providers(self.logger)
        self.sms_providers = build_sms_providers(self.logger)

    def create_notification(self, event_data: Dict[str, Any]) -> Optional[Notification]:
        """Create notification from event data."""
        try:
            dedupe_key = event_data.get("meta", {}).get("dedupe_key") or event_data.get("event_id")
            if dedupe_key and redis_client.check_dedupe(dedupe_key):
                self.logger.info("Duplicate event detected: %s", dedupe_key)
                return None

            data = event_data.get("data", {})
            meta = event_data.get("meta", {})
            user_id = data.get("user_id")
            event_id = event_data.get("event_id")
            if not isinstance(event_id, str) or not event_id:
                self.logger.error("Missing or invalid event_id in event payload")
                return None

            if dedupe_key:
                existing_by_dedupe = self.notification_repo.find_by_dedupe_key(dedupe_key)
                if existing_by_dedupe is not None:
                    self.logger.info("Duplicate dedupe_key persisted: %s", dedupe_key)
                    return None

            existing_by_event = self.notification_repo.find_by_event_id(event_id)
            if existing_by_event is not None:
                self.logger.info("Duplicate event_id persisted: %s", event_id)
                return None

            event_name_raw = event_data.get("event_name", "")
            event_name = event_name_raw if isinstance(event_name_raw, str) else ""
            source_raw = event_data.get("source", "")
            event_source = source_raw if isinstance(source_raw, str) else ""

            channels_str = meta.get("channel_preferences", ["email"])
            channels = [Channel.from_string(ch) for ch in channels_str]

            locale = Locale.from_string(meta.get("locale", "en"))
            email = data.get("email")
            phone_e164 = data.get("phone_e164")

            if user_id and self.preference_service:
                preferences = self.preference_service.get_user_preferences(user_id)

                if not meta.get("locale"):
                    locale = preferences.locale
                if not email:
                    email = preferences.email
                if not phone_e164:
                    phone_e164 = preferences.phone_e164

                channels = self.preference_service.get_enabled_channels(user_id, channels)
                channels = [
                    channel
                    for channel in channels
                    if self.preference_service.should_send_notification(
                        user_id=user_id,
                        channel=channel,
                        event_name=event_name,
                        current_time=datetime.now(UTC).time(),
                    )
                ]

                if not channels:
                    self.logger.info(
                        "Skipping notification for user %s and event %s due to preferences",
                        user_id,
                        event_name,
                    )
                    return None

            notification = Notification(
                user_id=user_id,
                email=email,
                phone_e164=phone_e164,
                event_id=event_id,
                event_name=event_name,
                event_source=event_source,
                channels=channels,
                locale=locale,
                payload=data,
                variables=data,
                dedupe_key=dedupe_key,
                status=NotificationStatus.PENDING,
            )

            notification = self.notification_repo.save(notification)
            self.logger.info(
                "Created notification %s for event %s",
                notification.id,
                notification.event_name,
            )
            return notification

        except Exception as exc:
            self.logger.error("Failed to create notification: %s", exc)
            return None

    def send_notification(self, notification: Notification) -> bool:
        """Send notification through appropriate channels."""
        notification.mark_processing()
        self.notification_repo.save(notification)

        any_success = False
        failed_channels: List[str] = []

        for channel in notification.channels:
            self._apply_template(notification, channel)

            channel_success = False
            if channel == Channel.EMAIL:
                channel_success = self._send_email(notification)
            elif channel == Channel.SMS:
                channel_success = self._send_sms(notification)

            if channel_success:
                any_success = True
            else:
                failed_channels.append(channel.value)

        if any_success:
            notification.mark_sent(notification.provider_used or "multi_channel")
            if failed_channels:
                notification.error_message = f"Failed channels: {', '.join(failed_channels)}"
        else:
            failed_message = ", ".join(failed_channels) if failed_channels else "configured channels"
            notification.mark_failed(f"Failed to send via {failed_message}")

        self.notification_repo.save(notification)
        return any_success


