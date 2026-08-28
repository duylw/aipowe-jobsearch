import os
import json
from typing import Optional, Any
import redis
from app.core.config import settings

# Global Connection Pool for Redis
_redis_pool: Optional[redis.ConnectionPool] = None
_redis_client: Optional[redis.Redis] = None


def get_redis_pool() -> redis.ConnectionPool:
    global _redis_pool
    if _redis_pool is None:
        _redis_pool = redis.ConnectionPool.from_url(
            settings.sync_redis_url,
            max_connections=20,
            socket_timeout=2.0,
            socket_connect_timeout=2.0,
            retry_on_timeout=True,
            decode_responses=True
        )
    return _redis_pool


def get_redis_client() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        pool = get_redis_pool()
        _redis_client = redis.Redis(connection_pool=pool)
    return _redis_client
