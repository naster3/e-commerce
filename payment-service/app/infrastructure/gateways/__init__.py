"""Gateway adapters (modular entrypoints)."""

from .azul_gateway import AzulGateway
from .base_gateway import PaymentGateway, PaymentResult
from .gateway_factory import GatewayFactory
from .stripe_gateway import StripeGateway

__all__ = [
    "PaymentGateway",
    "PaymentResult",
    "StripeGateway",
    "AzulGateway",
    "GatewayFactory",
]

