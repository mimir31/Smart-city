from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class RoutingSettings(BaseSettings):
    """
    Routing Service Configuration Settings.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    SERVICE_NAME: str = "Smart City Eco Routing Service"
    SERVICE_VERSION: str = "1.0.0"
    PORT: int = Field(default=8003, env="ROUTING_SERVICE_PORT")

    DEFAULT_ALGORITHM: str = Field(default="AStar", env="ROUTING_ALGORITHM")
    REDIS_URL: str = Field(default="redis://redis:6379/0", env="REDIS_URL")


@lru_cache
def get_routing_settings() -> RoutingSettings:
    return RoutingSettings()
