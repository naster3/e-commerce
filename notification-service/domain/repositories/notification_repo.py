from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from domain.entities.notification import Notification, NotificationStatus


class NotificationRepository(ABC):
    """Abstract repository for Notification entity"""
    
    @abstractmethod
    def save(self, notification: Notification) -> Notification:
        """Save or update a notification"""
        pass
    
    @abstractmethod
    def find_by_id(self, notification_id: UUID) -> Optional[Notification]:
        """Find notification by ID"""
        pass
    
    @abstractmethod
    def find_by_event_id(self, event_id: str) -> Optional[Notification]:
        """Find notification by event_id"""
        pass
    
    @abstractmethod
    def find_by_dedupe_key(self, dedupe_key: str) -> Optional[Notification]:
        """Find notification by dedupe_key"""
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
    def find_retryable(self, limit: int = 100) -> List[Notification]:
        """Find notifications that can be retried"""
        pass
    
    @abstractmethod
    def find_dlq(self, limit: int = 100) -> List[Notification]:
        """Find notifications in DLQ"""
        pass


