from datetime import datetime
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class EmergencyStatusEnum(str, Enum):
    ACTIVE = "ACTIVE"
    DISPATCHED = "DISPATCHED"
    CLEARING = "CLEARING"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class GreenWaveJunction(BaseModel):
    """
    Status of an individual intersection along the rolling green wave corridor.
    """

    intersection_id: str = Field(description="Junction identifier")
    name: str = Field(description="Intersection name")
    sequence_order: int = Field(description="Step index along the corridor path")
    distance_from_vehicle_km: float = Field(description="Current distance from emergency vehicle in km")
    predicted_arrival_seconds: float = Field(description="Estimated time of arrival (ETA) at junction in seconds")
    predicted_arrival_time: datetime = Field(description="ISO timestamp of predicted arrival")
    signal_locked_green: bool = Field(description="True if green light signal is currently locked open for vehicle")
    status: str = Field(description="'LOCKED_GREEN', 'APPROACHING', 'PASSED', 'RELEASED'")


class EmergencyCorridor(BaseModel):
    """
    Active Emergency Corridor green wave state.
    """

    corridor_id: str = Field(description="Unique emergency corridor identifier")
    vehicle_id: str = Field(description="Emergency vehicle identifier (Ambulance, Fire Truck, Police)")
    vehicle_type: str = Field(default="Ambulance", description="Emergency vehicle category")
    source_node: str = Field(description="Origin intersection ID")
    destination_node: str = Field(description="Destination hospital / incident node ID")
    status: EmergencyStatusEnum = Field(default=EmergencyStatusEnum.ACTIVE)
    fastest_path_nodes: List[str] = Field(description="Ordered list of corridor junction IDs")
    total_distance_km: float = Field(description="Total corridor distance in km")
    total_eta_seconds: float = Field(description="Total estimated travel duration in seconds")
    total_eta_minutes: float = Field(description="Total estimated travel duration in minutes")
    current_vehicle_speed_kmh: float = Field(default=65.0, description="Current speed of emergency vehicle")
    green_wave_junctions: List[GreenWaveJunction] = Field(default_factory=list)
    start_time: datetime = Field(default_factory=datetime.utcnow)
    completed_time: Optional[datetime] = None


class EmergencyStartRequest(BaseModel):
    """
    Payload for POST /emergency/start
    """

    vehicle_id: str = Field(default="AMBULANCE_911", description="Emergency vehicle ID")
    vehicle_type: str = Field(default="Ambulance", description="Ambulance, Fire Truck, Police")
    source: str = Field(default="INT_01", description="Origin intersection ID")
    destination: str = Field(default="INT_04", description="Destination hospital / incident node ID")
    average_speed_kmh: float = Field(default=65.0, description="Expected average corridor speed in km/h")


class EmergencyEndRequest(BaseModel):
    """
    Payload for POST /emergency/end
    """

    corridor_id: Optional[str] = Field(default=None, description="Corridor ID to deactivate")
    vehicle_id: Optional[str] = Field(default=None, description="Vehicle ID to release")


class EmergencyActiveResponse(BaseModel):
    """
    Payload for GET /emergency/active
    """

    active_corridors_count: int
    corridors: List[EmergencyCorridor]
