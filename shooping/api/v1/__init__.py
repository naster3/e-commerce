# MIT License - Shopping Cart Service
"""
API v1 endpoints.
"""
from api.v1.carts_routes import carts_bp
from api.v1.health import health_bp

__all__ = ["health_bp", "carts_bp"]
