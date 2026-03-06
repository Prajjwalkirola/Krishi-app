from pipelines.yield_pipeline import YieldPipeline
from schemas.yield_schema import YieldResponse

class YieldPredictor:
    def __init__(self):
        self.pipeline = YieldPipeline()

    def predict(self, crop_data: dict) -> YieldResponse:
        """Predict yield using the yield pipeline."""
        return self.pipeline.run_pipeline(crop_data)
