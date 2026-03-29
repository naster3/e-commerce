"""Catalog FastAPI routes."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Request

from shared.http.asgi import error_envelope, success_envelope


def create_catalog_router(*, product_service, validator, sanity_service, logger, debug_enabled: bool) -> APIRouter:
    router = APIRouter(prefix="/api/products", tags=["catalog"])

    def parse_float(request: Request, key: str) -> float | None:
        raw = request.query_params.get(key)
        if raw in (None, ""):
            return None
        try:
            return float(raw)
        except ValueError as exc:
            raise ValueError(f"El parametro '{key}' debe ser numerico") from exc

    def parse_int(request: Request, key: str, *, default: int | None = None) -> int | None:
        raw = request.query_params.get(key)
        if raw in (None, ""):
            return default
        try:
            return int(raw)
        except ValueError as exc:
            raise ValueError(f"El parametro '{key}' debe ser un entero valido") from exc

    @router.get("/")
    async def get_products(request: Request):
        try:
            filters = {
                "category": request.query_params.get("category"),
                "min_price": parse_float(request, "min_price"),
                "max_price": parse_float(request, "max_price"),
                "min_rating": parse_float(request, "min_rating"),
                "color": request.query_params.get("color"),
                "size": parse_int(request, "size"),
                "sort": request.query_params.get("sort", "name_asc"),
                "limit": parse_int(request, "limit", default=100),
                "offset": parse_int(request, "offset", default=0),
            }
            filters = {key: value for key, value in filters.items() if value is not None}

            is_valid, errors = validator.validate_filters(filters)
            if not is_valid:
                return error_envelope(message="Filtros invalidos", errors=errors, status_code=400)

            result = product_service.get_products(filters)
            if not isinstance(result, dict):
                return error_envelope(message="Error en la respuesta del servicio", status_code=500)

            products = result.get("products", [])
            total = result.get("total", len(products))
            return success_envelope(
                data=products,
                message=f"{len(products)} productos encontrados",
                metadata={
                    "total": total,
                    "count": len(products),
                    "limit": filters.get("limit", 100),
                    "offset": filters.get("offset", 0),
                    "filters_applied": {
                        key: value for key, value in filters.items() if key not in {"limit", "offset"}
                    },
                },
            )
        except ValueError as exc:
            return error_envelope(
                message="Error en los parametros",
                errors={"validation": str(exc)},
                status_code=400,
            )
        except Exception:
            logger.exception("Unexpected error listing products")
            return error_envelope(message="Error al obtener productos", status_code=500)

    @router.get("/search")
    async def search_products(q: str = ""):
        try:
            search_term = q.strip()
            is_valid, errors = validator.validate_search_query(search_term)
            if not is_valid:
                return error_envelope(
                    message="Termino de busqueda invalido",
                    errors=errors,
                    status_code=400,
                )

            products = product_service.search_products(search_term)
            return success_envelope(
                data=products,
                message=f"{len(products)} productos encontrados",
                metadata={"count": len(products), "search_term": search_term},
            )
        except ValueError as exc:
            return error_envelope(
                message="Error en los parametros",
                errors={"validation": str(exc)},
                status_code=400,
            )
        except Exception:
            logger.exception("Unexpected error searching products")
            return error_envelope(message="Error al buscar productos", status_code=500)

    @router.get("/categories")
    async def get_categories():
        try:
            categories = product_service.get_categories()
            return success_envelope(
                data=categories,
                message=f"{len(categories)} categorias encontradas",
                metadata={"count": len(categories)},
            )
        except Exception:
            logger.exception("Unexpected error listing categories")
            return error_envelope(message="Error al obtener categorias", status_code=500)

    @router.post("/query")
    async def custom_query(payload: dict[str, Any] | None = None):
        if not debug_enabled:
            return error_envelope(message="Endpoint deshabilitado fuera de desarrollo", status_code=403)

        try:
            body = payload or {}
            query = body.get("query")
            params = body.get("params", {})

            if not isinstance(query, str) or not query.strip():
                return error_envelope(
                    message="El campo 'query' es requerido",
                    errors={"query": "Debe ser string no vacio"},
                    status_code=400,
                )
            if params is None:
                params = {}
            if not isinstance(params, dict):
                return error_envelope(
                    message="El campo 'params' debe ser un objeto",
                    errors={"params": "Debe ser un objeto JSON"},
                    status_code=400,
                )

            result = sanity_service.query(query.strip(), params)
            count = len(result) if isinstance(result, list) else (1 if result else 0)
            return success_envelope(data=result, message="Query ejecutada correctamente", metadata={"count": count})
        except Exception:
            logger.exception("Unexpected error running custom query")
            return error_envelope(message="Error al ejecutar query", status_code=500)

    @router.get("/featured")
    async def get_featured_products(limit: int = 10):
        try:
            is_valid, errors = validator.validate_limit(limit)
            if not is_valid:
                return error_envelope(message="Limite invalido", errors=errors, status_code=400)

            safe_limit = max(1, min(limit, 100))
            products = product_service.get_featured_products(safe_limit)
            return success_envelope(
                data=products,
                message=f"{len(products)} productos destacados encontrados",
                metadata={"count": len(products), "limit": safe_limit},
            )
        except Exception:
            logger.exception("Unexpected error getting featured products")
            return error_envelope(message="Error al obtener productos destacados", status_code=500)

    @router.get("/on-sale")
    async def get_sale_products(limit: int = 20):
        try:
            is_valid, errors = validator.validate_limit(limit)
            if not is_valid:
                return error_envelope(message="Limite invalido", errors=errors, status_code=400)

            safe_limit = max(1, min(limit, 100))
            products = product_service.get_products_on_sale(safe_limit)
            return success_envelope(
                data=products,
                message=f"{len(products)} productos en oferta encontrados",
                metadata={"count": len(products), "limit": safe_limit},
            )
        except Exception:
            logger.exception("Unexpected error getting sale products")
            return error_envelope(message="Error al obtener productos en oferta", status_code=500)

    @router.get("/stats")
    async def get_product_stats():
        try:
            stats = product_service.get_product_stats()
            return success_envelope(data=stats, message="Estadisticas obtenidas exitosamente")
        except Exception:
            logger.exception("Unexpected error getting product stats")
            return error_envelope(message="Error al obtener estadisticas", status_code=500)

    @router.get("/health")
    async def products_healthcheck():
        try:
            sanity_service.query('*[_type == "product"][0...1]')
            return success_envelope(
                data={"status": "healthy", "service": "products-api"},
                message="API funcionando correctamente",
            )
        except Exception:
            logger.exception("Unexpected error in products healthcheck")
            return error_envelope(message="API con problemas", status_code=503)

    @router.get("/{product_id}/related")
    async def get_related_products(product_id: str, limit: int = 5):
        try:
            is_valid, errors = validator.validate_product_id(product_id)
            if not is_valid:
                return error_envelope(
                    message="ID de producto invalido",
                    errors=errors,
                    status_code=400,
                )

            safe_limit = max(1, min(limit, 50))
            related_products = product_service.get_related_products(product_id, safe_limit)
            if not related_products:
                product = product_service.get_product_by_id(product_id)
                if not product:
                    return error_envelope(message="Producto no encontrado", status_code=404)

            return success_envelope(
                data=related_products,
                message=f"{len(related_products)} productos relacionados encontrados",
                metadata={"count": len(related_products), "limit": safe_limit},
            )
        except Exception:
            logger.exception("Unexpected error getting related products")
            return error_envelope(message="Error al obtener productos relacionados", status_code=500)

    @router.get("/{product_id}")
    async def get_product(product_id: str):
        try:
            is_valid, errors = validator.validate_product_id(product_id)
            if not is_valid:
                return error_envelope(
                    message="ID de producto invalido",
                    errors=errors,
                    status_code=400,
                )

            product = product_service.get_product_by_id(product_id)
            if not product:
                return error_envelope(
                    message=f"Producto con ID {product_id} no encontrado",
                    status_code=404,
                )

            return success_envelope(data=product, message="Producto encontrado")
        except Exception:
            logger.exception("Unexpected error getting product")
            return error_envelope(message="Error al obtener producto", status_code=500)

    return router
