import os
from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class SimulationSettings(BaseSettings):
    """
    Simulation Service Environment & Configuration Settings.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    SERVICE_NAME: str = "Smart City Traffic Simulation Service"
    SERVICE_VERSION: str = "1.0.0"
    PORT: int = Field(default=8002, env="SIMULATION_SERVICE_PORT")

    # SUMO Engine Configuration
    SUMO_HOME: str = Field(default="/usr/share/sumo", env="SUMO_HOME")
    SUMO_GUI: bool = Field(default=False, env="SUMO_GUI")
    SUMO_CONFIG_PATH: str = Field(
        default="src/sumo/sample_grid.sumocfg", env="SUMO_CONFIG_PATH"
    )
    SIMULATION_STEP_MS: float = Field(default=1000.0, env="SIMULATION_STEP_MS")
    STEP_LENGTH: float = Field(default=1.0, description="Simulation step duration in seconds")

    # Telemetry Cache & Redis
    REDIS_URL: str = Field(default="redis://redis:6379/0", env="REDIS_URL")
    TELEMETRY_BROADCAST_REDIS: bool = True

    # Simulation Controls Defaults
    DEFAULT_NUM_VEHICLES: int = 50
    DEFAULT_INTERSECTIONS: int = 4


@lru_cache
def get_simulation_settings() -> SimulationSettings:
    return SimulationSettings()
