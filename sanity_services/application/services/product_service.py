"""Catalog product service."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from sanity_services.application.services.dev_catalog import get_dev_products

logger = logging.getLogger(__name__)


class ProductService:
    """Domain-oriented product query service backed by Sanity CMS."""

    PRODUCT_FIELDS = """
        _id,
        _type,
        brand,
        name,
        "slug": slug.current,
        price,
        originalPrice,
        category,
        rating,
        reviews,
        stock,
        isFeatured,
        _createdAt,
        colors,
        sizes,
        description,
        "images": images[]{
            asset->{
                _id,
                url
            }
        },
        "image": images[0]{
            asset->{
                _id,
                url
            }
        }
    """

    def __init__(self, sanity_client: Any):
        self.sanity = sanity_client

    def get_products(self, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        filters = filters or {}
        try:
            query = self._build_query(filters)
            products = self._ensure_list(self.sanity.query(query))
            return {"products": products, "total": len(products)}
        except Exception:
            logger.exception("Failed to fetch products from Sanity")
            products = self._apply_local_filters(get_dev_products(), filters)
            return {"products": products, "total": len(products)}

    def get_product_by_id(self, product_id: str) -> Optional[Dict[str, Any]]:
        if not product_id:
            return None

        try:
            query = f"""
                *[_type == "product" && _id == "{self._sanitize_string(product_id)}"]{{{self.PRODUCT_FIELDS}}}[0]
            """
            product = self.sanity.query(query)
            return product if product else None
        except Exception:
            logger.exception("Failed to fetch product by id", extra={"product_id": product_id})
            return next(
                (product for product in get_dev_products() if product.get("_id") == product_id),
                None,
            )

    def get_categories(self) -> List[str]:
        try:
            query = 'array::unique(*[_type == "product" && defined(category)].category)'
            categories = self._ensure_list(self.sanity.query(query))
            categories.sort()
            return categories
        except Exception:
            logger.exception("Failed to fetch categories")
            return sorted(
                {
                    str(product.get("category"))
                    for product in get_dev_products()
                    if product.get("category")
                }
            )

    def search_products(self, search_term: str) -> List[Dict[str, Any]]:
        if not search_term:
            return []

        try:
            sanitized_term = self._sanitize_string(search_term)
            query = f"""
                *[_type == "product" && (
                    name match "*{sanitized_term}*" ||
                    description match "*{sanitized_term}*" ||
                    category match "*{sanitized_term}*"
                )]{{{self.PRODUCT_FIELDS}}} | order(name asc)
            """
            return self._ensure_list(self.sanity.query(query))
        except Exception:
            logger.exception("Failed to search products", extra={"search_term": search_term})
            return self._apply_local_filters(get_dev_products(), {"search": search_term})

    def get_featured_products(self, limit: int = 10) -> List[Dict[str, Any]]:
        try:
            limit = max(1, min(limit, 100))
            query = f"""
                *[_type == "product"] | order(isFeatured desc, rating desc, reviews desc){{{self.PRODUCT_FIELDS}}}[0...{limit}]
            """
            return self._ensure_list(self.sanity.query(query))
        except Exception:
            logger.exception("Failed to fetch featured products", extra={"limit": limit})
            return [
                product for product in get_dev_products() if product.get("isFeatured")
            ][:limit]

    def get_products_on_sale(self, limit: int = 20) -> List[Dict[str, Any]]:
        try:
            limit = max(1, min(limit, 100))
            query = f"""
                *[_type == "product" && defined(originalPrice) && originalPrice > price]{{
                    {self.PRODUCT_FIELDS},
                    "discount": round((originalPrice - price) / originalPrice * 100)
                }} | order(discount desc)[0...{limit}]
            """
            return self._ensure_list(self.sanity.query(query))
        except Exception:
            logger.exception("Failed to fetch on-sale products", extra={"limit": limit})
            return [
                product
                for product in get_dev_products()
                if product.get("originalPrice") and float(product["originalPrice"]) > float(product["price"])
            ][:limit]

    def get_related_products(self, product_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        if not product_id:
            return []

        try:
            product = self.get_product_by_id(product_id)
            if not product or "category" not in product:
                return []

            category = product["category"]
            limit = max(1, min(limit, 50))
            query = f"""
                *[_type == "product" && category == "{self._sanitize_string(category)}" && _id != "{self._sanitize_string(product_id)}"]{{{self.PRODUCT_FIELDS}}} | order(rating desc)[0...{limit}]
            """
            return self._ensure_list(self.sanity.query(query))
        except Exception:
            logger.exception(
                "Failed to fetch related products",
                extra={"product_id": product_id, "limit": limit},
            )
            product = self.get_product_by_id(product_id)
            if not product or "category" not in product:
                return []
            return [
                item
                for item in get_dev_products()
                if item.get("_id") != product_id and item.get("category") == product.get("category")
            ][:limit]

    def get_product_stats(self) -> Dict[str, Any]:
        try:
            query = """
                {
                    "total_products": count(*[_type == "product"]),
                    "categories": count(array::unique(*[_type == "product"].category)),
                    "avg_price": math::avg(*[_type == "product"].price),
                    "min_price": math::min(*[_type == "product"].price),
                    "max_price": math::max(*[_type == "product"].price),
                    "avg_rating": math::avg(*[_type == "product" && defined(rating)].rating),
                    "total_reviews": math::sum(*[_type == "product" && defined(reviews)].reviews),
                    "featured_products": count(*[_type == "product" && isFeatured == true]),
                    "products_on_sale": count(*[_type == "product" && defined(originalPrice) && originalPrice > price])
                }
            """
            stats = self.sanity.query(query)
            return stats if isinstance(stats, dict) else {}
        except Exception:
            logger.exception("Failed to fetch product stats")
            products = get_dev_products()
            prices = [float(product["price"]) for product in products if product.get("price") is not None]
            ratings = [float(product["rating"]) for product in products if product.get("rating") is not None]
            reviews = [int(product["reviews"]) for product in products if product.get("reviews") is not None]
            categories = {product.get("category") for product in products if product.get("category")}
            return {
                "total_products": len(products),
                "categories": len(categories),
                "avg_price": (sum(prices) / len(prices)) if prices else 0,
                "min_price": min(prices) if prices else 0,
                "max_price": max(prices) if prices else 0,
                "avg_rating": (sum(ratings) / len(ratings)) if ratings else 0,
                "total_reviews": sum(reviews),
                "featured_products": sum(1 for product in products if product.get("isFeatured")),
                "products_on_sale": sum(
                    1
                    for product in products
                    if product.get("originalPrice") and float(product["originalPrice"]) > float(product["price"])
                ),
            }

    def _build_query(self, filters: Dict[str, Any]) -> str:
        conditions = ['_type == "product"']

        if filters.get("category"):
            conditions.append(f'category == "{self._sanitize_string(filters["category"])}"')

        if filters.get("min_price") is not None:
            conditions.append(f'price >= {self._sanitize_number(filters["min_price"])}')

        if filters.get("max_price") is not None:
            conditions.append(f'price <= {self._sanitize_number(filters["max_price"])}')

        if filters.get("min_rating") is not None:
            conditions.append(f'rating >= {self._sanitize_number(filters["min_rating"])}')

        if filters.get("color"):
            conditions.append(f'"{self._sanitize_string(filters["color"])}" in colors')

        if filters.get("size") is not None:
            conditions.append(f'{self._sanitize_number(filters["size"])} in sizes')

        filter_string = " && ".join(conditions)
        query = f"*[{filter_string}]{{{self.PRODUCT_FIELDS}}}"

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

    @staticmethod
    def _ensure_list(data: Any) -> List[Any]:
        if data is None:
            return []
        return data if isinstance(data, list) else []

    @staticmethod
    def _sanitize_string(value: str) -> str:
        if not isinstance(value, str):
            return str(value)
        return value.replace('"', '\\"').replace("'", "\\'")

    @staticmethod
    def _sanitize_number(value: Any) -> float:
        try:
            return float(value)
        except (ValueError, TypeError):
            return 0.0

    def _apply_local_filters(self, products: List[Dict[str, Any]], filters: Dict[str, Any]) -> List[Dict[str, Any]]:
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
