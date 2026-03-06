from pydantic import BaseModel
from typing import List, Optional

class WeatherRequest(BaseModel):
    latitude: float
    longitude: float

class WeatherResponse(BaseModel):
    temperature: float
    humidity: float
    rainfall: float
    wind_speed: Optional[float] = None
    pressure: Optional[float] = None
    weather_condition: Optional[str] = None
    forecast_summary: Optional[str] = None
    forecast: List[dict] = []
    confidence: Optional[float] = None
