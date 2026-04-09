"""
Factory para crear instancias de gateways de pago.
Implementa el patron Factory para abstraer la creacion de gateways.
"""

import logging
from typing import Optional

from ...config import settings
from .azul_gateway import AzulGateway
from .base_gateway import PaymentGateway
from .mock_gateway import MockGateway
from .stripe_gateway import StripeGateway

logger = logging.getLogger(__name__)


class GatewayFactory:
    """Factory para crear instancias de gateways de pago."""

    _gateways: dict[str, PaymentGateway] = {}

    @classmethod
    def _mock_gateway_enabled(cls) -> bool:
        return bool(getattr(settings, "ENABLE_MOCK_GATEWAY", False))

    @classmethod
    def _build_mock_gateway(cls, gateway_name: str) -> PaymentGateway:
        gateway = MockGateway({"provider_name": gateway_name})
        cls._gateways[gateway_name] = gateway
        logger.warning("Using MOCK gateway for %s (development fallback)", gateway_name)
        return gateway

    @classmethod
    def get_gateway(cls, gateway_name: str) -> Optional[PaymentGateway]:
        """
        Obtiene una instancia del gateway especificado.
        Usa lazy initialization y singleton por gateway.
        """
        gateway_name = gateway_name.upper()

        if gateway_name in cls._gateways:
            return cls._gateways[gateway_name]

        try:
            if gateway_name == "STRIPE":
                stripe_config = settings.stripe
                if not stripe_config:
                    logger.warning("Stripe no esta configurado")
                    return cls._build_mock_gateway(gateway_name) if cls._mock_gateway_enabled() else None

                gateway = StripeGateway(
                    {
                        "secret_key": stripe_config.secret_key,
                        "publishable_key": stripe_config.publishable_key,
                        "webhook_secret": stripe_config.webhook_secret,
                        "api_version": stripe_config.api_version,
                    }
                )
                cls._gateways[gateway_name] = gateway
                logger.info("Stripe Gateway creado exitosamente")
                return gateway

            if gateway_name == "AZUL":
                azul_config = settings.azul
                if not azul_config:
                    logger.warning("Azul no esta configurado")
                    return cls._build_mock_gateway(gateway_name) if cls._mock_gateway_enabled() else None

                gateway = AzulGateway(
                    {
                        "merchant_id": azul_config.merchant_id,
                        "merchant_name": azul_config.merchant_name,
                        "merchant_type": azul_config.merchant_type,
                        "currency_code": azul_config.currency_code,
                        "auth_key": azul_config.auth_key,
                        "api_url": azul_config.api_url,
                        "api_version": azul_config.api_version,
                    }
                )
                cls._gateways[gateway_name] = gateway
                logger.info("Azul Gateway creado exitosamente")
                return gateway

            logger.error("Gateway desconocido: %s", gateway_name)
            return cls._build_mock_gateway(gateway_name) if cls._mock_gateway_enabled() else None

        except Exception as exc:
            logger.error("Error al crear gateway %s: %s", gateway_name, str(exc))
            return cls._build_mock_gateway(gateway_name) if cls._mock_gateway_enabled() else None

    @classmethod
    def get_available_gateways(cls) -> list[str]:
        """Retorna la lista de gateways disponibles."""
        available: list[str] = []

        if settings.stripe or cls._mock_gateway_enabled():
            available.append("STRIPE")

        if settings.azul or cls._mock_gateway_enabled():
            available.append("AZUL")

        return available

    @classmethod
    def is_gateway_available(cls, gateway_name: str) -> bool:
        """Verifica si un gateway esta disponible."""
        return gateway_name.upper() in cls.get_available_gateways()
