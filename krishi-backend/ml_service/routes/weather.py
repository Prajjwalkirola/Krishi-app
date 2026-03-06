from fastapi import APIRouter, Query, HTTPException
from typing import Dict, Any, Optional

from services.open_meteo_service import get_weather_forecast
from services.nominatim_service import geocode
from schemas.weather_schema import WeatherResponse
from pipelines.orchestrator import orchestrator
from core.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.get("/predict")
async def predict_weather(
    location: Optional[str] = Query(None),
    latitude: Optional[float] = Query(None),
    longitude: Optional[float] = Query(None),
) -> Dict[str, Any]:
    """
    Weather forecast via Open-Meteo (FREE, no API key).
    Pass location name (e.g. Delhi) or lat/lon.
    """
    lat, lon = latitude, longitude
    if (lat is None or lon is None) and location:
        coords = geocode(location)
        if coords:
            lat, lon = coords
    if lat is None or lon is None:
        lat, lon = 28.6139, 77.2090  # Default: Delhi
    data = get_weather_forecast(lat, lon)
    data["latitude"] = lat
    data["longitude"] = lon
    return data


@router.post("/analyze", response_model=WeatherResponse)
async def analyze_weather(weather_data: Dict[str, Any]) -> WeatherResponse:
    """
    Run weather ML pipeline on prepared weather features.
    Expected fields: temperature, humidity, rainfall, wind_speed, pressure
    """
    try:
        return orchestrator.run_weather(weather_data)
    except Exception as e:
        logger.error(f"Weather pipeline error: {e}")
        raise HTTPException(status_code=500, detail="Weather analysis failed")
