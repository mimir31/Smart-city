from fastapi import APIRouter, Depends, status

from src.api.dependencies import get_routing_engine
from src.domain.schemas import (
    RouteRecommendationRequest,
    RouteRecommendationResponse,
)
from src.services.routing_engine import EcoRoutingEngine

router = APIRouter(prefix="/route", tags=["Eco Routing Engine"])


@router.post(
    "/recommend",
    response_model=RouteRecommendationResponse,
    status_code=status.HTTP_200_OK,
    summary="Recommend Fastest, Eco, and Balanced Routes",
    description="Analyzes urban road graph using Dijkstra and A* algorithms to return ranked Fastest, Eco (minimal CO2 & fuel consumption), and Balanced routes for a target vehicle class.",
)
async def recommend_routes(
    request: RouteRecommendationRequest,
    engine: EcoRoutingEngine = Depends(get_routing_engine),
) -> RouteRecommendationResponse:
    """
    Computes and ranks route alternatives based on travel time, density, fuel consumption, and CO2 emissions.
    """
    return engine.generate_recommended_routes(request)
