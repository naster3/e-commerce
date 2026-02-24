"""
Módulo de rutas API
"""
from .payments import payment_bp
from .webhooks import webhook_bp, health_bp

__all__ = ["payment_bp", "webhook_bp", "health_bp"]
