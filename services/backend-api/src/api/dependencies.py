from typing import AsyncGenerator
from fastapi import Depends
import redis.asyncio as aioredis
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.settings import Settings, get_settings
from src.infrastructure.cache.redis_client import redis_manager
from src.infrastructure.database.session import db_manager


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency injection provider for Async SQLAlchemy Database Session.
    """
    async for session in db_manager.get_session():
        yield session


async def get_redis() -> AsyncGenerator[aioredis.Redis, None]:
    """
    FastAPI dependency injection provider for Redis client instance.
    """
    async for client in redis_manager.get_client():
        yield client


def get_app_settings() -> Settings:
    """
    FastAPI dependency injection provider for application Settings.
    """
    return get_settings()
