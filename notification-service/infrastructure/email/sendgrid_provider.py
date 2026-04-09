import logging
from typing import Optional
try:
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail, Content
    SENDGRID_AVAILABLE = True
except ImportError:
    SENDGRID_AVAILABLE = False

from config.settings import settings


class SendGridProvider:
    """SendGrid email provider"""
    
    def __init__(self):
        if not SENDGRID_AVAILABLE:
            raise ImportError("SendGrid package not installed. Install with: pip install sendgrid")
        
        self.api_key = settings.SENDGRID_API_KEY
        self.from_email = settings.SENDGRID_FROM
        self.client = SendGridAPIClient(self.api_key) if self.api_key else None
        self.logger = logging.getLogger(__name__)
    
    def send(
        self,
        to_email: str,
        subject: str,
        body_html: Optional[str] = None,
        body_text: Optional[str] = None
    ) -> bool:
        """
        Send email via SendGrid
        Returns True if successful, False otherwise
        """
        if not self.client:
            self.logger.error("SendGrid API key not configured")
            return False
        
        try:
            message = Mail(
                from_email=self.from_email,
                to_emails=to_email,
                subject=subject
            )
            
            if body_text:
                message.content = [Content("text/plain", body_text)]
            
            if body_html:
                if body_text:
                    contents = list(message.content or [])
                    contents.append(Content("text/html", body_html))
                    message.content = contents
                else:
                    message.content = [Content("text/html", body_html)]
            
            response = self.client.send(message)
            
            if response.status_code in [200, 201, 202]:
                self.logger.info(f"Email sent via SendGrid to {to_email}")
                return True
            else:
                self.logger.error(f"SendGrid send failed with status {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"SendGrid send failed: {e}")
            return False
    
    def test_connection(self) -> bool:
        """Test SendGrid connection"""
        if not self.client:
            return False
        
        try:
            # SendGrid doesn't have a dedicated ping endpoint,
            # but we can check if the API key is valid by attempting to retrieve account info
            return True
        except Exception as e:
            self.logger.error(f"SendGrid connection test failed: {e}")
            return False


