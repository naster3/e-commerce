from enum import Enum


class Channel(str, Enum):
    """Communication channels supported by the notification service"""
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"  # For future implementation
    WEBHOOK = "webhook"  # For future implementation
    
    @classmethod
    def from_string(cls, value: str) -> 'Channel':
        """Convert string to Channel enum"""
        try:
            return cls(value.lower())
        except ValueError:
            raise ValueError(f"Invalid channel: {value}. Valid channels: {[c.value for c in cls]}")
    
    def __str__(self) -> str:
        return self.value
