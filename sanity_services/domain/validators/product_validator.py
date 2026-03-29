"""Validation rules for catalog query parameters."""

from __future__ import annotations

from typing import Any, Dict, Tuple


class ProductValidator:
    """Validator for product query parameters."""

    VALID_SORT_OPTIONS = [
        "name_asc",
        "name_desc",
        "price_asc",
        "price_desc",
        "rating_desc",
    ]

    def validate_filters(self, filters: Dict[str, Any]) -> Tuple[bool, Dict[str, str]]:
        errors: Dict[str, str] = {}

        if "sort" in filters and filters["sort"] not in self.VALID_SORT_OPTIONS:
            errors["sort"] = (
                f'Opcion de ordenamiento invalida. Opciones validas: {", ".join(self.VALID_SORT_OPTIONS)}'
            )

        if "min_price" in filters and filters["min_price"] < 0:
            errors["min_price"] = "El precio minimo debe ser mayor o igual a 0"

        if "max_price" in filters:
            if filters["max_price"] < 0:
                errors["max_price"] = "El precio maximo debe ser mayor o igual a 0"
            if "min_price" in filters and filters["max_price"] < filters["min_price"]:
                errors["price_range"] = "El precio maximo debe ser mayor o igual al precio minimo"

        if "min_rating" in filters and not 0 <= filters["min_rating"] <= 5:
            errors["min_rating"] = "El rating minimo debe estar entre 0 y 5"

        if "limit" in filters and not 1 <= filters["limit"] <= 500:
            errors["limit"] = "El limite debe estar entre 1 y 500"

        if "offset" in filters and filters["offset"] < 0:
            errors["offset"] = "El offset debe ser mayor o igual a 0"

        if "size" in filters and not 20 <= filters["size"] <= 60:
            errors["size"] = "La talla debe estar entre 20 y 60"

        if "category" in filters and (
            not isinstance(filters["category"], str) or not filters["category"].strip()
        ):
            errors["category"] = "La categoria debe ser un texto valido"

        if "color" in filters and (
            not isinstance(filters["color"], str) or not filters["color"].strip()
        ):
            errors["color"] = "El color debe ser un texto valido"

        return len(errors) == 0, errors

    def validate_search_query(self, query: str) -> Tuple[bool, Dict[str, str]]:
        errors: Dict[str, str] = {}

        if not query or not isinstance(query, str):
            errors["query"] = "El termino de busqueda es requerido"
        elif len(query.strip()) < 2:
            errors["query"] = "El termino de busqueda debe tener al menos 2 caracteres"
        elif len(query) > 100:
            errors["query"] = "El termino de busqueda no puede exceder 100 caracteres"

        return len(errors) == 0, errors

    def validate_product_id(self, product_id: str) -> Tuple[bool, Dict[str, str]]:
        errors: Dict[str, str] = {}

        if not product_id or not isinstance(product_id, str):
            errors["product_id"] = "El ID del producto es requerido"
        elif not product_id.strip():
            errors["product_id"] = "El ID del producto no puede estar vacio"

        return len(errors) == 0, errors

    def validate_limit(self, limit: Any) -> Tuple[bool, Dict[str, str]]:
        errors: Dict[str, str] = {}

        try:
            limit_int = int(limit)
            if not 1 <= limit_int <= 500:
                errors["limit"] = "El limite debe estar entre 1 y 500"
        except (ValueError, TypeError):
            errors["limit"] = "El limite debe ser un numero entero valido"

        return len(errors) == 0, errors
