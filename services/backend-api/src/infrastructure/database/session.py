import logging
from typing import AsyncGenerator
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from src.config.settings import get_settings

logger = logging.getLogger("smart_city_backend.database")

class DatabaseManager:
    """
    Manages PostgreSQL connection pool lifecycle and AsyncSession creation.
    """

    def __init__(self) -> None:
        self._engine: AsyncEngine | None = None
        self._session_factory: async_sessionmaker[AsyncSession] | None = None

    def initialize(self) -> None:
        """
        Initializes the async SQLAlchemy engine and session factory.
        """
        settings = get_settings()
        
        # Ensure database URL uses asyncpg driver
        db_url = settings.DATABASE_URL
        if db_url.startswith("postgresql://"):
            db_url = db_url.replace("postgresql://", "postgresql+asyncpg://", 1)

        logger.info("Initializing PostgreSQL Async Engine...")
        self._engine = create_async_engine(
            db_url,
            pool_size=settings.DB_POOL_SIZE,
            max_overflow=settings.DB_MAX_OVERFLOW,
            pool_timeout=settings.DB_POOL_TIMEOUT,
            pool_recycle=settings.DB_POOL_RECYCLE,
            echo=settings.DEBUG,
            future=True,
        )

        self._session_factory = async_sessionmaker(
            bind=self._engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
            autocommit=False,
        )

    async def close(self) -> None:
        """
        Closes the database connection pool gracefully.
        """
        if self._engine:
            logger.info("Closing PostgreSQL Async Engine connection pool...")
            await self._engine.dispose()
            self._engine = None
            self._session_factory = None

    async def check_health(self) -> bool:
        """
        Executes a lightweight ping query to verify database connectivity.
        """
        if not self._session_factory:
            return False
        try:
            async with self._session_factory() as session:
                result = await session.execute(text("SELECT 1"))
                return result.scalar() == 1
        except Exception as err:
            logger.error(f"PostgreSQL Health Check Failed: {err}")
            return False

    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """
        Dependency generator providing an isolated AsyncSession per request.
        """
        if not self._session_factory:
            raise RuntimeError("DatabaseManager is not initialized.")
        async with self._session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise


# Global singleton instance
db_manager = DatabaseManager()
