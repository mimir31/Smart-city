import logging
from typing import AsyncGenerator
import redis.asyncio as aioredis
from src.config.settings import get_settings

logger = logging.getLogger("smart_city_backend.redis")


class RedisManager:
    """
    Manages Redis async connection pool lifecycle.
    """

    def __init__(self) -> None:
        self._redis_client: aioredis.Redis | None = None

    async def initialize(self) -> None:
        """
        Initializes the Redis connection pool.
        """
        settings = get_settings()
        logger.info(f"Initializing Redis Connection Pool at {settings.REDIS_URL}...")
        self._redis_client = aioredis.from_url(
            settings.REDIS_URL,
            max_connections=settings.REDIS_POOL_SIZE,
            decode_responses=True,
        )

    async def close(self) -> None:
        """
        Closes the Redis connection pool.
        """
        if self._redis_client:
            logger.info("Closing Redis connection pool...")
            await self._redis_client.aclose()
            self._redis_client = None

    async def check_health(self) -> bool:
        """
        Pings Redis server to verify connectivity.
        """
        if not self._redis_client:
            return False
        try:
            pong = await self._redis_client.ping()
            return pong is True
        except Exception as err:
            logger.error(f"Redis Health Check Failed: {err}")
            return False

    async def get_client(self) -> AsyncGenerator[aioredis.Redis, None]:
        """
        Dependency generator providing Redis client instance.
        """
        if not self._redis_client:
            raise RuntimeError("RedisManager is not initialized.")
        yield self._redis_client


# Global singleton instance
redis_manager = RedisManager()
