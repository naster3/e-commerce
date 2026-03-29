"""Framework-neutral service wiring for notification-service."""

from __future__ import annotations

import logging
from pathlib import Path

from application.services.notification_service import NotificationService
from application.services.preference_service import PreferenceService
from application.services.template_service import TemplateService
from config.settings import settings
from infrastructure.db.notification_repo_impl import SQLAlchemyNotificationRepository
from infrastructure.db.preference_repo_impl import SQLAlchemyPreferenceRepository
from infrastructure.db.template_repo_impl import SQLAlchemyTemplateRepository


logger = logging.getLogger(__name__)
notification_repo = SQLAlchemyNotificationRepository()
template_repo = SQLAlchemyTemplateRepository()
preference_repo = SQLAlchemyPreferenceRepository()
template_service = TemplateService(
    template_repo=template_repo,
    template_dir=str(Path(__file__).resolve().parent / "templates"),
)
preference_service = PreferenceService(preference_repo=preference_repo)
notification_service = NotificationService(
    notification_repo=notification_repo,
    template_service=template_service,
    preference_service=preference_service,
)


def get_logger():
    return logger


def get_settings():
    return settings


def get_notification_repo():
    return notification_repo


def get_notification_service():
    return notification_service
