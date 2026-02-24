from dataclasses import dataclass
from typing import Optional
from uuid import UUID


@dataclass
class SendEmailCommand:
    """
    Command for sending an email notification.
    Follows Command pattern for better separation of concerns.
    """
    notification_id: UUID
    to_email: str
    subject: str
    body_html: Optional[str] = None
    body_text: Optional[str] = None
    from_email: Optional[str] = None
    reply_to: Optional[str] = None
    
    def validate(self) -> bool:
        """Validate command data"""
        if not self.to_email or '@' not in self.to_email:
            raise ValueError("Invalid email address")
        
        if not self.subject:
            raise ValueError("Subject is required")
        
        if not self.body_html and not self.body_text:
            raise ValueError("At least one body (HTML or text) is required")
        
        return True