import asyncio
import json
import logging
from typing import Optional
from src.domain.entities.traffic_fusion import UnifiedTrafficState
from src.infrastructure.cache.redis_client import redis_manager

logger = logging.getLogger("smart_city_backend.fusion_cache")

REDIS_TRAFFIC_STATE_KEY = "smart_city:traffic:live_state"


class FusionCacheStore:
    """
    Thread-safe in-memory & Redis cache store for the Unified Traffic State.
    """

    def __init__(self) -> None:
        self._current_state: Optional[UnifiedTrafficState] = None
        self._lock = asyncio.Lock()

    async def update_state(self, state: UnifiedTrafficState) -> None:
        """
        Updates the in-memory cache and publishes to Redis cache.
        """
        async with self._lock:
            self._current_state = state

        # Asynchronously update Redis cache if connected
        try:
            if redis_manager._redis_client:
                json_str = state.model_dump_json()
                await redis_manager._redis_client.set(REDIS_TRAFFIC_STATE_KEY, json_str, ex=10)
                await redis_manager._redis_client.publish("traffic_state_updates", json_str)
        except Exception as err:
            logger.debug(f"Redis cache update skipped: {err}")

    async def get_state(self) -> Optional[UnifiedTrafficState]:
        """
        Retrieves the latest unified traffic state from memory or Redis.
        """
        async with self._lock:
            if self._current_state:
                return self._current_state

        # Fallback to Redis lookup if in-memory cache is cold
        try:
            if redis_manager._redis_client:
                cached_json = await redis_manager._redis_client.get(REDIS_TRAFFIC_STATE_KEY)
                if cached_json:
                    return UnifiedTrafficState.model_validate_json(cached_json)
        except Exception as err:
            logger.debug(f"Redis lookup failed: {err}")

        return None


# Global singleton instance
fusion_cache = FusionCacheStore()
