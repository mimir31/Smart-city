from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AIServiceSettings(BaseSettings):
    """
    AI Computer Vision Service Configuration Settings.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    SERVICE_NAME: str = "Smart City AI Vision Service (YOLOv8)"
    SERVICE_VERSION: str = "1.0.0"
    PORT: int = Field(default=8001, env="AI_SERVICE_PORT")

    # YOLO Model Parameters
    YOLO_MODEL_PATH: str = Field(default="yolov8n.pt", env="YOLO_MODEL_PATH")
    CONFIDENCE_THRESHOLD: float = Field(default=0.5, env="CONFIDENCE_THRESHOLD")
    IOU_THRESHOLD: float = Field(default=0.45)
    DEVICE: str = Field(default="cpu", description="'cpu' or 'cuda'")

    # Processing limits
    MAX_CCTV_STREAMS: int = Field(default=16)
    FRAME_SAMPLE_RATE: int = Field(default=2, description="Process every N-th frame")

    REDIS_URL: str = Field(default="redis://redis:6379/0", env="REDIS_URL")


@lru_cache
def get_ai_settings() -> AIServiceSettings:
    return AIServiceSettings()
