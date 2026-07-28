from fastapi import APIRouter, Depends, Query, status

from src.api.v1.schemas.common import ResponseWrapper
from src.domain.entities.traffic_fusion import UnifiedTrafficState
from src.infrastructure.cache.fusion_cache import fusion_cache
from src.use_cases.traffic.fusion_use_case import traffic_fusion_use_case

router = APIRouter(prefix="/traffic", tags=["Traffic & Fusion Engine"])


@router.get(
    "/live",
    response_model=ResponseWrapper[UnifiedTrafficState],
    status_code=status.HTTP_200_OK,
    summary="Get Unified Live Traffic State & Fused Vehicles",
    description="Returns city-wide unified traffic state merged from SUMO simulation data and YOLO computer vision camera detections. Updated every 1 second.",
)
async def get_live_traffic_state() -> ResponseWrapper[UnifiedTrafficState]:
    """
    Returns live unified traffic state.
    """
    state = await fusion_cache.get_state()
    
    # If state is missing or cold, execute immediate fusion fallback
    if not state:
        state = await traffic_fusion_use_case.execute_fusion()

    return ResponseWrapper(
        success=True,
        message="Unified live traffic state retrieved successfully.",
        data=state,
    )
