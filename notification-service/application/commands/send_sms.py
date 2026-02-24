from dataclasses import dataclass
from typing import Optional
from uuid import UUID
import re


@dataclass
class SendSMSCommand:
    """
    Command for sending an SMS notification.
    Follows Command pattern for better separation of concerns.
    """
    notification_id: UUID
    to_phone: str  # E.164 format
    message: str
    from_phone: Optional[str] = None
    
    def validate(self) -> bool:
        """Validate command data"""
        # Validate E.164 format
        if not self.to_phone or not re.match(r'^\+[1-9]\d{1,14}$', self.to_phone):
            raise ValueError(f"Invalid phone number format. Must be E.164 format: {self.to_phone}")
        
        if not self.message:
            raise ValueError("Message is required")
        
        # SMS length limit (160 chars for single SMS, 1600 for concatenated)
        if len(self.message) > 1600:
            raise ValueError("Message too long (max 1600 characters)")
        
        return True
    
    def get_segment_count(self) -> int:
        """Calculate number of SMS segments needed"""
        if len(self.message) <= 160:
            return 1
        else:
            return (len(self.message) + 152) // 153  # 153 chars per segment in concatenated SMS
