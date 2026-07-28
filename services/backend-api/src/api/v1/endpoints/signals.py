from typing import Any, Dict
from fastapi import APIRouter, status

from src.api.v1.schemas.common import ResponseWrapper
from src.infrastructure.external.microservice_clients import microservice_client

router = APIRouter(prefix="/signal", tags=["Adaptive Signal Gateway"])


@router.get(
    "/status",
    response_model=ResponseWrapper[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
    summary="Gateway Network Signal Status",
    description="Proxies network traffic signal statuses, phase patterns, green/red durations, and priority override flags.",
)
async def gateway_get_signal_status() -> ResponseWrapper[Dict[str, Any]]:
    """
    Gateway GET /signal/status endpoint.
    """
    res = await microservice_client.fetch_signal_status()
    return ResponseWrapper(
        success=True,
        message="Network signal status retrieved successfully.",
        data=res,
    )


@router.post(
    "/update",
    response_model=ResponseWrapper[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
    summary="Gateway Dynamic Signal Phase Update",
    description="Proxies approach telemetry updates or emergency vehicle priority overrides to the Signal Control Service.",
)
async def gateway_update_signal_timing(payload: Dict[str, Any]) -> ResponseWrapper[Dict[str, Any]]:
    """
    Gateway POST /signal/update endpoint.
    """
    res = await microservice_client.update_signal_timing(payload)
    return ResponseWrapper(
        success=True,
        message="Intersection signal timing updated successfully.",
        data=res,
    )
