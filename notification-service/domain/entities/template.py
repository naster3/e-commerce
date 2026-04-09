from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any, List
from uuid import uuid4, UUID

from domain.value_objects.channel import Channel
from domain.value_objects.locale import Locale


@dataclass
class Template:
    """
    Template entity for notification templates.
    Templates can be for email (HTML/text) or SMS.
    """
    id: str = field(default_factory=lambda: str(uuid4()))
    name: str = ""
    description: Optional[str] = None
    
    channel: Channel = Channel.EMAIL
    locale: Locale = Locale.EN
    
    event_name: str = ""  # e.g., "order.paid"
    
    subject: Optional[str] = None  # For email
    body_html: Optional[str] = None  # For email
    body_text: str = ""  # For email (fallback) and SMS
    
    variables: List[str] = field(default_factory=list)  # Expected variables
    example_data: Dict[str, Any] = field(default_factory=dict)  # For preview
    
    is_active: bool = True
    version: int = 1
    
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    created_by: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'channel': self.channel.value,
            'locale': self.locale.value,
            'event_name': self.event_name,
            'subject': self.subject,
            'body_html': self.body_html,
            'body_text': self.body_text,
            'variables': self.variables,
            'example_data': self.example_data,
            'is_active': self.is_active,
            'version': self.version,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'created_by': self.created_by,
        }


