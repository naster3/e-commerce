"""
Notification Service Backend
A robust microservice for sending email and SMS notifications.
"""

__version__ = '1.0.0'
__author__ = 'Notification Service Team'

# Quick imports for common use
try:
    from .domain import Notification, Channel, Locale
    from .application import NotificationService
    from .infrastructure import db, redis_client
    from .config import settings
except ImportError:
    # Fallback for flat-module imports (e.g., pytest collection in monorepo setups).
    from domain import Notification, Channel, Locale
    from application import NotificationService
    from infrastructure import db, redis_client
    from config import settings

__all__ = [
    'Notification',
    'Channel',
    'Locale',
    'NotificationService',
    'db',
    'redis_client',
    'settings',
]
