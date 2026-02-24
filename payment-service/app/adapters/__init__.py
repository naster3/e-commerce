"""
Módulo de adaptadores para pasarelas de pago
"""
from .base_gateway import PaymentGateway, PaymentResult
from .stripe_gateway import StripeGateway
from .azul_gateway import AzulGateway
from .mock_gateway import MockGateway
from .gateway_factory import GatewayFactory

__all__ = [
    "PaymentGateway",
    "PaymentResult",
    "StripeGateway",
    "AzulGateway",
    "MockGateway",
    "GatewayFactory"
]
