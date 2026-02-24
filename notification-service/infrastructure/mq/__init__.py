"""Message queue infrastructure module"""

from .runtime import MQRuntimeState, bootstrap_mq_runtime, shutdown_mq_runtime

__all__ = [
    'MQRuntimeState',
    'bootstrap_mq_runtime',
    'shutdown_mq_runtime',
]

try:
    from .consumer import RabbitMQConsumer, create_consumer
    from .publisher import RabbitMQPublisher, close_publisher, get_publisher

    __all__.extend(
        [
            'RabbitMQConsumer',
            'create_consumer',
            'RabbitMQPublisher',
            'get_publisher',
            'close_publisher',
        ]
    )
except Exception:
    # Optional dependency (pika) may be missing in local/test environments.
    pass
