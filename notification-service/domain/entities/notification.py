from dataclasses import dataclass, field
from datetime import datetime, UTC
from typing import Optional, Dict, Any, List
from uuid import uuid4, UUID
from enum import Enum

from domain.value_objects.channel import Channel
from domain.value_objects.locale import Locale


class NotificationStatus(str, Enum):
    """Status of a notification"""
    PENDING = "pending"
    PROCESSING = "processing"
    SENT = "sent"
    FAILED = "failed"
    RETRYING = "retrying"
    DLQ = "dlq"  # Dead Letter Queue


@dataclass
class Notification:
    """
    Notification entity representing a single notification to be sent.
    This is the core domain entity.
    """
    id: UUID = field(default_factory=uuid4)
    user_id: Optional[str] = None
    email: Optional[str] = None
    phone_e164: Optional[str] = None
    
    event_id: str = ""
    event_name: str = ""
    event_source: str = ""
    
    channels: List[Channel] = field(default_factory=list)
    locale: Locale = Locale.EN
    
    template_id: Optional[str] = None
    subject: Optional[str] = None
    body: Optional[str] = None
    
    payload: Dict[str, Any] = field(default_factory=dict)
    variables: Dict[str, Any] = field(default_factory=dict)
    
    status: NotificationStatus = NotificationStatus.PENDING
    attempts: int = 0
    max_attempts: int = 5
    
    provider_used: Optional[str] = None
    error_message: Optional[str] = None
    
    dedupe_key: Optional[str] = None
    
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    sent_at: Optional[datetime] = None
    failed_at: Optional[datetime] = None
    
    def mark_sent(self, provider: str) -> None:
        """Mark notification as successfully sent"""
        self.status = NotificationStatus.SENT
        self.sent_at = datetime.now(UTC)
        self.updated_at = datetime.now(UTC)
        self.provider_used = provider
        self.error_message = None
    
    def mark_failed(self, error: str) -> None:
        """Mark notification as failed"""
        self.attempts += 1
        self.updated_at = datetime.now(UTC)
        self.error_message = error
        
        if self.attempts >= self.max_attempts:
            self.status = NotificationStatus.DLQ
            self.failed_at = datetime.now(UTC)
        else:
            self.status = NotificationStatus.RETRYING
    
    def mark_processing(self) -> None:
        """Mark notification as being processed"""
        self.status = NotificationStatus.PROCESSING
        self.updated_at = datetime.now(UTC)
    
    def can_retry(self) -> bool:
        """Check if notification can be retried"""
        return self.attempts < self.max_attempts and self.status in [
            NotificationStatus.FAILED,
            NotificationStatus.RETRYING
        ]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'id': str(self.id),
            'user_id': self.user_id,
            'email': self.email,
            'phone_e164': self.phone_e164,
            'event_id': self.event_id,
            'event_name': self.event_name,
            'event_source': self.event_source,
            'channels': [ch.value for ch in self.channels],
            'locale': self.locale.value,
            'template_id': self.template_id,
            'subject': self.subject,
            'body': self.body,
            'payload': self.payload,
            'variables': self.variables,
            'status': self.status.value,
            'attempts': self.attempts,
            'max_attempts': self.max_attempts,
            'provider_used': self.provider_used,
            'error_message': self.error_message,
            'dedupe_key': self.dedupe_key,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'sent_at': self.sent_at.isoformat() if self.sent_at else None,
            'failed_at': self.failed_at.isoformat() if self.failed_at else None,
        }


