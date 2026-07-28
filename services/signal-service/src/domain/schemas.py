from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class SignalPhaseEnum(str, Enum):
    NORTH_SOUTH_GREEN = "NORTH_SOUTH_GREEN"
    NORTH_SOUTH_YELLOW = "NORTH_SOUTH_YELLOW"
    EAST_WEST_GREEN = "EAST_WEST_GREEN"
    EAST_WEST_YELLOW = "EAST_WEST_YELLOW"
    EMERGENCY_PRIORITY_OVERRIDE = "EMERGENCY_PRIORITY_OVERRIDE"
    ALL_RED_CLEARANCE = "ALL_RED_CLEARANCE"


class ApproachMetrics(BaseModel):
    """
    Traffic metrics for an individual approach corridor at an intersection.
    """

    approach_id: str = Field(description="'NORTH', 'SOUTH', 'EAST', or 'WEST'")
    queue_length: int = Field(description="Number of halted vehicles in queue")
    average_waiting_time: float = Field(description="Average waiting time in seconds")
    emergency_vehicles: int = Field(default=0, description="Count of approaching emergency vehicles")
    traffic_density: int = Field(description="Total vehicle count on approach corridor")


class SignalUpdateRequest(BaseModel):
    """
    Payload for POST /signal/update
    """

    intersection_id: str = Field(description="Junction identifier (e.g. 'INT_01')")
    approaches: List[ApproachMetrics] = Field(description="Metrics across approach corridors")
    force_emergency_override: bool = Field(default=False, description="Manual priority trigger for emergency vehicle")


class IntersectionSignalStatus(BaseModel):
    """
    Current adaptive signal status for an intersection.
    """

    intersection_id: str
    intersection_name: str
    current_phase: SignalPhaseEnum = Field(description="Active signal phase")
    signal_state_pattern: str = Field(description="SUMO-style phase string (e.g., 'GGggrrrrGGggrrrr')")
    green_duration_seconds: float = Field(description="Calculated green phase duration")
    red_duration_seconds: float = Field(description="Calculated red phase duration")
    yellow_duration_seconds: float = Field(default=4.0)
    cycle_length_seconds: float = Field(description="Total cycle length (Green + Yellow + Red)")
    priority_override_active: bool = Field(description="True if emergency vehicle priority override is triggered")
    total_intersection_queue: int = Field(description="Sum of queue lengths across all approaches")
    average_intersection_delay_seconds: float = Field(description="Average delay across approaches")
    congestion_reduction_percent: float = Field(default=0.0, description="Estimated delay reduction vs fixed timing")
    last_updated: datetime = Field(default_factory=datetime.utcnow)


class SignalNetworkStatusResponse(BaseModel):
    """
    Network-wide response payload for GET /signal/status
    """

    intersections_count: int
    adaptive_mode_enabled: bool = True
    active_priority_overrides: int
    intersections: List[IntersectionSignalStatus]
