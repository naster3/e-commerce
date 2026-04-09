import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import logging

from config.settings import settings


class SMTPProvider:
    """SMTP email provider"""
    
    def __init__(self):
        self.host = settings.SMTP_HOST
        self.port = settings.SMTP_PORT
        self.user = settings.SMTP_USER
        self.password = settings.SMTP_PASS
        self.from_email = settings.SMTP_FROM
        self.logger = logging.getLogger(__name__)
    
    def send(
        self,
        to_email: str,
        subject: str,
        body_html: Optional[str] = None,
        body_text: Optional[str] = None
    ) -> bool:
        """
        Send email via SMTP
        Returns True if successful, False otherwise
        """
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.from_email
            msg['To'] = to_email
            
            # Attach text part
            if body_text:
                part_text = MIMEText(body_text, 'plain', 'utf-8')
                msg.attach(part_text)
            
            # Attach HTML part
            if body_html:
                part_html = MIMEText(body_html, 'html', 'utf-8')
                msg.attach(part_html)
            
            # Send email
            with smtplib.SMTP(self.host, self.port) as server:
                if self.port in [587, 465]:
                    server.starttls()
                
                if self.user and self.password:
                    server.login(self.user, self.password)
                
                server.send_message(msg)
            
            self.logger.info(f"Email sent via SMTP to {to_email}")
            return True
            
        except Exception as e:
            self.logger.error(f"SMTP send failed: {e}")
            return False
    
    def test_connection(self) -> bool:
        """Test SMTP connection"""
        try:
            with smtplib.SMTP(self.host, self.port, timeout=10) as server:
                if self.port in [587, 465]:
                    server.starttls()
                
                if self.user and self.password:
                    server.login(self.user, self.password)
                
                return True
        except Exception as e:
            self.logger.error(f"SMTP connection test failed: {e}")
            return False


