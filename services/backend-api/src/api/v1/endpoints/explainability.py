from typing import Optional
from fastapi import APIRouter, Depends, Query, status

from src.api.v1.schemas.common import ResponseWrapper
from src.domain.entities.explainability import ExplainabilityLogsResponse
from src.infrastructure.logging.explainability_engine import (
    ExplainabilityEngine,
    explainability_engine,
)

router = APIRouter(prefix="", tags=["Explainability Engine"])


def get_explainability_engine() -> ExplainabilityEngine:
    return explainability_engine


@router.get(
    "/logs/explain",
    response_model=ResponseWrapper[ExplainabilityLogsResponse],
    status_code=status.HTTP_200_OK,
    summary="Get Human-Readable AI & Algorithmic Decision Logs",
    description="Returns transparent, human-readable decision logs for every traffic signal extension, emergency green wave, eco-routing choice, sensor fusion override, and capacity-bounded rerouting decision.",
)
async def get_explainable_decision_logs(
    category: Optional[str] = Query(default=None, description="Filter by category (SIGNAL_CONTROL, SMART_REROUTING, ECO_ROUTING, EMERGENCY_CORRIDOR, SENSOR_FUSION)"),
    limit: int = Query(default=50, ge=1, le=200, description="Max logs count to return"),
    engine: ExplainabilityEngine = Depends(get_explainability_engine),
) -> ResponseWrapper[ExplainabilityLogsResponse]:
    """
    Returns human-readable decision logs with structured inputs, actions, reasons, and expected benefits.
    """
    logs_response = await engine.get_explainability_logs(category_filter=category, limit=limit)
    return ResponseWrapper(
        success=True,
        message="Explainable decision logs retrieved successfully.",
        data=logs_response,
    )
