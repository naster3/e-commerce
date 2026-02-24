"""Search and lookup routes for products."""

from flask import Blueprint, current_app, request

from config.settings import Config
from services.product_service import ProductService
from services.sanity_client import sanity_service
from utils.response import error_response, success_response
from validators.product_validator import ProductValidator

search_bp = Blueprint("product_search", __name__)

product_service = ProductService(sanity_service)
validator = ProductValidator()


@search_bp.route("/search", methods=["GET"])
def search_products():
    """GET /api/products/search?q=<search_term>."""
    try:
        search_term = request.args.get("q", "").strip()

        is_valid, errors = validator.validate_search_query(search_term)
        if not is_valid:
            return error_response(
                message="Termino de busqueda invalido",
                errors=errors,
                status_code=400,
            )

        products = product_service.search_products(search_term)

        return success_response(
            data=products,
            message=f"{len(products)} productos encontrados",
            metadata={"count": len(products), "search_term": search_term},
        )

    except ValueError as exc:
        return error_response(
            message="Error en los parametros",
            errors={"validation": str(exc)},
            status_code=400,
        )
    except Exception:
        current_app.logger.exception("Error inesperado al buscar productos")
        return error_response(
            message="Error al buscar productos",
            status_code=500,
        )


@search_bp.route("/categories", methods=["GET"])
def get_categories():
    """GET /api/products/categories."""
    try:
        categories = product_service.get_categories()

        return success_response(
            data=categories,
            message=f"{len(categories)} categorias encontradas",
            metadata={"count": len(categories)},
        )

    except Exception:
        current_app.logger.exception("Error inesperado al listar categorias")
        return error_response(
            message="Error al obtener categorias",
            status_code=500,
        )


@search_bp.route("/query", methods=["POST"])
def custom_query():
    """POST /api/products/query - Executes a raw GROQ query (development only)."""
    if not Config.DEBUG:
        return error_response(
            message="Endpoint deshabilitado fuera de desarrollo",
            status_code=403,
        )

    try:
        payload = request.get_json(silent=True) or {}
        if not isinstance(payload, dict):
            return error_response(
                message="El cuerpo debe ser un objeto JSON",
                status_code=400,
            )

        query = payload.get("query")
        params = payload.get("params", {})

        if not isinstance(query, str) or not query.strip():
            return error_response(
                message="El campo 'query' es requerido",
                errors={"query": "Debe ser string no vacio"},
                status_code=400,
            )

        if params is None:
            params = {}
        if not isinstance(params, dict):
            return error_response(
                message="El campo 'params' debe ser un objeto",
                errors={"params": "Debe ser un objeto JSON"},
                status_code=400,
            )

        result = sanity_service.query(query.strip(), params)
        count = len(result) if isinstance(result, list) else (1 if result else 0)
        return success_response(
            data=result,
            message="Query ejecutada correctamente",
            metadata={"count": count},
        )
    except Exception:
        current_app.logger.exception("Error inesperado al ejecutar query custom")
        return error_response(
            message="Error al ejecutar query",
            status_code=500,
        )
