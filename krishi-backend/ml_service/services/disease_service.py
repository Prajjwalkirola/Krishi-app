from schemas.disease_schema import DiseaseResponse
from services.disease_detector import DiseaseDetector


detector = DiseaseDetector()


def detect_disease(image_bytes: bytes, crop_type: str = None) -> DiseaseResponse:
    """Service entrypoint for disease detection."""
    return detector.detect(image_bytes=image_bytes, crop_type=crop_type)
