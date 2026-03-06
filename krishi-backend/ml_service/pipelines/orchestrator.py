from pipelines.disease_pipeline import DiseasePipeline
from pipelines.soil_pipeline import SoilPipeline
from pipelines.weather_pipeline import WeatherPipeline
from pipelines.yield_pipeline import YieldPipeline
from core.logger import get_logger
from typing import Optional

logger = get_logger(__name__)

class PipelineOrchestrator:
    """Central orchestrator for all ML pipelines"""
    
    def __init__(self):
        self.disease_pipeline = None
        self.soil_pipeline = None
        self.weather_pipeline = None
        self.yield_pipeline = None
        self.initialize_pipelines()
    
    def initialize_pipelines(self):
        """Initialize all pipelines"""
        try:
            logger.info("Initializing ML pipelines...")
            self.disease_pipeline = DiseasePipeline()
            self.soil_pipeline = SoilPipeline()
            self.weather_pipeline = WeatherPipeline()
            self.yield_pipeline = YieldPipeline()
            logger.info("All pipelines initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing pipelines: {e}")
    
    def get_disease_pipeline(self):
        return self.disease_pipeline
    
    def get_soil_pipeline(self):
        return self.soil_pipeline
    
    def get_weather_pipeline(self):
        return self.weather_pipeline
    
    def get_yield_pipeline(self):
        return self.yield_pipeline
    
    def health_check(self):
        """Check health of all pipelines"""
        return {
            'disease': self.disease_pipeline is not None,
            'soil': self.soil_pipeline is not None,
            'weather': self.weather_pipeline is not None,
            'yield': self.yield_pipeline is not None
        }

    def model_status(self):
        """Detailed model loading status for observability."""
        disease = self.disease_pipeline
        soil = self.soil_pipeline
        weather = self.weather_pipeline
        yld = self.yield_pipeline
        return {
            "disease": {
                "pipeline_ready": disease is not None,
                "model_loaded": bool(disease and disease.model is not None),
                "model_type": getattr(disease, "model_type", None),
            },
            "soil": {
                "pipeline_ready": soil is not None,
                "model_loaded": bool(soil and soil.model is not None),
                "model_path": getattr(soil, "model_path", None),
                "scaler_loaded": bool(soil and getattr(soil, "scaler", None) is not None),
            },
            "weather": {
                "pipeline_ready": weather is not None,
                "model_loaded": bool(weather and weather.model is not None),
                "model_path": getattr(weather, "model_path", None),
                "scaler_loaded": bool(weather and getattr(weather, "scaler", None) is not None),
            },
            "yield": {
                "pipeline_ready": yld is not None,
                "model_loaded": bool(yld and yld.model is not None),
                "model_path": getattr(yld, "model_path", None),
                "scaler_loaded": bool(yld and getattr(yld, "scaler", None) is not None),
            },
        }

    def run_weather(self, weather_data: dict):
        if not self.weather_pipeline:
            raise RuntimeError("Weather pipeline is not initialized")
        return self.weather_pipeline.run_pipeline(weather_data)

    def run_soil(self, soil_data: dict):
        if not self.soil_pipeline:
            raise RuntimeError("Soil pipeline is not initialized")
        return self.soil_pipeline.run_pipeline(soil_data)

    def run_yield(self, yield_data: dict):
        if not self.yield_pipeline:
            raise RuntimeError("Yield pipeline is not initialized")
        return self.yield_pipeline.run_pipeline(yield_data)

    def run_disease(self, image_bytes: bytes, crop_type: Optional[str] = None):
        if not self.disease_pipeline:
            raise RuntimeError("Disease pipeline is not initialized")
        return self.disease_pipeline.run_pipeline(image_bytes, crop_type)

    def run_workflow(
        self,
        weather_data: dict,
        soil_data: dict,
        yield_data: dict,
        disease_image_bytes: Optional[bytes] = None,
        crop_type: Optional[str] = None,
    ):
        """Run integrated multi-model workflow in one call."""
        weather = self.run_weather(weather_data)
        soil = self.run_soil(soil_data)
        yield_prediction = self.run_yield(yield_data)
        disease = None
        if disease_image_bytes:
            disease = self.run_disease(disease_image_bytes, crop_type)
        return {
            "weather": weather,
            "soil": soil,
            "yield_prediction": yield_prediction,
            "disease": disease,
        }

# Global instance
orchestrator = PipelineOrchestrator()
