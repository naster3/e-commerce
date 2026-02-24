"""Domain entities module"""

from .notification import Notification, NotificationStatus
from .template import Template
from .user_preference import UserPreference

__all__ = [
    'Notification',
    'NotificationStatus',
    'Template',
    'UserPreference',
]