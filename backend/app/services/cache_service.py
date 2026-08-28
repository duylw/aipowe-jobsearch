import json
import hashlib
from typing import Any, Optional, List, Dict
from datetime import datetime, date
from uuid import UUID
import redis

from app.core.config import settings
from app.core.redis import get_redis_client


class CustomJSONEncoder(json.JSONEncoder):
    """Encodes UUIDs and Datetimes into JSON serializable format."""
    def default(self, o: Any) -> Any:
        if isinstance(o, (datetime, date)):
            return o.isoformat()
        if isinstance(o, UUID):
            return str(o)
        return super().default(o)


class CacheService:
    """
    Service managing Redis Cache-Aside operations, Hash Key Generation,
    and Safe Non-blocking Cache Invalidation using SCAN.
    """

    def __init__(self, client: Optional[redis.Redis] = None):
        self.redis = client or get_redis_client()
        self.default_ttl = settings.REDIS_CACHE_TTL

    @staticmethod
    def generate_search_key(params: Dict[str, Any]) -> str:
        """Generates a deterministic MD5 cache key from search parameters."""
        clean_params = {k: v for k, v in sorted(params.items()) if v is not None}
        serialized = json.dumps(clean_params, sort_keys=True, cls=CustomJSONEncoder)
        md5_hash = hashlib.md5(serialized.encode("utf-8")).hexdigest()
        return f"search:jobs:{md5_hash}"

    @staticmethod
    def generate_job_detail_key(job_id: Any) -> str:
        return f"job:detail:{str(job_id)}"

    @staticmethod
    def generate_facets_key() -> str:
        return "facets:all"

    def get(self, key: str) -> Optional[Any]:
        """Fetch and deserialize cached value from Redis."""
        try:
            val = self.redis.get(key)
            if val:
                return json.loads(val)
        except Exception:
            return None
        return None

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Serialize and store value in Redis with TTL expiration."""
        try:
            ttl_seconds = ttl if ttl is not None else self.default_ttl
            serialized = json.dumps(value, cls=CustomJSONEncoder)
            self.redis.set(name=key, value=serialized, ex=ttl_seconds)
            return True
        except Exception:
            return False

    def delete(self, key: str) -> bool:
        """Delete a single key."""
        try:
            self.redis.delete(key)
            return True
        except Exception:
            return False

    def invalidate_patterns(self, patterns: Optional[List[str]] = None) -> int:
        """
        Safely invalidates keys matching glob patterns using non-blocking SCAN.
        """
        if patterns is None:
            patterns = ["search:jobs:*", "facets:*", "job:detail:*"]

        deleted_count = 0
        try:
            for pattern in patterns:
                # SCAN is non-blocking and memory-safe
                keys = list(self.redis.scan_iter(match=pattern, count=100))
                if keys:
                    deleted_count += self.redis.delete(*keys)
        except Exception:
            pass
        return deleted_count
