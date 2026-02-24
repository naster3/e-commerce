# MIT License - Shopping Cart Service
"""
Cliente de cache usando Redis.
"""
import json
import os
from typing import Optional, Any

try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False


class CacheClient:
    """Cliente de cache con Redis"""
    
    def __init__(self):
        self.enabled = os.getenv("REDIS_ENABLED", "false").lower() == "true" and REDIS_AVAILABLE
        self.client: Any = None
        
        if self.enabled:
            redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
            self.client = redis.from_url(redis_url, decode_responses=True)
        else:
            self.client = None
    
    def get(self, key: str) -> Optional[dict]:
        """Obtiene un valor del cache"""
        if not self.enabled or not self.client:
            return None
        
        try:
            value = self.client.get(key)
            if isinstance(value, (str, bytes, bytearray)):
                return json.loads(value)
            return None
        except Exception as e:
            print(f"Error al obtener del cache: {e}")
            return None
    
    def set(self, key: str, value: dict, ttl: int = 300):
        """Guarda un valor en el cache con TTL (segundos)"""
        if not self.enabled or not self.client:
            return
        
        try:
            self.client.setex(key, ttl, json.dumps(value))
        except Exception as e:
            print(f"Error al guardar en cache: {e}")
    
    def delete(self, key: str):
        """Elimina un valor del cache"""
        if not self.enabled or not self.client:
            return
        
        try:
            self.client.delete(key)
        except Exception as e:
            print(f"Error al eliminar del cache: {e}")
    
    def clear_pattern(self, pattern: str):
        """Elimina todas las keys que coinciden con el patrón"""
        if not self.enabled or not self.client:
            return
        
        try:
            keys = self.client.keys(pattern)
            if keys:
                self.client.delete(*keys)
        except Exception as e:
            print(f"Error al limpiar cache: {e}")


# Instancia global del cache
cache_client = CacheClient()
