from datetime import datetime
from pydantic import BaseModel, Field


class ComponentHealth(BaseModel):
    """
    Status of an individual infrastructure dependency (Database, Redis, etc.)
    """

    status: str = Field(description="'healthy' or 'unhealthy'")
    connected: bool = Field(description="True if connection succeeded")
    latency_ms: float = Field(default=0.0, description="Ping latency in milliseconds")


class HealthCheckResponse(BaseModel):
    """
    Comprehensive system health check response schema.
    """

    status: str = Field(description="Overall system status ('healthy' or 'degraded')")
    environment: str = Field(description="Current deployment environment")
    version: str = Field(description="Service API version")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    components: dict[str, ComponentHealth] = Field(
        description="Health states of individual dependencies"
    )
