"""Framework-neutral service wiring for notification-service."""

from __future__ import annotations

from functools import lru_cache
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


@lru_cache(maxsize=1)
def _template_dir() -> str:
    """Devuelve la ruta de templates usada por el servicio."""

    return str(Path(__file__).resolve().parent / "templates")


@lru_cache(maxsize=1)
def get_notification_repo():
    """Crea una sola instancia del repositorio de notificaciones.

    Se construye bajo demanda para evitar side effects de import innecesarios
    cuando el modulo solo se carga para tests, tooling o bootstrap ligero.
    """

    return SQLAlchemyNotificationRepository()


@lru_cache(maxsize=1)
def get_template_repo():
    """Crea una sola instancia del repositorio de templates."""

    return SQLAlchemyTemplateRepository()


@lru_cache(maxsize=1)
def get_preference_repo():
    """Crea una sola instancia del repositorio de preferencias."""

    return SQLAlchemyPreferenceRepository()


@lru_cache(maxsize=1)
def get_template_service():
    """Compone el servicio de templates cuando alguna capa lo necesita."""

    return TemplateService(
        template_repo=get_template_repo(),
        template_dir=_template_dir(),
    )


@lru_cache(maxsize=1)
def get_preference_service():
    """Compone el servicio de preferencias con dependencias reales."""

    return PreferenceService(preference_repo=get_preference_repo())


@lru_cache(maxsize=1)
def get_notification_service():
    """Compone el servicio principal solo en el primer acceso."""

    return NotificationService(
        notification_repo=get_notification_repo(),
        template_service=get_template_service(),
        preference_service=get_preference_service(),
    )


def get_logger():
    return logger


def get_settings():
    return settings
