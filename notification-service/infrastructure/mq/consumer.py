import json
import logging
import pika
from typing import Callable
import time

from config.settings import settings


class RabbitMQConsumer:
    """
    RabbitMQ consumer for processing notification events.
    Subscribes to multiple queues and processes messages.
    """
    
    def __init__(self, callback: Callable):
        self.callback = callback
        self.logger = logging.getLogger(__name__)
        self.connection = None
        self.channel = None
        self.queues = [
            'notif.order',
            'notif.payment',
            'notif.user',
            'notif.cart',
            'notif.catalog'
        ]
    
    def connect(self):
        """Establish connection to RabbitMQ"""
        try:
            parameters = pika.URLParameters(settings.RABBITMQ_URL)
            self.connection = pika.BlockingConnection(parameters)
            self.channel = self.connection.channel()
            
            # Declare queues (idempotent)
            for queue_name in self.queues:
                self.channel.queue_declare(queue=queue_name, durable=True)
            
            self.logger.info("Connected to RabbitMQ")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to connect to RabbitMQ: {e}")
            return False
    
    def start_consuming(self):
        """Start consuming messages from all queues"""
        if not self.channel:
            if not self.connect():
                self.logger.error("Cannot start consuming: not connected")
                return

        channel = self.channel
        if channel is None:
            self.logger.error("Cannot start consuming: channel is unavailable")
            return

        # Set QoS
        channel.basic_qos(prefetch_count=10)

        # Start consuming from all queues
        for queue_name in self.queues:
            channel.basic_consume(
                queue=queue_name,
                on_message_callback=self._on_message,
                auto_ack=False
            )
            self.logger.info(f"Started consuming from queue: {queue_name}")

        try:
            self.logger.info("Starting to consume messages...")
            channel.start_consuming()
        except KeyboardInterrupt:
            self.stop_consuming()
        except Exception as e:
            self.logger.error(f"Error while consuming: {e}")
            self.reconnect()
    
    def _on_message(self, channel, method, properties, body):
        """Callback when a message is received"""
        try:
            # Parse message
            message = json.loads(body)
            self.logger.info(f"Received message from {method.routing_key}: {message.get('event_id')}")
            
            # Process message with callback
            success = self.callback(message)
            
            if success:
                # Acknowledge message
                channel.basic_ack(delivery_tag=method.delivery_tag)
                self.logger.info(f"Message processed successfully: {message.get('event_id')}")
            else:
                # Reject and requeue (will go to DLQ after max retries)
                channel.basic_nack(
                    delivery_tag=method.delivery_tag,
                    requeue=False
                )
                self.logger.warning(f"Message processing failed: {message.get('event_id')}")
                
        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON message: {e}")
            # Acknowledge to remove from queue
            channel.basic_ack(delivery_tag=method.delivery_tag)
            
        except Exception as e:
            self.logger.error(f"Error processing message: {e}")
            # Reject and don't requeue
            channel.basic_nack(
                delivery_tag=method.delivery_tag,
                requeue=False
            )
    
    def stop_consuming(self):
        """Stop consuming messages"""
        channel = self.channel
        if channel:
            channel.stop_consuming()
            self.logger.info("Stopped consuming messages")
    
    def close(self):
        """Close connection"""
        if self.connection:
            self.connection.close()
            self.logger.info("Closed RabbitMQ connection")
    
    def reconnect(self):
        """Reconnect to RabbitMQ with exponential backoff"""
        max_retries = 5
        retry_delay = 1
        
        for attempt in range(max_retries):
            self.logger.info(f"Reconnection attempt {attempt + 1}/{max_retries}")
            
            try:
                self.close()
                time.sleep(retry_delay)
                
                if self.connect():
                    self.start_consuming()
                    return
                
            except Exception as e:
                self.logger.error(f"Reconnection failed: {e}")
            
            retry_delay *= 2  # Exponential backoff
        
        self.logger.error("Max reconnection attempts reached")


def create_consumer(callback: Callable) -> RabbitMQConsumer:
    """Factory function to create a consumer"""
    return RabbitMQConsumer(callback)


