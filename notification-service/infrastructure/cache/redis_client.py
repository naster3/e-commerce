import redis
import json
from typing import Optional, Any
import logging
from config.settings import settings


logger = logging.getLogger(__name__)


class RedisClient:
    """Redis client for caching and deduplication"""
    
    def __init__(self):
        self.client = redis.from_url(
            settings.REDIS_URL,
            decode_responses=True
        )
    
    def set_with_ttl(self, key: str, value: Any, ttl: int) -> bool:
        """Set a key with TTL in seconds"""
        try:
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            return bool(self.client.setex(key, ttl, value))
        except Exception as e:
            logger.warning("Redis set error: %s", e)
            return False
    
    def get(self, key: str) -> Optional[Any]:
        """Get a value by key"""
        try:
            value = self.client.get(key)
            if value is None:
                return None

            if isinstance(value, (str, bytes, bytearray)):
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return value

            # Defensive fallback for redis-py generic response types.
            return value
        except Exception as e:
            logger.warning("Redis get error: %s", e)
            return None
    
    def exists(self, key: str) -> bool:
        """Check if a key exists"""
        try:
            return bool(self.client.exists(key))
        except Exception as e:
            logger.warning("Redis exists error: %s", e)
            return False
    
    def delete(self, key: str) -> bool:
        """Delete a key"""
        try:
            return bool(self.client.delete(key))
        except Exception as e:
            logger.warning("Redis delete error: %s", e)
            return False
    
    def increment(self, key: str) -> int:
        """Increment a counter"""
        try:
            result = self.client.incr(key)
            if isinstance(result, int):
                return result
            if isinstance(result, (str, bytes, bytearray, float)):
                return int(result)
            return 0
        except Exception as e:
            logger.warning("Redis increment error: %s", e)
            return 0
    
    def set_rate_limit(self, key: str, limit: int, window: int = 60) -> bool:
        """Set rate limit (returns True if within limit)"""
        try:
            current = self.client.get(key)
            if current is None:
                self.client.setex(key, window, 1)
                return True

            if isinstance(current, (int, float)):
                current_count = int(current)
            elif isinstance(current, (str, bytes, bytearray)):
                current_count = int(current)
            else:
                # Defensive fallback for generic redis response typing.
                return True

            if current_count >= limit:
                return False

            self.client.incr(key)
            return True
        except Exception as e:
            logger.warning("Redis rate limit error: %s", e)
            return True  # Fail open
    
    def check_dedupe(self, dedupe_key: str, ttl: Optional[int] = None) -> bool:
        """
        Check if a message should be deduped.
        Returns True if duplicate (should skip), False if not (should process).
        """
        ttl_value = ttl if isinstance(ttl, int) and ttl > 0 else settings.DEDUPE_TTL
        ttl_seconds = int(ttl_value) if isinstance(ttl_value, int) and ttl_value > 0 else 3600
        
        key = f"dedupe:{dedupe_key}"
        try:
            created = self.client.set(key, "1", ex=ttl_seconds, nx=True)
            return not bool(created)
        except Exception:
            # Fallback to non-atomic path if redis client does not support set(..., nx=True, ex=...).
            if self.exists(key):
                return True
            self.set_with_ttl(key, "1", ttl_seconds)
            return False
    
    def ping(self) -> bool:
        """Check if Redis is connected"""
        try:
            return bool(self.client.ping())
        except Exception:
            return False


# Global Redis client instance
redis_client = RedisClient()


