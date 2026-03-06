from pydantic import BaseModel

class WeatherRequest(BaseModel):
    latitude: float
    longitude: float

class WeatherResponse(BaseModel):
    temperature: float
    rainfall: float
    humidity: float
    forecast_summary: str