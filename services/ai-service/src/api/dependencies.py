from src.detector.vision_service import VisionDetectionService, vision_service


def get_vision_service() -> VisionDetectionService:
    """
    Dependency injection provider for VisionDetectionService.
    """
    return vision_service
