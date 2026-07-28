from typing import List
from fastapi import APIRouter, Depends, status

from src.api.v1.schemas.common import ResponseWrapper
from src.domain.entities.emergency_corridor import (
    EmergencyActiveResponse,
    EmergencyCorridor,
    EmergencyEndRequest,
    EmergencyStartRequest,
)
from src.use_cases.emergency.corridor_use_case import (
    EmergencyCorridorUseCase,
    emergency_corridor_use_case,
)

router = APIRouter(prefix="/emergency", tags=["Emergency Green Wave Corridor"])


def get_emergency_use_case() -> EmergencyCorridorUseCase:
    return emergency_corridor_use_case


@router.get(
    "/active",
    response_model=ResponseWrapper[EmergencyActiveResponse],
    status_code=status.HTTP_200_OK,
    summary="Get Active Emergency Green Wave Corridors",
    description="Returns all currently active emergency corridors, emergency vehicles, junction arrival time predictions (ETAs), and signal locks.",
)
async def get_active_emergency_corridors(
    use_case: EmergencyCorridorUseCase = Depends(get_emergency_use_case),
) -> ResponseWrapper[EmergencyActiveResponse]:
    """
    Returns active emergency green wave corridors.
    """
    active_data = await use_case.get_active_corridors()
    return ResponseWrapper(
        success=True,
        message="Active emergency corridors retrieved successfully.",
        data=active_data,
    )


@router.post(
    "/start",
    response_model=ResponseWrapper[EmergencyCorridor],
    status_code=status.HTTP_201_CREATED,
    summary="Trigger Emergency Vehicle Green Wave Corridor",
    description="Triggered when an emergency vehicle is detected. Finds the fastest corridor via Routing Engine, predicts junction ETAs, and locks traffic signals into rolling green waves.",
)
async def start_emergency_corridor(
    request: EmergencyStartRequest,
    use_case: EmergencyCorridorUseCase = Depends(get_emergency_use_case),
) -> ResponseWrapper[EmergencyCorridor]:
    """
    Finds fastest corridor, predicts arrival times, and locks traffic signals open for emergency vehicle.
    """
    corridor = await use_case.start_corridor(request)
    return ResponseWrapper(
        success=True,
        message=f"Emergency green wave corridor activated for vehicle '{request.vehicle_id}'.",
        data=corridor,
    )


@router.post(
    "/end",
    response_model=ResponseWrapper[List[EmergencyCorridor]],
    status_code=status.HTTP_200_OK,
    summary="Halt Emergency Corridor & Restore Normal Signal Timing",
    description="Deactivates an emergency corridor after vehicle arrival or passage. Releases traffic signal locks and restores normal Webster adaptive signal timing.",
)
async def end_emergency_corridor(
    request: EmergencyEndRequest,
    use_case: EmergencyCorridorUseCase = Depends(get_emergency_use_case),
) -> ResponseWrapper[List[EmergencyCorridor]]:
    """
    Releases signal locks and restores normal adaptive timing.
    """
    deactivated = await use_case.end_corridor(request)
    return ResponseWrapper(
        success=True,
        message="Emergency corridor deactivated and normal signal timing restored.",
        data=deactivated,
    )
