from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class VehicleClass(str, Enum):
    CAR = "Car"
    TRUCK = "Truck"
    BUS = "Bus"
    MOTORCYCLE = "Motorcycle"
    EV = "EV"
    EMERGENCY_VEHICLE = "Emergency Vehicle"


class Position(BaseModel):
    x: float = Field(description="X coordinate in meters")
    y: float = Field(description="Y coordinate in meters")
    latitude: Optional[float] = Field(default=None, description="Converted latitude")
    longitude: Optional[float] = Field(default=None, description="Converted longitude")


class FusedVehicleTelemetry(BaseModel):
    """
    Fused vehicle state resulting from matching SUMO telemetry with YOLO vision detections.
    """

    vehicle_id: str = Field(description="Unique fused vehicle identifier")
    sumo_vehicle_id: Optional[str] = Field(default=None, description="Matched SUMO vehicle ID")
    yolo_detection_id: Optional[str] = Field(default=None, description="Matched YOLO detection ID")
    position: Position = Field(description="Fused spatial position")
    speed_ms: float = Field(description="Speed in meters per second")
    speed_kmh: float = Field(description="Speed in km/h")
    vehicle_class: VehicleClass = Field(description="Fused vehicle classification")
    road_edge_id: str = Field(description="Road segment / edge identifier")
    lane_id: str = Field(description="Lane identifier")
    confidence: float = Field(description="Fused sensor confidence score (0.0 to 1.0)")
    is_emergency: bool = Field(description="Emergency vehicle flag (priority siren active)")
    waiting_time_seconds: float = Field(default=0.0, description="Accumulated halted waiting time")
    last_updated: datetime = Field(default_factory=datetime.utcnow)


class RoadSegmentDensity(BaseModel):
    """
    Density and traffic flow metrics for a single road edge.
    """

    edge_id: str
    vehicle_count: int
    average_speed_kmh: float
    congestion_level: str = Field(description="'LOW', 'MEDIUM', 'HIGH', 'SEVERE'")
    has_emergency_vehicle: bool = False


class UnifiedTrafficState(BaseModel):
    """
    City-wide unified traffic state generated every 1 second by the Fusion Engine.
    """

    timestamp: datetime = Field(default_factory=datetime.utcnow)
    total_vehicles: int = Field(description="Total active fused vehicles in network")
    emergency_vehicles_count: int = Field(description="Number of emergency vehicles active")
    average_network_speed_kmh: float = Field(description="Network-wide average vehicle speed")
    network_congestion_index: float = Field(description="Congestion index score (0.0 to 100.0)")
    congestion_status: str = Field(description="'SMOOTH', 'MODERATE', 'CONGESTED', 'GRIDLOCK'")
    active_road_segments: int = Field(description="Number of monitored road edges")
    road_densities: List[RoadSegmentDensity] = Field(default_factory=list)
    vehicles: List[FusedVehicleTelemetry] = Field(default_factory=list, description="List of fused vehicle objects")
