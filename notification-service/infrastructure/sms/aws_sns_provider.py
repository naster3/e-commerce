import logging

try:
    import boto3
    from botocore.exceptions import BotoCoreError, ClientError
    AWS_AVAILABLE = True
except ImportError:
    AWS_AVAILABLE = False

from config.settings import settings


class AWSSNSProvider:
    """AWS SNS SMS provider"""
    
    def __init__(self):
        if not AWS_AVAILABLE:
            raise ImportError("boto3 package not installed. Install with: pip install boto3")
        
        self.region = settings.AWS_REGION
        
        self.client = None
        if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
            self.client = boto3.client(
                'sns',
                region_name=self.region,
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
            )
        
        self.logger = logging.getLogger(__name__)
    
    def send(self, to_phone: str, message: str) -> bool:
        """
        Send SMS via AWS SNS
        Returns True if successful, False otherwise
        """
        if not self.client:
            self.logger.error("AWS credentials not configured")
            return False
        
        try:
            response = self.client.publish(
                PhoneNumber=to_phone,
                Message=message,
                MessageAttributes={
                    'AWS.SNS.SMS.SMSType': {
                        'DataType': 'String',
                        'StringValue': 'Transactional'
                    }
                }
            )
            
            message_id = response.get('MessageId')
            self.logger.info(f"SMS sent via AWS SNS to {to_phone}, MessageId: {message_id}")
            return True
            
        except (BotoCoreError, ClientError) as e:
            self.logger.error(f"AWS SNS send failed: {e}")
            return False
        except Exception as e:
            self.logger.error(f"AWS SNS send failed: {e}")
            return False
    
    def test_connection(self) -> bool:
        """Test AWS SNS connection"""
        if not self.client:
            return False
        
        try:
            # Test by checking account attributes
            self.client.get_sms_attributes()
            return True
        except Exception as e:
            self.logger.error(f"AWS SNS connection test failed: {e}")
            return False


