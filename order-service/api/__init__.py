"""
API - Capa de interfaz REST
"""
from api.orders_blueprint import orders_bp
from api.errors import register_error_handlers

__all__ = ['orders_bp', 'register_error_handlers']
