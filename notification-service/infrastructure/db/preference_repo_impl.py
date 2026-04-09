from typing import Any, Optional, cast as t_cast
from datetime import time

from domain.entities.user_preference import UserPreference
from domain.repositories.preference_repo import PreferenceRepository
from domain.value_objects.channel import Channel
from domain.value_objects.locale import Locale
from infrastructure.db.models import UserPreferenceModel
from infrastructure.db.database import db


class SQLAlchemyPreferenceRepository(PreferenceRepository):
    """Concrete implementation of PreferenceRepository using SQLAlchemy"""
    
    def _to_model(self, preference: UserPreference) -> UserPreferenceModel:
        """Convert domain entity to SQLAlchemy model"""
        return UserPreferenceModel(
            user_id=preference.user_id,
            enabled_channels=[ch.value for ch in preference.enabled_channels],
            disabled_events=preference.disabled_events,
            locale=preference.locale.value,
            quiet_hours_start=preference.quiet_hours_start.isoformat() if preference.quiet_hours_start else None,
            quiet_hours_end=preference.quiet_hours_end.isoformat() if preference.quiet_hours_end else None,
            email=preference.email,
            phone_e164=preference.phone_e164,
            rate_limit_overrides=preference.rate_limit_overrides,
        )
    
    def _to_entity(self, model: UserPreferenceModel) -> UserPreference:
        """Convert SQLAlchemy model to domain entity"""
        # Parse time strings
        quiet_start = None
        quiet_end = None

        quiet_hours_start = t_cast(Optional[str], model.quiet_hours_start)
        quiet_hours_end = t_cast(Optional[str], model.quiet_hours_end)
        enabled_channels_raw = t_cast(Optional[list[str]], model.enabled_channels)
        disabled_events_raw = t_cast(Optional[list[str]], model.disabled_events)
        rate_limit_overrides_raw = t_cast(Optional[dict[str, Any]], model.rate_limit_overrides)

        if quiet_hours_start:
            try:
                parts = quiet_hours_start.split(":")
                quiet_start = time(
                    int(parts[0]),
                    int(parts[1]),
                    int(parts[2]) if len(parts) > 2 else 0,
                )
            except Exception:
                pass

        if quiet_hours_end:
            try:
                parts = quiet_hours_end.split(":")
                quiet_end = time(
                    int(parts[0]),
                    int(parts[1]),
                    int(parts[2]) if len(parts) > 2 else 0,
                )
            except Exception:
                pass

        return UserPreference(
            user_id=t_cast(str, model.user_id),
            enabled_channels=[
                Channel.from_string(ch) for ch in (enabled_channels_raw or ["email"])
            ],
            disabled_events=disabled_events_raw or [],
            locale=Locale.from_string(t_cast(Optional[str], model.locale) or "en"),
            quiet_hours_start=quiet_start,
            quiet_hours_end=quiet_end,
            email=t_cast(Optional[str], model.email),
            phone_e164=t_cast(Optional[str], model.phone_e164),
            rate_limit_overrides=rate_limit_overrides_raw or {},
        )
    
    def save(self, preference: UserPreference) -> UserPreference:
        """Save or update user preferences"""
        with db.get_session() as session:
            existing = session.query(UserPreferenceModel).filter_by(
                user_id=preference.user_id
            ).first()
            
            if existing:
                # Update existing
                for key, value in self._to_model(preference).__dict__.items():
                    if not key.startswith('_'):
                        setattr(existing, key, value)
                session.flush()
                return self._to_entity(existing)
            else:
                # Create new
                model = self._to_model(preference)
                session.add(model)
                session.flush()
                return self._to_entity(model)
    
    def find_by_user_id(self, user_id: str) -> Optional[UserPreference]:
        """Find preferences by user ID"""
        with db.get_session() as session:
            model = session.query(UserPreferenceModel).filter_by(
                user_id=user_id
            ).first()
            return self._to_entity(model) if model else None
    
    def delete(self, user_id: str) -> bool:
        """Delete user preferences"""
        with db.get_session() as session:
            model = session.query(UserPreferenceModel).filter_by(
                user_id=user_id
            ).first()
            
            if model:
                session.delete(model)
                return True
            
            return False


