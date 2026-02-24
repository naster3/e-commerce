# __init__.py
"""
Inicialización y registro de blueprints de productos
"""
from flask import Blueprint
from .product_routes import products_bp
from .product_search_routes import search_bp
from .product_special_routes import special_bp


def register_product_routes(app):
    """
    Registra todos los blueprints de productos en la aplicación

    Args:
        app: Instancia de Flask
    """
    main_bp = Blueprint("products_main", __name__, url_prefix="/api/products")

    main_bp.register_blueprint(products_bp, url_prefix="")
    main_bp.register_blueprint(search_bp, url_prefix="")
    main_bp.register_blueprint(special_bp, url_prefix="")

    app.register_blueprint(main_bp)
    print("Rutas de productos registradas exitosamente")
    return main_bp

