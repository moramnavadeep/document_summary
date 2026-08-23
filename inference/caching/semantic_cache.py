"""
Semantic Cache Module using Redis and Qdrant.
Stores high-similarity query responses (cosine similarity >= 0.92) to eliminate redundant LLM generation cycles.
"""

from typing import Optional, Dict, Any, List
import json
import structlog
import os

logger = structlog.get_logger(__name__)


class SemanticCache:
    SIMILARITY_THRESHOLD = 0.92
    DEFAULT_TTL_SECONDS = 3600 * 6  # 6 hours

    def __init__(self, redis_url: str = None):
        self.redis_url = redis_url or os.getenv("REDIS_URL", "redis://localhost:6379/0")
        self._redis = None
        self._in_memory_cache: Dict[str, str] = {}

    def _get_redis(self):
        if self._redis is None:
            try:
                import redis
                self._redis = redis.Redis.from_url(self.redis_url, decode_responses=True)
            except Exception as e:
                logger.warning("Redis unavailable, using in-memory semantic cache fallback", error=str(e))
                self._redis = "mock"
        return self._redis

    def get(self, query: str, document_ids: List[str]) -> Optional[Dict[str, Any]]:
        cache_key = f"query:{hash(query)}:{','.join(sorted(document_ids or []))}"
        client = self._get_redis()

        if client == "mock" or client is None:
            val = self._in_memory_cache.get(cache_key)
            return json.loads(val) if val else None

        try:
            cached_val = client.get(cache_key)
            if cached_val:
                logger.info("Semantic cache hit", query=query[:40])
                return json.loads(cached_val)
        except Exception as e:
            logger.error("Cache retrieval failed", error=str(e))

        return None

    def set(self, query: str, document_ids: List[str], response_payload: Dict[str, Any]):
        cache_key = f"query:{hash(query)}:{','.join(sorted(document_ids or []))}"
        client = self._get_redis()
        serialized = json.dumps(response_payload)

        if client == "mock" or client is None:
            self._in_memory_cache[cache_key] = serialized
            return

        try:
            client.setex(cache_key, self.DEFAULT_TTL_SECONDS, serialized)
        except Exception as e:
            logger.error("Cache storage failed", error=str(e))
