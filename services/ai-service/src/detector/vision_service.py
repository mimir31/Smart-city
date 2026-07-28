import logging
from typing import List, Optional
import numpy as np

from src.domain.schemas import FrameDetectionResult, StreamDetectionRequest
from src.models.yolo_detector import YOLOv8Detector, yolo_detector
from src.pipeline.stream_processor import StreamProcessorPipeline, stream_pipeline

logger = logging.getLogger("ai_service.vision_service")


class VisionDetectionService:
    """
    Reusable Computer Vision Service orchestrating YOLOv8 detection across simulation snapshots,
    uploaded image frames, and live CCTV streams.
    """

    def __init__(
        self,
        detector: Optional[YOLOv8Detector] = None,
        pipeline: Optional[StreamProcessorPipeline] = None,
    ) -> None:
        self.detector = detector or yolo_detector
        self.pipeline = pipeline or stream_pipeline

    def initialize(self) -> None:
        """
        Initializes underlying YOLOv8 model weights and vision pipeline.
        """
        self.detector.initialize()

    def analyze_simulation_snapshot(
        self, image_bytes: bytes, camera_id: str = "SIM_SNAPSHOT_01"
    ) -> FrameDetectionResult:
        """
        Analyzes a simulation snapshot image payload.
        """
        logger.info(f"Processing simulation snapshot for camera '{camera_id}' ({len(image_bytes)} bytes)")
        return self.pipeline.process_image_bytes(image_bytes, camera_id=camera_id)

    def analyze_frame_matrix(
        self, frame: np.ndarray, camera_id: str = "CAM_FRAME"
    ) -> FrameDetectionResult:
        """
        Analyzes a raw OpenCV NumPy frame matrix.
        """
        return self.detector.detect_vehicles(frame, camera_id=camera_id)

    def analyze_cctv_stream(
        self, request: StreamDetectionRequest
    ) -> List[FrameDetectionResult]:
        """
        Analyzes frames sampled from an RTSP or HTTP CCTV video stream.
        """
        logger.info(f"Analyzing CCTV stream '{request.stream_url}' for camera '{request.camera_id}'")
        return self.pipeline.process_cctv_stream_sample(
            stream_url=request.stream_url,
            camera_id=request.camera_id,
            max_frames=request.sample_frames,
        )


# Global singleton instance
vision_service = VisionDetectionService()
