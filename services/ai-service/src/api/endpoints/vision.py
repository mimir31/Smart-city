from typing import List, Optional
import numpy as np
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from src.api.dependencies import get_vision_service
from src.detector.vision_service import VisionDetectionService
from src.domain.schemas import FrameDetectionResult, StreamDetectionRequest

router = APIRouter(prefix="/vision", tags=["Computer Vision Detections"])


@router.post(
    "/detect/snapshot",
    response_model=FrameDetectionResult,
    status_code=status.HTTP_200_OK,
    summary="Perform YOLOv8 Vehicle Detection on Image / Simulation Snapshot",
    description="Accepts an uploaded image snapshot (JPEG/PNG) from a CCTV camera or SUMO simulation frame. Returns structured JSON vehicle detections with bounding boxes, confidence, class, and emergency vehicle flags.",
)
async def detect_vehicles_in_snapshot(
    file: UploadFile = File(..., description="Image snapshot file (JPEG/PNG)"),
    camera_id: str = Form(default="CAM_SNAPSHOT_01", description="Identifier for camera or simulation frame"),
    service: VisionDetectionService = Depends(get_vision_service),
) -> FrameDetectionResult:
    """
    Processes an uploaded simulation snapshot or CCTV frame image.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File provided must be a valid image format (image/jpeg, image/png).",
        )

    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded image file is empty.",
        )

    return service.analyze_simulation_snapshot(image_bytes=image_bytes, camera_id=camera_id)


@router.post(
    "/detect/stream",
    response_model=List[FrameDetectionResult],
    status_code=status.HTTP_200_OK,
    summary="Analyze Live CCTV Video Stream",
    description="Ingests an RTSP or HTTP CCTV video stream URL, samples frames, and runs YOLOv8 vehicle detection pipeline.",
)
async def detect_vehicles_in_stream(
    request: StreamDetectionRequest,
    service: VisionDetectionService = Depends(get_vision_service),
) -> List[FrameDetectionResult]:
    """
    Processes frames sampled from a CCTV video stream.
    """
    return service.analyze_cctv_stream(request)


@router.get(
    "/detect/camera/{camera_id}",
    response_model=FrameDetectionResult,
    status_code=status.HTTP_200_OK,
    summary="Get Vehicle Detection Snapshot for Camera ID",
    description="Returns immediate vehicle detection metrics and bounding boxes for the specified camera stream ID.",
)
async def get_camera_detection(
    camera_id: str,
    service: VisionDetectionService = Depends(get_vision_service),
) -> FrameDetectionResult:
    """
    Returns simulated live frame detection for requested camera ID.
    """
    dummy_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
    return service.analyze_frame_matrix(dummy_frame, camera_id=camera_id)
