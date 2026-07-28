from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class DecisionCategoryEnum(str, Enum):
    SIGNAL_CONTROL = "SIGNAL_CONTROL"
    SMART_REROUTING = "SMART_REROUTING"
    ECO_ROUTING = "ECO_ROUTING"
    EMERGENCY_CORRIDOR = "EMERGENCY_CORRIDOR"
    SENSOR_FUSION = "SENSOR_FUSION"


class DecisionLogItem(BaseModel):
    """
    Human-readable decision log record for AI and algorithmic choices.
    """

    log_id: str = Field(description="Unique decision log identifier")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="ISO timestamp of decision")
    category: DecisionCategoryEnum = Field(description="System component making the decision")
    chosen_action: str = Field(description="Action executed (e.g., 'EXTEND_GREEN_PHASE', 'DIVERT_TRAFFIC')")
    reason: str = Field(description="Human-readable plain language explanation")
    input_data: Dict[str, Any] = Field(description="Structured input metrics prompting the decision")
    expected_benefit: str = Field(description="Expected quantitative or operational improvement")
    confidence: float = Field(description="Decision confidence score (0.0 to 1.0)")


class ExplainabilityLogsResponse(BaseModel):
    """
    Response payload for GET /logs/explain
    """

    total_logs_count: int
    category_filter: Optional[str] = None
    logs: List[DecisionLogItem]
