"""
Servicio de Productos
Maneja operaciones de consulta y filtrado de productos en Sanity CMS
"""
from typing import List, Dict, Any, Optional


class ProductService:
    """Servicio de dominio para gestión de productos en Sanity CMS"""
    
    PRODUCT_FIELDS = '''
        _id,
        _type,
        name,
        price,
        originalPrice,
        category,
        rating,
        reviews,
        stock,
        isFeatured,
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
    '''
    
    def __init__(self, sanity_client: Any):
        """
        Inicializa el servicio de productos
        
        Args:
            sanity_client: Cliente de Sanity para ejecutar queries GROQ
        """
        self.sanity = sanity_client
    
    def get_products(self, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Obtiene productos con filtros opcionales
        
        Args:
            filters: Diccionario con filtros opcionales
            
        Returns:
            Dict con 'products' (lista) y 'total' (int)
        """
        try:
            filters = filters or {}
            query = self._build_query(filters)
            
            print(f"Query GROQ generado: {query}")
            
            products = self.sanity.query(query)
            products = self._ensure_list(products)
            
            print(f"Productos obtenidos: {len(products)}")
            
            return {
                'products': products,
                'total': len(products)
            }
            
        except Exception as e:
            print(f"Error en get_products: {str(e)}")
            return {
                'products': [],
                'total': 0
            }
    
    def get_product_by_id(self, product_id: str) -> Optional[Dict[str, Any]]:
        """
        Obtiene un producto específico por ID
        
        Args:
            product_id: ID del producto
            
        Returns:
            Producto o None si no existe
        """
        if not product_id:
            return None
        
        try:
            query = f'''
                *[_type == "product" && _id == "{self._sanitize_string(product_id)}"]{{{self.PRODUCT_FIELDS}}}[0]
            '''
            
            product = self.sanity.query(query)
            return product if product else None
            
        except Exception as e:
            print(f"Error obteniendo producto {product_id}: {str(e)}")
            return None
    
    def get_categories(self) -> List[str]:
        """
        Obtiene todas las categorías únicas de productos
        
        Returns:
            Lista de categorías ordenadas alfabéticamente
        """
        try:
            query = 'array::unique(*[_type == "product" && defined(category)].category)'
            categories = self.sanity.query(query)
            categories = self._ensure_list(categories)
            categories.sort()
            
            return categories
            
        except Exception as e:
            print(f"Error obteniendo categorias: {str(e)}")
            return []
    
    def search_products(self, search_term: str) -> List[Dict[str, Any]]:
        """
        Busca productos por nombre, descripción o categoría
        
        Args:
            search_term: Término de búsqueda
            
        Returns:
            Lista de productos que coinciden con la búsqueda
        """
        if not search_term:
            return []
        
        try:
            sanitized_term = self._sanitize_string(search_term)
            query = f'''
                *[_type == "product" && (
                    name match "*{sanitized_term}*" || 
                    description match "*{sanitized_term}*" ||
                    category match "*{sanitized_term}*"
                )]{{{self.PRODUCT_FIELDS}}} | order(name asc)
            '''
            
            products = self.sanity.query(query)
            return self._ensure_list(products)
            
        except Exception as e:
            print(f"Error buscando productos: {str(e)}")
            return []
    
    def get_featured_products(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Obtiene productos destacados (mejor rating)
        
        Args:
            limit: Número máximo de productos a retornar
            
        Returns:
            Lista de productos destacados
        """
        try:
            limit = max(1, min(limit, 100))
            query = f'''
                *[_type == "product"] | order(isFeatured desc, rating desc, reviews desc){{{self.PRODUCT_FIELDS}}}[0...{limit}]
            '''
            
            products = self.sanity.query(query)
            return self._ensure_list(products)
            
        except Exception as e:
            print(f"Error obteniendo productos destacados: {str(e)}")
            return []
    
    def get_products_on_sale(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Obtiene productos en oferta (con descuento)
        
        Args:
            limit: Número máximo de productos a retornar
            
        Returns:
            Lista de productos en oferta con campo 'discount'
        """
        try:
            limit = max(1, min(limit, 100))
            query = f'''
                *[_type == "product" && defined(originalPrice) && originalPrice > price]{{
                    {self.PRODUCT_FIELDS},
                    "discount": round((originalPrice - price) / originalPrice * 100)
                }} | order(discount desc)[0...{limit}]
            '''
            
            products = self.sanity.query(query)
            return self._ensure_list(products)
            
        except Exception as e:
            print(f"Error obteniendo productos en oferta: {str(e)}")
            return []
    
    def get_related_products(self, product_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Obtiene productos relacionados (misma categoría)
        
        Args:
            product_id: ID del producto de referencia
            limit: Número máximo de productos a retornar
            
        Returns:
            Lista de productos relacionados
        """
        if not product_id:
            return []
        
        try:
            product = self.get_product_by_id(product_id)
            
            if not product or 'category' not in product:
                return []
            
            category = product['category']
            limit = max(1, min(limit, 50))
            
            query = f'''
                *[_type == "product" && category == "{self._sanitize_string(category)}" && _id != "{self._sanitize_string(product_id)}"]{{{self.PRODUCT_FIELDS}}} | order(rating desc)[0...{limit}]
            '''
            
            products = self.sanity.query(query)
            return self._ensure_list(products)
            
        except Exception as e:
            print(f"Error obteniendo productos relacionados: {str(e)}")
            return []
    
    def get_product_stats(self) -> Dict[str, Any]:
        """
        Obtiene estadísticas generales de productos
        
        Returns:
            Dict con estadísticas (total, categorías, precios, ratings, etc.)
        """
        try:
            query = '''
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
            '''
            
            stats = self.sanity.query(query)
            return stats if isinstance(stats, dict) else {}
            
        except Exception as e:
            print(f"Error obteniendo estadisticas: {str(e)}")
            return {}
    
    def _build_query(self, filters: Dict[str, Any]) -> str:
        """
        Construye query GROQ basado en filtros
        
        Args:
            filters: Diccionario de filtros a aplicar
            
        Returns:
            Query GROQ como string
        """
        conditions = ['_type == "product"']
        
        if filters.get('category'):
            conditions.append(f'category == "{self._sanitize_string(filters["category"])}"')
        
        if filters.get('min_price') is not None:
            conditions.append(f'price >= {self._sanitize_number(filters["min_price"])}')
        
        if filters.get('max_price') is not None:
            conditions.append(f'price <= {self._sanitize_number(filters["max_price"])}')
        
        if filters.get('min_rating') is not None:
            conditions.append(f'rating >= {self._sanitize_number(filters["min_rating"])}')
        
        if filters.get('color'):
            conditions.append(f'"{self._sanitize_string(filters["color"])}" in colors')
        
        if filters.get('size') is not None:
            conditions.append(f'{self._sanitize_number(filters["size"])} in sizes')
        
        filter_string = ' && '.join(conditions)
        query = f'*[{filter_string}]{{{self.PRODUCT_FIELDS}}}'
        
        sort_option = filters.get('sort', 'name_asc')
        sort_map = {
            'name_asc': ' | order(name asc)',
            'name_desc': ' | order(name desc)',
            'price_asc': ' | order(price asc)',
            'price_desc': ' | order(price desc)',
            'rating_desc': ' | order(rating desc)',
        }
        
        if sort_option in sort_map:
            query += sort_map[sort_option]
        
        limit = max(1, min(filters.get('limit', 100), 1000))
        offset = max(0, filters.get('offset', 0))
        query += f'[{offset}...{offset + limit}]'
        
        return query
    
    @staticmethod
    def _ensure_list(data: Any) -> List:
        """
        Asegura que el dato sea una lista
        
        Args:
            data: Dato a verificar
            
        Returns:
            Lista vacía o el dato si ya es lista
        """
        if data is None:
            return []
        return data if isinstance(data, list) else []
    
    @staticmethod
    def _sanitize_string(value: str) -> str:
        """
        Sanitiza strings para prevenir inyección en queries GROQ
        
        Args:
            value: String a sanitizar
            
        Returns:
            String sanitizado
        """
        if not isinstance(value, str):
            return str(value)
        return value.replace('"', '\\"').replace("'", "\\'")
    
    @staticmethod
    def _sanitize_number(value: Any) -> float:
        """
        Sanitiza y convierte valores numéricos
        
        Args:
            value: Valor a sanitizar
            
        Returns:
            Valor numérico flotante
        """
        try:
            return float(value)
        except (ValueError, TypeError):
            return 0.0
