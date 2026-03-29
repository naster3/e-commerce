from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Boolean, JSON, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase
import uuid
import enum


class Base(DeclarativeBase):
    pass


class NotificationStatusDB(enum.Enum):
    """Database enum for notification status"""
    PENDING = "pending"
    PROCESSING = "processing"
    SENT = "sent"
    FAILED = "failed"
    RETRYING = "retrying"
    DLQ = "dlq"


class NotificationModel(Base):
    """SQLAlchemy model for notifications table"""
    __tablename__ = 'notifications'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(String(255), index=True)
    email = Column(String(255))
    phone_e164 = Column(String(20))
    
    event_id = Column(String(255), unique=True, index=True)
    event_name = Column(String(100), index=True)
    event_source = Column(String(100))
    
    channels = Column(JSON)  # List of channel strings
    locale = Column(String(10), default='en')
    
    template_id = Column(String(255))
    subject = Column(String(500))
    body = Column(Text)
    
    payload = Column(JSON)
    variables = Column(JSON)
    
    status = Column(SQLEnum(NotificationStatusDB), default=NotificationStatusDB.PENDING, index=True)
    attempts = Column(Integer, default=0)
    max_attempts = Column(Integer, default=5)
    
    provider_used = Column(String(50))
    error_message = Column(Text)
    
    dedupe_key = Column(String(500), unique=True, index=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    sent_at = Column(DateTime, nullable=True)
    failed_at = Column(DateTime, nullable=True)


class TemplateModel(Base):
    """SQLAlchemy model for templates table"""
    __tablename__ = 'templates'
    
    id = Column(String(255), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text)
    
    channel = Column(String(20), nullable=False, index=True)
    locale = Column(String(10), default='en', index=True)
    
    event_name = Column(String(100), nullable=False, index=True)
    
    subject = Column(String(500))
    body_html = Column(Text)
    body_text = Column(Text, nullable=False)
    
    variables = Column(JSON)
    example_data = Column(JSON)
    
    is_active = Column(Boolean, default=True, index=True)
    version = Column(Integer, default=1)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(255))


class UserPreferenceModel(Base):
    """SQLAlchemy model for user_preferences table"""
    __tablename__ = 'user_preferences'
    
    user_id = Column(String(255), primary_key=True)
    
    enabled_channels = Column(JSON)
    disabled_events = Column(JSON)
    
    locale = Column(String(10), default='en')
    
    quiet_hours_start = Column(String(8))  # HH:MM:SS format
    quiet_hours_end = Column(String(8))
    
    email = Column(String(255))
    phone_e164 = Column(String(20))
    
    rate_limit_overrides = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
