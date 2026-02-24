"""Database infrastructure module"""

from .database import db, Database
from .models import (
    Base,
    NotificationModel,
    TemplateModel,
    UserPreferenceModel,
    NotificationStatusDB
)
from .notification_repo_impl import SQLAlchemyNotificationRepository
from .template_repo_impl import SQLAlchemyTemplateRepository
from .preference_repo_impl import SQLAlchemyPreferenceRepository

__all__ = [
    # Database
    'db',
    'Database',
    # Models
    'Base',
    'NotificationModel',
    'TemplateModel',
    'UserPreferenceModel',
    'NotificationStatusDB',
    # Repository Implementations
    'SQLAlchemyNotificationRepository',
    'SQLAlchemyTemplateRepository',
    'SQLAlchemyPreferenceRepository',
]