"""Delivery helpers for NotificationService."""

from __future__ import annotations

import logging
from typing import Any

from domain.value_objects.channel import Channel
from infrastructure.cache.redis_client import redis_client
from config.settings import settings


class NotificationDeliveryMixin:
    # Declared for static type-checkers; concrete values are set by NotificationService.
    logger: logging.Logger
    email_providers: dict[str, Any]
    sms_providers: dict[str, Any]
    template_service: Any

    def _send_email(self, notification) -> bool:
        """Send email with fallback."""
        if not notification.email:
            self.logger.warning("No email address provided")
            return False

        rate_key = f"rate_limit:email:{notification.email}"
        if not redis_client.set_rate_limit(rate_key, settings.RATE_LIMIT_EMAIL, 60):
            self.logger.warning("Rate limit exceeded for email: %s", notification.email)
            return False

        subject = notification.subject or f"Notification: {notification.event_name}"
        body_html = notification.body
        body_text = notification.body or "Notification from our system"

        email_config = settings.email_provider_config
        preferred = email_config.get("PREFERRED", "smtp")
        fallback = email_config.get("FALLBACK", "")

        providers_to_try = [preferred]
        if fallback:
            providers_to_try.append(fallback)

        for provider_name in providers_to_try:
            provider = self.email_providers.get(provider_name)
            if provider:
                try:
                    success = provider.send(
                        to_email=notification.email,
                        subject=subject,
                        body_html=body_html,
                        body_text=body_text,
                    )
                    if success:
                        notification.provider_used = f"email_{provider_name}"
                        return True
                except Exception as exc:
                    self.logger.error("Email provider %s failed: %s", provider_name, exc)

        return False

    def _send_sms(self, notification) -> bool:
        """Send SMS with fallback."""
        if not notification.phone_e164:
            self.logger.warning("No phone number provided")
            return False

        rate_key = f"rate_limit:sms:{notification.phone_e164}"
        if not redis_client.set_rate_limit(rate_key, settings.RATE_LIMIT_SMS, 60):
            self.logger.warning("Rate limit exceeded for SMS: %s", notification.phone_e164)
            return False

        message = notification.body or f"Notification: {notification.event_name}"

        sms_config = settings.sms_provider_config
        preferred = sms_config.get("PREFERRED", "twilio")
        fallback = sms_config.get("FALLBACK", "")

        providers_to_try = [preferred]
        if fallback:
            providers_to_try.append(fallback)

        for provider_name in providers_to_try:
            provider = self.sms_providers.get(provider_name)
            if provider:
                try:
                    success = provider.send(
                        to_phone=notification.phone_e164,
                        message=message,
                    )
                    if success:
                        notification.provider_used = f"sms_{provider_name}"
                        return True
                except Exception as exc:
                    self.logger.error("SMS provider %s failed: %s", provider_name, exc)

        return False

    def _apply_template(self, notification, channel: Channel) -> None:
        """
        Render and apply template content for a channel.
        Falls back to current values when templates are unavailable.
        """
        if not self.template_service:
            return

        if channel == Channel.EMAIL and notification.subject and notification.body:
            return
        if channel == Channel.SMS and notification.body:
            return

        variables = {}
        if notification.payload:
            variables.update(notification.payload)
        if notification.variables:
            variables.update(notification.variables)

        try:
            rendered = self.template_service.render_template(
                event_name=notification.event_name,
                channel=channel,
                locale=notification.locale,
                variables=variables,
            )
        except Exception as exc:
            self.logger.error("Template rendering failed for %s: %s", channel.value, exc)
            return

        if channel == Channel.EMAIL:
            if not notification.subject:
                notification.subject = rendered.get("subject")
            if not notification.body:
                notification.body = rendered.get("body_html") or rendered.get("body_text")
        elif channel == Channel.SMS and not notification.body:
            notification.body = rendered.get("body_text") or rendered.get("body_html")


