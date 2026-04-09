import logging
from typing import Optional

try:
    from twilio.rest import Client
    from twilio.base.exceptions import TwilioRestException
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False

from config.settings import settings


class TwilioProvider:
    """Twilio SMS provider"""
    
    def __init__(self):
        if not TWILIO_AVAILABLE:
            raise ImportError("Twilio package not installed. Install with: pip install twilio")
        
        self.account_sid = settings.TWILIO_ACCOUNT_SID
        self.auth_token = settings.TWILIO_AUTH_TOKEN
        self.from_phone = settings.TWILIO_PHONE
        
        self.client = None
        if self.account_sid and self.auth_token:
            self.client = Client(self.account_sid, self.auth_token)
        
        self.logger = logging.getLogger(__name__)
    
    def send(self, to_phone: str, message: str) -> bool:
        """
        Send SMS via Twilio
        Returns True if successful, False otherwise
        """
        if not self.client:
            self.logger.error("Twilio credentials not configured")
            return False
        
        try:
            msg = self.client.messages.create(
                body=message,
                from_=self.from_phone,
                to=to_phone
            )
            
            self.logger.info(f"SMS sent via Twilio to {to_phone}, SID: {msg.sid}")
            return True
            
        except TwilioRestException as e:
            self.logger.error(f"Twilio send failed: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Twilio send failed: {e}")
            return False
    
    def test_connection(self) -> bool:
        """Test Twilio connection"""
        if not self.client:
            return False
        
        try:
            # Test by fetching account info
            account = self.client.api.accounts(self.account_sid).fetch()
            return account.status == 'active'
        except Exception as e:
            self.logger.error(f"Twilio connection test failed: {e}")
            return False


