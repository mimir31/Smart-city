import time
from fastapi import APIRouter, Depends, status
from src.api.dependencies import get_app_settings
from src.api.v1.schemas.common import ResponseWrapper
from src.api.v1.schemas.health import ComponentHealth, HealthCheckResponse
from src.config.settings import Settings
from src.infrastructure.cache.redis_client import redis_manager
from src.infrastructure.database.session import db_manager

router = APIRouter(prefix="/health", tags=["Health & System"])


@router.get(
    "",
    response_model=ResponseWrapper[HealthCheckResponse],
    status_code=status.HTTP_200_OK,
    summary="System Health & Infrastructure Connection Status",
    description="Verifies the health and latency of PostgreSQL database and Redis cache connections.",
)
async def check_health(
    settings: Settings = Depends(get_app_settings),
) -> ResponseWrapper[HealthCheckResponse]:
    """
    Health check endpoint validating PostgreSQL and Redis connectivity.
    """
    # 1. PostgreSQL Health Check
    t0 = time.perf_counter()
    pg_healthy = await db_manager.check_health()
    pg_latency = (time.perf_counter() - t0) * 1000

    # 2. Redis Health Check
    t0 = time.perf_counter()
    redis_healthy = await redis_manager.check_health()
    redis_latency = (time.perf_counter() - t0) * 1000

    overall_healthy = pg_healthy and redis_healthy
    system_status = "healthy" if overall_healthy else "degraded"

    health_payload = HealthCheckResponse(
        status=system_status,
        environment=settings.ENVIRONMENT,
        version=settings.PROJECT_VERSION,
        components={
            "postgresql": ComponentHealth(
                status="healthy" if pg_healthy else "unhealthy",
                connected=pg_healthy,
                latency_ms=round(pg_latency, 2),
            ),
            "redis": ComponentHealth(
                status="healthy" if redis_healthy else "unhealthy",
                connected=redis_healthy,
                latency_ms=round(redis_latency, 2),
            ),
        },
    )

    return ResponseWrapper(
        success=overall_healthy,
        message=f"System is operating in {system_status} mode.",
        data=health_payload,
    )
