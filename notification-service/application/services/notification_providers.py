"""Provider bootstrap for notifications."""

from __future__ import annotations

from config.settings import settings
from infrastructure.email.sendgrid_provider import SendGridProvider
from infrastructure.email.smtp_provider import SMTPProvider
from infrastructure.sms.aws_sns_provider import AWSSNSProvider
from infrastructure.sms.twilio_provider import TwilioProvider


def build_email_providers(logger) -> dict:
    providers = {}

    try:
        if "smtp" in settings.EMAIL_PROVIDER.lower():
            providers["smtp"] = SMTPProvider()
    except Exception as exc:
        logger.warning("SMTP provider initialization failed: %s", exc)

    try:
        if "sendgrid" in settings.EMAIL_PROVIDER.lower():
            providers["sendgrid"] = SendGridProvider()
    except Exception as exc:
        logger.warning("SendGrid provider initialization failed: %s", exc)

    return providers


def build_sms_providers(logger) -> dict:
    providers = {}

    try:
        if "twilio" in settings.SMS_PROVIDER.lower():
            providers["twilio"] = TwilioProvider()
    except Exception as exc:
        logger.warning("Twilio provider initialization failed: %s", exc)

    try:
        if "sns" in settings.SMS_PROVIDER.lower():
            providers["sns"] = AWSSNSProvider()
    except Exception as exc:
        logger.warning("AWS SNS provider initialization failed: %s", exc)

    return providers


