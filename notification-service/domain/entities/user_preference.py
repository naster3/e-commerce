from dataclasses import dataclass, field
from datetime import time
from typing import Optional, Dict, Any, List

from domain.value_objects.channel import Channel
from domain.value_objects.locale import Locale


@dataclass
class UserPreference:
    """
    User preferences for notifications.
    Controls which channels are enabled and when to send.
    """
    user_id: str
    
    # Channel opt-in/opt-out
    enabled_channels: List[Channel] = field(default_factory=lambda: [Channel.EMAIL, Channel.SMS])
    disabled_events: List[str] = field(default_factory=list)  # Event names to block
    
    # Locale preference
    locale: Locale = Locale.EN
    
    # Quiet hours (UTC)
    quiet_hours_start: Optional[time] = None  # e.g., 22:00
    quiet_hours_end: Optional[time] = None    # e.g., 08:00
    
    # Contact info (cached from User Service)
    email: Optional[str] = None
    phone_e164: Optional[str] = None
    
    # Rate limiting overrides
    rate_limit_overrides: Dict[str, int] = field(default_factory=dict)
    
    def is_channel_enabled(self, channel: Channel) -> bool:
        """Check if a channel is enabled for this user"""
        return channel in self.enabled_channels
    
    def is_event_enabled(self, event_name: str) -> bool:
        """Check if an event is enabled for this user"""
        return event_name not in self.disabled_events
    
    def is_quiet_hours(self, current_time: time) -> bool:
        """Check if current time is within quiet hours"""
        if not self.quiet_hours_start or not self.quiet_hours_end:
            return False
        
        if self.quiet_hours_start < self.quiet_hours_end:
            # Normal case: 22:00 to 08:00 (same day)
            return self.quiet_hours_start <= current_time < self.quiet_hours_end
        else:
            # Wrap around midnight: 22:00 to 02:00 (next day)
            return current_time >= self.quiet_hours_start or current_time < self.quiet_hours_end
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'user_id': self.user_id,
            'enabled_channels': [ch.value for ch in self.enabled_channels],
            'disabled_events': self.disabled_events,
            'locale': self.locale.value,
            'quiet_hours_start': self.quiet_hours_start.isoformat() if self.quiet_hours_start else None,
            'quiet_hours_end': self.quiet_hours_end.isoformat() if self.quiet_hours_end else None,
            'email': self.email,
            'phone_e164': self.phone_e164,
            'rate_limit_overrides': self.rate_limit_overrides,
        }


