from fastapi import APIRouter, Depends, status

from src.domain.schemas import RerouteRequest, RerouteResponse
from src.services.smart_rerouting_engine import (
    SmartReroutingEngine,
    smart_rerouting_engine,
)

router = APIRouter(tags=["Smart Capacity-Bounded Rerouting Engine"])


def get_rerouting_engine() -> SmartReroutingEngine:
    return smart_rerouting_engine


@router.post(
    "/reroute",
    response_model=RerouteResponse,
    status_code=status.HTTP_200_OK,
    summary="Evaluate Capacity-Bounded Smart Rerouting Request",
    description="Predicts future road density, checks road saturation capacities, enforces maximum diversion percentage limits (e.g. 30%), and returns recommended vs capacity-rejected reroutes with human-readable reasoning.",
)
async def evaluate_smart_rerouting(
    request: RerouteRequest,
    engine: SmartReroutingEngine = Depends(get_rerouting_engine),
) -> RerouteResponse:
    """
    Evaluates capacity-bounded smart rerouting requests.
    """
    return engine.evaluate_reroute_request(request)
