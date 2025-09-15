from functools import wraps
import redis
import json
from app.config import settings
import logging

logger = logging.getLogger(__name__)

# Initialize Redis client
redis_client = redis.Redis.from_url(settings.REDIS_URL)

def cache_result(expire: int = 3600):
    """Decorator to cache function results in Redis"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Create a cache key based on function name and arguments
            key_parts = [func.__name__] + [str(arg) for arg in args] + [f"{k}={v}" for k, v in kwargs.items()]
            cache_key = "cache:" + ":".join(key_parts)
            
            # Try to get cached result
            try:
                cached_result = redis_client.get(cache_key)
                if cached_result:
                    logger.info(f"Cache hit for {cache_key}")
                    return json.loads(cached_result)
            except Exception as e:
                logger.error(f"Redis error: {str(e)}")
            
            # Execute function if not cached
            result = func(*args, **kwargs)
            
            # Cache the result
            try:
                redis_client.setex(cache_key, expire, json.dumps(result))
                logger.info(f"Cached result for {cache_key}")
            except Exception as e:
                logger.error(f"Failed to cache result: {str(e)}")
            
            return result
        return wrapper
    return decorator