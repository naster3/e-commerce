"""
Cliente de Sanity para interactuar con la API
"""
import requests
from typing import Optional, Dict, List, Any
from urllib.parse import urlencode, quote
from config.settings import Config


class SanityClient:
    """Cliente para operaciones con Sanity CMS"""
    
    def __init__(self):
        """Inicializa el cliente de Sanity con la configuración"""
        self._validate_config()
        
        self.project_id = Config.SANITY_PROJECT_ID
        self.dataset = Config.SANITY_DATASET
        self.token = Config.SANITY_TOKEN
        self.api_version = Config.SANITY_API_VERSION
        self.use_cdn = Config.SANITY_USE_CDN
        
        self.base_url = self._build_base_url()
        self.query_url = f'{self.base_url}/data/query/{self.dataset}'
        self.mutate_url = f'{self.base_url}/data/mutate/{self.dataset}'
        
        self.headers = {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json'
        }
    
    def _validate_config(self) -> None:
        """Valida que la configuración requerida esté presente"""
        if not Config.SANITY_PROJECT_ID:
            raise ValueError("SANITY_PROJECT_ID es requerido")
        if not Config.SANITY_TOKEN:
            raise ValueError("SANITY_TOKEN es requerido")
        if not Config.SANITY_DATASET:
            raise ValueError("SANITY_DATASET es requerido")
    
    def _build_base_url(self) -> str:
        """Construye la URL base según la configuración de CDN"""
        subdomain = 'apicdn' if self.use_cdn else 'api'
        return f'https://{self.project_id}.{subdomain}.sanity.io/v{self.api_version}'
    
    def query(self, groq_query: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """
        Ejecuta una query GROQ
        
        Args:
            groq_query: Query GROQ string
            params: Parámetros opcionales para la query
            
        Returns:
            Lista de resultados de la query
            
        Raises:
            Exception: Si hay un error al ejecutar la query
        """
        try:
            query_params = {'query': groq_query}
            
            if params:
                query_params.update(params)
            
            url = f'{self.query_url}?{urlencode(query_params, quote_via=quote)}'
            
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            return data.get('result', [])
            
        except requests.exceptions.Timeout:
            raise Exception("Timeout al ejecutar query en Sanity")
        except requests.exceptions.HTTPError as e:
            raise Exception(f"Error HTTP al ejecutar query en Sanity: {e.response.status_code}")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Error al ejecutar query en Sanity: {str(e)}")
        except ValueError as e:
            raise Exception(f"Error al parsear respuesta JSON de Sanity: {str(e)}")
    
    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """
        Obtiene un documento por ID
        
        Args:
            doc_id: ID del documento
            
        Returns:
            Documento si existe, None en caso contrario
            
        Raises:
            Exception: Si hay un error al obtener el documento
        """
        if not doc_id:
            raise ValueError("doc_id es requerido")
        
        try:
            groq_query = f'*[_id == "{doc_id}"][0]'
            result = self.query(groq_query)
            if isinstance(result, dict):
                return result
            if isinstance(result, list):
                return result[0] if result else None
            return None
            
        except Exception as e:
            raise Exception(f"Error al obtener documento {doc_id}: {str(e)}")
    
    def get_documents(self, doc_type: str, filters: Optional[Dict[str, Any]] = None) -> List[Dict]:
        """
        Obtiene documentos de un tipo específico
        
        Args:
            doc_type: Tipo de documento (_type en Sanity)
            filters: Filtros adicionales como dict
                     Ejemplo: {'published': True, 'order': 'title asc'}
            
        Returns:
            Lista de documentos
            
        Raises:
            Exception: Si hay un error al obtener documentos
        """
        if not doc_type:
            raise ValueError("doc_type es requerido")
        
        try:
            groq_query = f'*[_type == "{doc_type}"]'
            
            if filters:
                filter_conditions = self._build_filter_conditions(filters)
                if filter_conditions:
                    groq_query = f'*[_type == "{doc_type}" && {filter_conditions}]'
                
                if 'order' in filters:
                    groq_query += f' | order({filters["order"]})'
                
                if 'limit' in filters:
                    groq_query += f'[0...{filters["limit"]}]'
            
            return self.query(groq_query)
            
        except Exception as e:
            raise Exception(f"Error al obtener documentos de tipo {doc_type}: {str(e)}")
    
    def _build_filter_conditions(self, filters: Dict[str, Any]) -> str:
        """
        Construye condiciones de filtro para queries GROQ
        
        Args:
            filters: Diccionario de filtros
            
        Returns:
            String con condiciones GROQ
        """
        conditions = []
        
        for key, value in filters.items():
            if key in ['order', 'limit']:
                continue
            
            if isinstance(value, bool):
                conditions.append(f'{key} == {str(value).lower()}')
            elif isinstance(value, str):
                conditions.append(f'{key} == "{value}"')
            elif isinstance(value, (int, float)):
                conditions.append(f'{key} == {value}')
        
        return ' && '.join(conditions)


sanity_service = SanityClient()
