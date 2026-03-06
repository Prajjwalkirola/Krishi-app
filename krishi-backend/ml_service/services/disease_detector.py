from pipelines.disease_pipeline import DiseasePipeline
from schemas.disease_schema import DiseaseResponse

class DiseaseDetector:
    def __init__(self):
        self.pipeline = DiseasePipeline()

    def detect(self, image_bytes: bytes, crop_type: str = None) -> DiseaseResponse:
        """Detect disease using the disease pipeline."""
        return self.pipeline.run_pipeline(image_bytes, crop_type)
