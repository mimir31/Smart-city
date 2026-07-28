from functools import lru_cache
from typing import List, Union
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application Settings configuration using Pydantic Settings v2.
    Loads settings from environment variables or .env file.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Application Information
    PROJECT_NAME: str = "Smart City Traffic Optimization API"
    PROJECT_VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: str = Field(default="development", env="NODE_ENV")
    DEBUG: bool = Field(default=True)
    LOG_LEVEL: str = Field(default="INFO")

    # Security & Authentication Foundation
    SECRET_KEY: str = Field(
        default="super_secret_jwt_key_change_in_production",
        description="JWT Secret key for API authentication",
    )
    ALLOWED_ORIGINS: List[str] = ["*"]

    # Database Configuration (PostgreSQL + PostGIS)
    POSTGRES_HOST: str = Field(default="postgres")
    POSTGRES_PORT: int = Field(default=5432)
    POSTGRES_DB: str = Field(default="smart_city_traffic")
    POSTGRES_USER: str = Field(default="postgres_user")
    POSTGRES_PASSWORD: str = Field(default="postgres_password_secure_change_me")
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres_user:postgres_password_secure_change_me@postgres:5432/smart_city_traffic"
    )

    # Database Connection Pool Settings
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 1800

    # Redis Cache & Pub/Sub Configuration
    REDIS_HOST: str = Field(default="redis")
    REDIS_PORT: int = Field(default=6379)
    REDIS_URL: str = Field(default="redis://redis:6379/0")
    REDIS_POOL_SIZE: int = 10

    # Microservices External URLs
    AI_SERVICE_URL: str = Field(default="http://ai-service:8001")
    SIMULATION_SERVICE_URL: str = Field(default="http://simulation-service:8002")
    ROUTING_SERVICE_URL: str = Field(default="http://routing-service:8003")
    SIGNAL_SERVICE_URL: str = Field(default="http://signal-service:8004")


@lru_cache
def get_settings() -> Settings:
    """
    Cached settings instance to prevent re-parsing environment variables per request.
    """
    return Settings()
