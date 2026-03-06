from pipelines.weather_pipeline import WeatherPipeline
from schemas.weather_schema import WeatherResponse

class WeatherPredictor:
    def __init__(self):
        self.pipeline = WeatherPipeline()

    def predict(self, weather_data: dict) -> WeatherResponse:
        """Predict weather using the weather pipeline."""
        return self.pipeline.run_pipeline(weather_data)
