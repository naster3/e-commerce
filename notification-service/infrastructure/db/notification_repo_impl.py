from typing import List, Optional, cast as t_cast
from uuid import UUID
from datetime import datetime
from sqlalchemy import String, cast, false

from domain.entities.notification import Notification, NotificationStatus
from domain.repositories.notification_repo import NotificationRepository
from domain.value_objects.channel import Channel
from domain.value_objects.locale import Locale
from infrastructure.db.models import NotificationModel, NotificationStatusDB
from infrastructure.db.database import db


class SQLAlchemyNotificationRepository(NotificationRepository):
    """Concrete implementation of NotificationRepository using SQLAlchemy"""

    def _apply_common_filters(
        self,
        query,
        status: Optional[NotificationStatus] = None,
        channel: Optional[str] = None,
        user_id: Optional[str] = None,
        event_name: Optional[str] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
    ):
        """Apply shared filter set for list/count queries."""
        if status:
            query = query.filter(NotificationModel.status == NotificationStatusDB[status.name])

        if channel:
            try:
                normalized_channel = Channel.from_string(channel).value
            except ValueError:
                return query.filter(false())

            # Channels are persisted as JSON array, e.g. ["email", "sms"].
            query = query.filter(cast(NotificationModel.channels, String).like(f'%"{normalized_channel}"%'))

        if user_id:
            query = query.filter(NotificationModel.user_id == user_id)
        if event_name:
            query = query.filter(NotificationModel.event_name == event_name)
        if from_date:
            query = query.filter(NotificationModel.created_at >= from_date)
        if to_date:
            query = query.filter(NotificationModel.created_at <= to_date)

        return query
    
    def _to_model(self, notification: Notification) -> NotificationModel:
        """Convert domain entity to SQLAlchemy model"""
        return NotificationModel(
            id=notification.id,
            user_id=notification.user_id,
            email=notification.email,
            phone_e164=notification.phone_e164,
            event_id=notification.event_id,
            event_name=notification.event_name,
            event_source=notification.event_source,
            channels=[ch.value for ch in notification.channels],
            locale=notification.locale.value,
            template_id=notification.template_id,
            subject=notification.subject,
            body=notification.body,
            payload=notification.payload,
            variables=notification.variables,
            status=NotificationStatusDB[notification.status.name],
            attempts=notification.attempts,
            max_attempts=notification.max_attempts,
            provider_used=notification.provider_used,
            error_message=notification.error_message,
            dedupe_key=notification.dedupe_key,
            created_at=notification.created_at,
            updated_at=notification.updated_at,
            sent_at=notification.sent_at,
            failed_at=notification.failed_at,
        )
    
    def _to_entity(self, model: NotificationModel) -> Notification:
        """Convert SQLAlchemy model to domain entity"""
        channels_raw = t_cast(Optional[list[str]], model.channels) or []

        return Notification(
            id=t_cast(UUID, model.id),
            user_id=t_cast(Optional[str], model.user_id),
            email=t_cast(Optional[str], model.email),
            phone_e164=t_cast(Optional[str], model.phone_e164),
            event_id=t_cast(str, model.event_id),
            event_name=t_cast(str, model.event_name),
            event_source=t_cast(str, model.event_source),
            channels=[Channel.from_string(ch) for ch in channels_raw],
            locale=Locale.from_string(t_cast(Optional[str], model.locale) or "en"),
            template_id=t_cast(Optional[str], model.template_id),
            subject=t_cast(Optional[str], model.subject),
            body=t_cast(Optional[str], model.body),
            payload=t_cast(Optional[dict], model.payload) or {},
            variables=t_cast(Optional[dict], model.variables) or {},
            status=NotificationStatus[t_cast(NotificationStatusDB, model.status).name],
            attempts=t_cast(int, model.attempts),
            max_attempts=t_cast(int, model.max_attempts),
            provider_used=t_cast(Optional[str], model.provider_used),
            error_message=t_cast(Optional[str], model.error_message),
            dedupe_key=t_cast(Optional[str], model.dedupe_key),
            created_at=t_cast(datetime, model.created_at),
            updated_at=t_cast(datetime, model.updated_at),
            sent_at=t_cast(Optional[datetime], model.sent_at),
            failed_at=t_cast(Optional[datetime], model.failed_at),
        )
    
    def save(self, notification: Notification) -> Notification:
        """Save or update a notification"""
        with db.get_session() as session:
            existing = session.query(NotificationModel).filter_by(id=notification.id).first()
            
            if existing:
                # Update existing
                for key, value in self._to_model(notification).__dict__.items():
                    if not key.startswith('_'):
                        setattr(existing, key, value)
                session.flush()
                return self._to_entity(existing)
            else:
                # Create new
                model = self._to_model(notification)
                session.add(model)
                session.flush()
                return self._to_entity(model)
    
    def find_by_id(self, notification_id: UUID) -> Optional[Notification]:
        """Find notification by ID"""
        with db.get_session() as session:
            model = session.query(NotificationModel).filter_by(id=notification_id).first()
            return self._to_entity(model) if model else None
    
    def find_by_event_id(self, event_id: str) -> Optional[Notification]:
        """Find notification by event_id"""
        with db.get_session() as session:
            model = session.query(NotificationModel).filter_by(event_id=event_id).first()
            return self._to_entity(model) if model else None
    
    def find_by_dedupe_key(self, dedupe_key: str) -> Optional[Notification]:
        """Find notification by dedupe_key"""
        with db.get_session() as session:
            model = session.query(NotificationModel).filter_by(dedupe_key=dedupe_key).first()
            return self._to_entity(model) if model else None
    
    def find_all(
        self,
        status: Optional[NotificationStatus] = None,
        channel: Optional[str] = None,
        user_id: Optional[str] = None,
        event_name: Optional[str] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Notification]:
        """Find notifications with filters"""
        with db.get_session() as session:
            query = session.query(NotificationModel)

            query = self._apply_common_filters(
                query=query,
                status=status,
                channel=channel,
                user_id=user_id,
                event_name=event_name,
                from_date=from_date,
                to_date=to_date,
            )
            
            query = query.order_by(NotificationModel.created_at.desc())
            query = query.limit(limit).offset(offset)
            
            return [self._to_entity(model) for model in query.all()]
    
    def count(
        self,
        status: Optional[NotificationStatus] = None,
        channel: Optional[str] = None,
        user_id: Optional[str] = None,
        event_name: Optional[str] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> int:
        """Count notifications with filters"""
        with db.get_session() as session:
            query = session.query(NotificationModel)

            query = self._apply_common_filters(
                query=query,
                status=status,
                channel=channel,
                user_id=user_id,
                event_name=event_name,
                from_date=from_date,
                to_date=to_date,
            )
            
            return query.count()
    
    def find_retryable(self, limit: int = 100) -> List[Notification]:
        """Find notifications that can be retried"""
        with db.get_session() as session:
            models = session.query(NotificationModel).filter(
                NotificationModel.status.in_([NotificationStatusDB.RETRYING, NotificationStatusDB.FAILED]),
                NotificationModel.attempts < NotificationModel.max_attempts
            ).limit(limit).all()
            
            return [self._to_entity(model) for model in models]
    
    def find_dlq(self, limit: int = 100) -> List[Notification]:
        """Find notifications in DLQ"""
        with db.get_session() as session:
            models = session.query(NotificationModel).filter_by(
                status=NotificationStatusDB.DLQ
            ).limit(limit).all()
            
            return [self._to_entity(model) for model in models]


