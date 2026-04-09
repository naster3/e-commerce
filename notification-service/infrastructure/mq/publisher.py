import json
import logging
import pika
from typing import Dict, Any

from config.settings import settings


class RabbitMQPublisher:
    """
    RabbitMQ publisher for sending notification events.
    Can publish to different exchanges with routing keys.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.connection = None
        self.channel = None
    
    def connect(self):
        """Establish connection to RabbitMQ"""
        try:
            parameters = pika.URLParameters(settings.RABBITMQ_URL)
            self.connection = pika.BlockingConnection(parameters)
            self.channel = self.connection.channel()
            
            self.logger.info("Publisher connected to RabbitMQ")
            return True
            
        except Exception as e:
            self.logger.error(f"Publisher failed to connect to RabbitMQ: {e}")
            return False
    
    def publish(
        self,
        exchange: str,
        routing_key: str,
        message: Dict[str, Any],
        persistent: bool = True
    ) -> bool:
        """
        Publish a message to an exchange.
        
        Args:
            exchange: Name of the exchange
            routing_key: Routing key for the message
            message: Message payload (will be JSON serialized)
            persistent: Whether message should survive broker restart
            
        Returns:
            True if published successfully, False otherwise
        """
        if not self.channel:
            if not self.connect():
                return False

        channel = self.channel
        if channel is None:
            self.logger.error("Publisher channel unavailable after connect")
            return False

        try:
            # Declare exchange (idempotent)
            channel.exchange_declare(
                exchange=exchange,
                exchange_type='topic',
                durable=True
            )
            
            # Serialize message
            body = json.dumps(message)
            
            # Set delivery mode
            delivery_mode = 2 if persistent else 1
            
            # Publish message
            channel.basic_publish(
                exchange=exchange,
                routing_key=routing_key,
                body=body,
                properties=pika.BasicProperties(
                    delivery_mode=delivery_mode,
                    content_type='application/json'
                )
            )
            
            self.logger.info(f"Published message to {exchange}/{routing_key}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to publish message: {e}")
            return False
    
    def publish_notification_event(self, event_data: Dict[str, Any]) -> bool:
        """
        Convenience method to publish a notification event.
        Automatically determines exchange and routing key from event.
        """
        event_name = event_data.get('event_name', '')
        source = event_data.get('source', 'unknown')
        
        # Determine exchange based on source
        exchange_map = {
            'order-service': 'order.events',
            'payment-service': 'payment.events',
            'user-service': 'user.events',
            'cart-service': 'cart.events',
            'catalog-service': 'catalog.events',
        }
        
        exchange = exchange_map.get(source, 'notification.events')
        routing_key = event_name
        
        return self.publish(exchange, routing_key, event_data)
    
    def close(self):
        """Close connection"""
        if self.connection:
            self.connection.close()
            self.logger.info("Publisher closed RabbitMQ connection")


# Singleton instance
_publisher = None


def get_publisher() -> RabbitMQPublisher:
    """Get or create publisher instance"""
    global _publisher
    if _publisher is None:
        _publisher = RabbitMQPublisher()
        _publisher.connect()
    return _publisher


def close_publisher() -> None:
    """Close and clear singleton publisher instance."""
    global _publisher
    if _publisher is not None:
        try:
            _publisher.close()
        finally:
            _publisher = None


