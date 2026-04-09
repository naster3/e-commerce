"""Rutas de detalle de producto y relacionados."""

from __future__ import annotations

from fastapi import APIRouter

from shared.http.asgi import error_envelope, success_envelope


def register_item_routes(router: APIRouter, *, product_service, validator, logger) -> None:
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
