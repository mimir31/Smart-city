from datetime import datetime
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class VehicleClass(str, Enum):
    CAR = "Car"
    TRUCK = "Truck"
    BUS = "Bus"
    MOTORCYCLE = "Motorcycle"
    EV = "EV"
    EMERGENCY_VEHICLE = "Emergency Vehicle"


class BoundingBox(BaseModel):
    """
    Normalized or absolute bounding box coordinates [x_min, y_min, x_max, y_max].
    """

    x_min: float = Field(description="Minimum X coordinate (top-left)")
    y_min: float = Field(description="Minimum Y coordinate (top-left)")
    x_max: float = Field(description="Maximum X coordinate (bottom-right)")
    y_max: float = Field(description="Maximum Y coordinate (bottom-right)")
    width: float = Field(description="Box width in pixels")
    height: float = Field(description="Box height in pixels")


class VehicleDetectionItem(BaseModel):
    """
    Individual vehicle detection output.
    """

    detection_id: str = Field(description="Unique detection ID for tracking")
    vehicle_class: VehicleClass = Field(description="Class of detected vehicle")
    confidence: float = Field(description="Detection confidence score (0.0 to 1.0)")
    bounding_box: BoundingBox = Field(description="Bounding box coordinates")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="ISO 8601 Timestamp of detection")
    is_emergency: bool = Field(description="True if the vehicle is an emergency vehicle (Ambulance/Fire/Police)")


class FrameDetectionResult(BaseModel):
    """
    Structured response payload for a processed image snapshot or CCTV video frame.
    """

    camera_id: str = Field(description="Identifier for CCTV stream or simulation snapshot source")
    frame_timestamp: datetime = Field(default_factory=datetime.utcnow, description="Frame acquisition timestamp")
    total_vehicles_detected: int = Field(description="Count of vehicles detected in the frame")
    emergency_vehicles_count: int = Field(description="Count of active emergency vehicles detected")
    vehicle_counts_by_class: dict[str, int] = Field(description="Breakdown of vehicle counts by class")
    detections: List[VehicleDetectionItem] = Field(default_factory=list, description="List of individual vehicle detections")
    processing_time_ms: float = Field(description="YOLO inference execution time in milliseconds")


class StreamDetectionRequest(BaseModel):
    """
    Request model to analyze a CCTV stream URL or camera source.
    """

    camera_id: str = Field(description="Unique camera identifier")
    stream_url: str = Field(description="RTSP/HTTP video stream URL or video file path")
    sample_frames: int = Field(default=10, description="Number of frames to analyze in sample")
