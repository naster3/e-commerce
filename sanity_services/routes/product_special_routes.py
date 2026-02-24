"""Special routes for featured, sale, related and stats."""

from flask import Blueprint, current_app, request

from services.product_service import ProductService
from services.sanity_client import sanity_service
from utils.response import error_response, success_response
from validators.product_validator import ProductValidator

special_bp = Blueprint("product_special", __name__)

product_service = ProductService(sanity_service)
validator = ProductValidator()


@special_bp.route("/featured", methods=["GET"])
def get_featured_products():
    """GET /api/products/featured."""
    try:
        limit = request.args.get("limit", 10, type=int)

        is_valid, errors = validator.validate_limit(limit)
        if not is_valid:
            return error_response(
                message="Limite invalido",
                errors=errors,
                status_code=400,
            )

        limit = max(1, min(limit, 100))
        products = product_service.get_featured_products(limit)

        return success_response(
            data=products,
            message=f"{len(products)} productos destacados encontrados",
            metadata={"count": len(products), "limit": limit},
        )

    except Exception:
        current_app.logger.exception("Error inesperado en featured products")
        return error_response(
            message="Error al obtener productos destacados",
            status_code=500,
        )


@special_bp.route("/on-sale", methods=["GET"])
def get_sale_products():
    """GET /api/products/on-sale."""
    try:
        limit = request.args.get("limit", 20, type=int)

        is_valid, errors = validator.validate_limit(limit)
        if not is_valid:
            return error_response(
                message="Limite invalido",
                errors=errors,
                status_code=400,
            )

        limit = max(1, min(limit, 100))
        products = product_service.get_products_on_sale(limit)

        return success_response(
            data=products,
            message=f"{len(products)} productos en oferta encontrados",
            metadata={"count": len(products), "limit": limit},
        )

    except Exception:
        current_app.logger.exception("Error inesperado en sale products")
        return error_response(
            message="Error al obtener productos en oferta",
            status_code=500,
        )


@special_bp.route("/<product_id>/related", methods=["GET"])
def get_related_products(product_id):
    """GET /api/products/<product_id>/related."""
    try:
        is_valid, errors = validator.validate_product_id(product_id)
        if not is_valid:
            return error_response(
                message="ID de producto invalido",
                errors=errors,
                status_code=400,
            )

        limit = request.args.get("limit", 5, type=int)
        limit = max(1, min(limit, 50))

        related_products = product_service.get_related_products(product_id, limit)

        if related_products is None or len(related_products) == 0:
            product = product_service.get_product_by_id(product_id)
            if not product:
                return error_response(
                    message="Producto no encontrado",
                    status_code=404,
                )

        return success_response(
            data=related_products,
            message=f"{len(related_products)} productos relacionados encontrados",
            metadata={"count": len(related_products), "limit": limit},
        )

    except Exception:
        current_app.logger.exception("Error inesperado en related products")
        return error_response(
            message="Error al obtener productos relacionados",
            status_code=500,
        )


@special_bp.route("/stats", methods=["GET"])
def get_product_stats():
    """GET /api/products/stats."""
    try:
        stats = product_service.get_product_stats()

        return success_response(
            data=stats,
            message="Estadisticas obtenidas exitosamente",
        )

    except Exception:
        current_app.logger.exception("Error inesperado en product stats")
        return error_response(
            message="Error al obtener estadisticas",
            status_code=500,
        )
