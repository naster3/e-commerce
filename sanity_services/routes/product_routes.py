# product_routes.py
"""
Routes para productos
Maneja operaciones CRUD y consultas de productos
"""
from flask import Blueprint, current_app, request
from services.product_service import ProductService
from services.sanity_client import sanity_service
from validators.product_validator import ProductValidator
from utils.response import success_response, error_response

products_bp = Blueprint('products', __name__)

product_service = ProductService(sanity_service)
validator = ProductValidator()


@products_bp.route('/', methods=['GET'])
def get_products():
    """
    Obtiene productos con filtros opcionales
    
    Query Parameters:
    - category: str - Filtrar por categoría
    - min_price: float - Precio mínimo
    - max_price: float - Precio máximo
    - min_rating: float - Rating mínimo
    - color: str - Filtrar por color
    - size: int - Filtrar por talla
    - sort: str - Ordenamiento (name_asc, name_desc, price_asc, price_desc, rating_desc)
    - limit: int - Límite de resultados
    - offset: int - Offset para paginación
    """
    try:
        filters = {
            'category': request.args.get('category'),
            'min_price': request.args.get('min_price', type=float),
            'max_price': request.args.get('max_price', type=float),
            'min_rating': request.args.get('min_rating', type=float),
            'color': request.args.get('color'),
            'size': request.args.get('size', type=int),
            'sort': request.args.get('sort', 'name_asc'),
            'limit': request.args.get('limit', 100, type=int),
            'offset': request.args.get('offset', 0, type=int)
        }
        
        filters = {k: v for k, v in filters.items() if v is not None}
        
        is_valid, errors = validator.validate_filters(filters)
        if not is_valid:
            return error_response(
                message='Filtros inválidos',
                errors=errors,
                status_code=400
            )
        
        result = product_service.get_products(filters)
        
        if not isinstance(result, dict):
            return error_response(
                message='Error en la respuesta del servicio',
                status_code=500
            )
        
        products = result.get('products', [])
        total = result.get('total', len(products))
        
        return success_response(
            data=products,
            message=f'{len(products)} productos encontrados',
            metadata={
                'total': total,
                'count': len(products),
                'limit': filters.get('limit', 100),
                'offset': filters.get('offset', 0),
                'filters_applied': {k: v for k, v in filters.items() if k not in ['limit', 'offset']}
            }
        )
        
    except ValueError as e:
        return error_response(
            message='Error en los parámetros',
            errors={'validation': str(e)},
            status_code=400
        )
    except Exception:
        current_app.logger.exception("Error inesperado al listar productos")
        return error_response(
            message='Error al obtener productos',
            status_code=500
        )


@products_bp.route('/<product_id>', methods=['GET'])
def get_product(product_id):
    """
    Obtiene un producto específico por ID
    """
    try:
        is_valid, errors = validator.validate_product_id(product_id)
        if not is_valid:
            return error_response(
                message='ID de producto inválido',
                errors=errors,
                status_code=400
            )
        
        product = product_service.get_product_by_id(product_id)
        
        if not product:
            return error_response(
                message=f'Producto con ID {product_id} no encontrado',
                status_code=404
            )
        
        return success_response(
            data=product,
            message='Producto encontrado'
        )
        
    except Exception:
        current_app.logger.exception("Error inesperado al obtener producto")
        return error_response(
            message='Error al obtener producto',
            status_code=500
        )


@products_bp.route('/health', methods=['GET'])
def health_check():
    """
    Verifica el estado de la API
    """
    try:
        sanity_service.query('*[_type == "product"][0...1]')
        
        return success_response(
            data={'status': 'healthy', 'service': 'products-api'},
            message='API funcionando correctamente'
        )
    except Exception:
        current_app.logger.exception("Error inesperado en healthcheck de productos")
        return error_response(
            message='API con problemas',
            status_code=503
        )
