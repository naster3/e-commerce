"""Helpers internos para mantener `ProductService` enfocado."""

from __future__ import annotations

from typing import Any, Dict, List


def build_product_query(
    filters: Dict[str, Any],
    *,
    product_fields: str,
    sanitize_string,
    sanitize_number,
) -> str:
    conditions = ['_type == "product"']

    if filters.get("category"):
        conditions.append(f'category == "{sanitize_string(filters["category"])}"')

    if filters.get("min_price") is not None:
        conditions.append(f'price >= {sanitize_number(filters["min_price"])}')

    if filters.get("max_price") is not None:
        conditions.append(f'price <= {sanitize_number(filters["max_price"])}')

    if filters.get("min_rating") is not None:
        conditions.append(f'rating >= {sanitize_number(filters["min_rating"])}')

    if filters.get("color"):
        conditions.append(f'"{sanitize_string(filters["color"])}" in colors')

    if filters.get("size") is not None:
        conditions.append(f'{sanitize_number(filters["size"])} in sizes')

    filter_string = " && ".join(conditions)
    query = f"*[{filter_string}]{{{product_fields}}}"

    sort_option = filters.get("sort", "name_asc")
    sort_map = {
        "name_asc": " | order(name asc)",
        "name_desc": " | order(name desc)",
        "price_asc": " | order(price asc)",
        "price_desc": " | order(price desc)",
        "rating_desc": " | order(rating desc)",
    }
    if sort_option in sort_map:
        query += sort_map[sort_option]

    limit = max(1, min(filters.get("limit", 100), 1000))
    offset = max(0, filters.get("offset", 0))
    return f"{query}[{offset}...{offset + limit}]"


def apply_local_filters(products: List[Dict[str, Any]], filters: Dict[str, Any]) -> List[Dict[str, Any]]:
    filtered = list(products)
    search = str(filters.get("search", "")).strip().lower()
    category = str(filters.get("category", "")).strip()
    color = str(filters.get("color", "")).strip().lower()
    size = str(filters.get("size", "")).strip().lower()
    min_price = filters.get("min_price")
    max_price = filters.get("max_price")
    min_rating = filters.get("min_rating")

    if search:
        filtered = [
            product
            for product in filtered
            if search in str(product.get("name", "")).lower()
            or search in str(product.get("brand", "")).lower()
            or search in str(product.get("category", "")).lower()
            or search in str(product.get("description", "")).lower()
        ]

    if category:
        filtered = [product for product in filtered if product.get("category") == category]

    if color:
        filtered = [
            product
            for product in filtered
            if any(str(item).lower() == color for item in product.get("colors", []))
        ]

    if size:
        filtered = [
            product
            for product in filtered
            if any(str(item).lower() == size for item in product.get("sizes", []))
        ]

    if min_price is not None:
        filtered = [product for product in filtered if float(product.get("price", 0)) >= float(min_price)]

    if max_price is not None:
        filtered = [product for product in filtered if float(product.get("price", 0)) <= float(max_price)]

    if min_rating is not None:
        filtered = [product for product in filtered if float(product.get("rating", 0)) >= float(min_rating)]

    sort_option = filters.get("sort", "name_asc")
    if sort_option == "name_desc":
        filtered.sort(key=lambda product: str(product.get("name", "")).lower(), reverse=True)
    elif sort_option == "price_asc":
        filtered.sort(key=lambda product: float(product.get("price", 0)))
    elif sort_option == "price_desc":
        filtered.sort(key=lambda product: float(product.get("price", 0)), reverse=True)
    elif sort_option == "rating_desc":
        filtered.sort(key=lambda product: float(product.get("rating", 0)), reverse=True)
    else:
        filtered.sort(key=lambda product: str(product.get("name", "")).lower())

    offset = max(0, int(filters.get("offset", 0) or 0))
    limit = max(1, min(int(filters.get("limit", 100) or 100), 1000))
    return filtered[offset : offset + limit]
