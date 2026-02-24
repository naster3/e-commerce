"""Domain repositories module"""

from .notification_repo import NotificationRepository
from .template_repo import TemplateRepository
from .preference_repo import PreferenceRepository

__all__ = [
    'NotificationRepository',
    'TemplateRepository',
    'PreferenceRepository',
]