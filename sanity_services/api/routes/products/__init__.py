"""Product routes in modular API layer."""

from flask import Blueprint

from .catalog import products_bp
from .search import search_bp
from .special import special_bp


def register_product_routes(app):
    """Register product blueprints in a unified /api/products prefix."""
    main_bp = Blueprint("products_main", __name__, url_prefix="/api/products")
    main_bp.register_blueprint(products_bp, url_prefix="")
    main_bp.register_blueprint(search_bp, url_prefix="")
    main_bp.register_blueprint(special_bp, url_prefix="")
    app.register_blueprint(main_bp)
    return main_bp


__all__ = ["register_product_routes", "products_bp", "search_bp", "special_bp"]

