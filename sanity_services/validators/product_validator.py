"""
Validador de Productos - Versión CORREGIDA
"""
from typing import Dict, Tuple, List, Any


class ProductValidator:
    """Validador para parámetros de productos"""
    
    VALID_SORT_OPTIONS = [
        'name_asc', 'name_desc',
        'price_asc', 'price_desc',
        'rating_desc'
    ]
    
    def validate_filters(self, filters: Dict) -> Tuple[bool, Dict]:
        """
        Valida los filtros de productos
        
        Returns:
            Tuple[bool, Dict]: (es_valido, errores)
        """
        errors = {}
        
        # Validar sort
        if 'sort' in filters:
            if filters['sort'] not in self.VALID_SORT_OPTIONS:
                errors['sort'] = f'Opción de ordenamiento inválida. Opciones válidas: {", ".join(self.VALID_SORT_OPTIONS)}'
        
        # Validar min_price
        if 'min_price' in filters:
            if filters['min_price'] < 0:
                errors['min_price'] = 'El precio mínimo debe ser mayor o igual a 0'
        
        # Validar max_price
        if 'max_price' in filters:
            if filters['max_price'] < 0:
                errors['max_price'] = 'El precio máximo debe ser mayor o igual a 0'
            
            # Validar que max_price >= min_price
            if 'min_price' in filters and filters['max_price'] < filters['min_price']:
                errors['price_range'] = 'El precio máximo debe ser mayor o igual al precio mínimo'
        
        # Validar min_rating
        if 'min_rating' in filters:
            if not 0 <= filters['min_rating'] <= 5:
                errors['min_rating'] = 'El rating mínimo debe estar entre 0 y 5'
        
        # Validar limit
        if 'limit' in filters:
            if not 1 <= filters['limit'] <= 500:
                errors['limit'] = 'El límite debe estar entre 1 y 500'
        
        # Validar offset
        if 'offset' in filters:
            if filters['offset'] < 0:
                errors['offset'] = 'El offset debe ser mayor o igual a 0'
        
        # Validar size
        if 'size' in filters:
            if not 20 <= filters['size'] <= 60:
                errors['size'] = 'La talla debe estar entre 20 y 60'
        
        # Validar category (string no vacío)
        if 'category' in filters:
            if not isinstance(filters['category'], str) or not filters['category'].strip():
                errors['category'] = 'La categoría debe ser un texto válido'
        
        # Validar color (string no vacío)
        if 'color' in filters:
            if not isinstance(filters['color'], str) or not filters['color'].strip():
                errors['color'] = 'El color debe ser un texto válido'
        
        is_valid = len(errors) == 0
        return is_valid, errors
    
    def validate_search_query(self, query: str) -> Tuple[bool, Dict]:
        """
        Valida el query de búsqueda
        
        Returns:
            Tuple[bool, Dict]: (es_valido, errores)
        """
        errors = {}
        
        if not query or not isinstance(query, str):
            errors['query'] = 'El término de búsqueda es requerido'
        elif len(query.strip()) < 2:
            errors['query'] = 'El término de búsqueda debe tener al menos 2 caracteres'
        elif len(query) > 100:
            errors['query'] = 'El término de búsqueda no puede exceder 100 caracteres'
        
        is_valid = len(errors) == 0
        return is_valid, errors
    
    def validate_product_id(self, product_id: str) -> Tuple[bool, Dict]:
        """
        Valida el ID del producto
        
        Returns:
            Tuple[bool, Dict]: (es_valido, errores)
        """
        errors = {}
        
        if not product_id or not isinstance(product_id, str):
            errors['product_id'] = 'El ID del producto es requerido'
        elif not product_id.strip():
            errors['product_id'] = 'El ID del producto no puede estar vacío'
        
        is_valid = len(errors) == 0
        return is_valid, errors
    
    def validate_limit(self, limit: Any) -> Tuple[bool, Dict]:
        """
        Valida el parámetro limit
        
        Returns:
            Tuple[bool, Dict]: (es_valido, errores)
        """
        errors = {}
        
        try:
            limit_int = int(limit)
            if not 1 <= limit_int <= 500:
                errors['limit'] = 'El límite debe estar entre 1 y 500'
        except (ValueError, TypeError):
            errors['limit'] = 'El límite debe ser un número entero válido'
        
        is_valid = len(errors) == 0
        return is_valid, errors