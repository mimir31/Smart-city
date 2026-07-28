from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class VehicleClassEnum(str, Enum):
    PASSENGER = "passenger"
    BUS = "bus"
    TRUCK = "truck"
    MOTORCYCLE = "motorcycle"
    EMERGENCY = "emergency"


class VehicleTelemetry(BaseModel):
    """
    Real-time telemetry metric data for an individual vehicle in the SUMO simulation.
    """

    vehicle_id: str = Field(description="Unique identifier for the vehicle")
    position_x: float = Field(description="X-coordinate in meters / EPSG:3857")
    position_y: float = Field(description="Y-coordinate in meters / EPSG:3857")
    speed_ms: float = Field(description="Speed in meters per second")
    speed_kmh: float = Field(description="Speed in kilometers per hour")
    lane_id: str = Field(description="Current lane ID (e.g. edge_id_0)")
    edge_id: str = Field(description="Current road edge / segment ID")
    vehicle_class: VehicleClassEnum = Field(description="Type/class of vehicle")
    waiting_time: float = Field(description="Total accumulated waiting/halted time in seconds")
    distance_traveled: float = Field(default=0.0, description="Total distance traveled in meters")
    angle: float = Field(default=0.0, description="Heading angle in degrees (0-360)")


class LaneQueueMetrics(BaseModel):
    """
    Queue metrics for an individual lane approaching an intersection.
    """

    lane_id: str
    queue_length_vehicles: int
    queue_length_meters: float
    average_speed_ms: float
    halting_vehicles_count: int


class IntersectionTelemetry(BaseModel):
    """
    Telemetry and traffic signal state for a road network intersection / junction.
    """

    intersection_id: str = Field(description="Unique junction identifier")
    name: str = Field(description="Human-readable intersection name")
    signal_state: str = Field(description="Current signal phase string (e.g. 'GgGgrrrrGgGgrrrr')")
    total_queue_length: int = Field(description="Total count of halted vehicles across all approaches")
    average_waiting_time: float = Field(description="Average waiting time of approaching vehicles in seconds")
    incoming_lanes: List[LaneQueueMetrics] = Field(default_factory=list, description="Per-lane metrics")


class SimulationState(BaseModel):
    """
    Global summary state of the traffic simulation.
    """

    is_running: bool = Field(description="Whether the simulation loop is actively stepping")
    current_step: int = Field(description="Current simulation step index")
    simulated_time_seconds: float = Field(description="Total simulated elapsed time in seconds")
    total_active_vehicles: int = Field(description="Number of vehicles currently on the network")
    average_speed_kmh: float = Field(description="Network-wide average vehicle speed")
    total_waiting_time_seconds: float = Field(description="Sum of waiting times across all vehicles")
    total_network_queue_length: int = Field(description="Total halted vehicles across all edges")
    engine_mode: str = Field(description="Execution engine mode ('TraCI_SUMO' or 'Simulated_Telemetry_Engine')")
