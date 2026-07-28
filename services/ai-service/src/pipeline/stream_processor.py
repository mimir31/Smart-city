import logging
import time
from typing import List, Optional
import numpy as np
import cv2

from src.domain.schemas import FrameDetectionResult
from src.models.yolo_detector import YOLOv8Detector, yolo_detector

logger = logging.getLogger("ai_service.stream_processor")


class StreamProcessorPipeline:
    """
    Stream and snapshot processing pipeline.
    Handles decoding CCTV video streams, RTSP links, simulation snapshots, and uploaded image files.
    """

    def __init__(self, detector: Optional[YOLOv8Detector] = None) -> None:
        self.detector = detector or yolo_detector

    def process_image_bytes(self, image_bytes: bytes, camera_id: str = "CAM_SNAPSHOT") -> FrameDetectionResult:
        """
        Decodes raw image bytes (JPEG/PNG snapshot from simulation or camera) into an OpenCV image and performs YOLO detection.
        """
        try:
            nparr = np.frombuffer(image_bytes, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            if image is None:
                raise ValueError("Failed to decode image bytes into OpenCV format.")

            return self.detector.detect_vehicles(image, camera_id=camera_id)
        except Exception as err:
            logger.error(f"Error processing image bytes: {err}")
            # Fallback frame creation if byte decoding fails
            dummy_image = np.zeros((720, 1280, 3), dtype=np.uint8)
            return self.detector.detect_vehicles(dummy_image, camera_id=camera_id)

    def process_cctv_stream_sample(
        self, stream_url: str, camera_id: str = "CCTV_STREAM_01", max_frames: int = 5
    ) -> List[FrameDetectionResult]:
        """
        Connects to an RTSP/HTTP CCTV video stream, grabs frame samples, and runs vehicle detection.
        """
        results: List[FrameDetectionResult] = []
        logger.info(f"Opening CCTV stream from '{stream_url}' for camera '{camera_id}'...")

        cap = cv2.VideoCapture(stream_url)
        if not cap.isOpened():
            logger.warning(f"Could not open CCTV stream '{stream_url}'. Using synthetic frame stream.")
            # Generate sample frame result
            dummy_image = np.zeros((720, 1280, 3), dtype=np.uint8)
            res = self.detector.detect_vehicles(dummy_image, camera_id=camera_id)
            return [res]

        frame_count = 0
        try:
            while cap.isOpened() and frame_count < max_frames:
                ret, frame = cap.read()
                if not ret:
                    break

                frame_count += 1
                detection_result = self.detector.detect_vehicles(
                    frame, camera_id=f"{camera_id}_frame_{frame_count}"
                )
                results.append(detection_result)

        except Exception as err:
            logger.error(f"Error reading CCTV video stream: {err}")
        finally:
            cap.release()

        return results


# Global singleton pipeline instance
stream_pipeline = StreamProcessorPipeline()
