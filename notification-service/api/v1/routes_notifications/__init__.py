"""Notification routes package."""

from __future__ import annotations

import logging
from pathlib import Path

from flask import Blueprint

from application.services.notification_service import NotificationService
from application.services.preference_service import PreferenceService
from application.services.template_service import TemplateService
from config.settings import settings
from infrastructure.db.notification_repo_impl import SQLAlchemyNotificationRepository
from infrastructure.db.preference_repo_impl import SQLAlchemyPreferenceRepository
from infrastructure.db.template_repo_impl import SQLAlchemyTemplateRepository

bp = Blueprint("notifications", __name__, url_prefix="/api/v1")
logger = logging.getLogger(__name__)

# Service wiring
notification_repo = SQLAlchemyNotificationRepository()
template_repo = SQLAlchemyTemplateRepository()
preference_repo = SQLAlchemyPreferenceRepository()

template_service = TemplateService(
    template_repo=template_repo,
    template_dir=str(Path(__file__).resolve().parents[2] / "templates"),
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


# Register route modules
from . import notifications  # noqa: E402,F401
from . import test_notification  # noqa: E402,F401
from . import webhook  # noqa: E402,F401

__all__ = [
    "bp",
    "logger",
    "settings",
    "notification_repo",
    "template_repo",
    "preference_repo",
    "template_service",
    "preference_service",
    "notification_service",
    "get_logger",
    "get_settings",
    "get_notification_repo",
    "get_notification_service",
]

