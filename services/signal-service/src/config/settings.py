from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class SignalSettings(BaseSettings):
    """
    Signal Control Service Configuration Settings.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    SERVICE_NAME: str = "Smart City Adaptive Traffic Signal Service"
    SERVICE_VERSION: str = "1.0.0"
    PORT: int = Field(default=8004, env="SIGNAL_SERVICE_PORT")

    # Signal Timing Thresholds (in seconds)
    MIN_GREEN_DURATION: int = Field(default=10, description="Minimum green phase duration")
    MAX_GREEN_DURATION: int = Field(default=90, description="Maximum green phase duration")
    YELLOW_DURATION: int = Field(default=4, description="Yellow transition duration")
    ALL_RED_DURATION: int = Field(default=2, description="All-red clearance interval")

    REDIS_URL: str = Field(default="redis://redis:6379/0", env="REDIS_URL")


@lru_cache
def get_signal_settings() -> SignalSettings:
    return SignalSettings()
