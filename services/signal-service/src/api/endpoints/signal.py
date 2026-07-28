from fastapi import APIRouter, Depends, status

from src.api.dependencies import get_signal_engine
from src.domain.schemas import (
    IntersectionSignalStatus,
    SignalNetworkStatusResponse,
    SignalUpdateRequest,
)
from src.services.signal_engine import AdaptiveSignalEngine

router = APIRouter(prefix="/signal", tags=["Adaptive Signal Controller"])


@router.get(
    "/status",
    response_model=SignalNetworkStatusResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Network Traffic Signal Status",
    description="Returns current adaptive traffic light statuses, signal phase patterns, green/red phase durations, cycle lengths, and emergency vehicle priority override states across all intersections.",
)
async def get_signal_status(
    engine: AdaptiveSignalEngine = Depends(get_signal_engine),
) -> SignalNetworkStatusResponse:
    """
    Returns network-wide traffic signal status payload.
    """
    return engine.get_network_status()


@router.post(
    "/update",
    response_model=IntersectionSignalStatus,
    status_code=status.HTTP_200_OK,
    summary="Dynamically Update Signal Phase & Adaptive Timing",
    description="Informs the Adaptive Signal Engine of updated approach queue lengths, waiting times, and emergency vehicle detections. Dynamically recalculates optimal green and red phase durations via Webster's formula or triggers priority override.",
)
async def update_signal_timing(
    request: SignalUpdateRequest,
    engine: AdaptiveSignalEngine = Depends(get_signal_engine),
) -> IntersectionSignalStatus:
    """
    Dynamically updates traffic signal timing and phase based on live queue and delay telemetry.
    """
    return engine.update_intersection_signal(request)
