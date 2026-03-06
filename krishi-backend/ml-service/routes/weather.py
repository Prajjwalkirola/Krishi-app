from fastapi import APIRouter
from schemas.weather import WeatherRequest, WeatherResponse
from services.weather_service import predict_weather

router = APIRouter()

@router.post("/predict", response_model=WeatherResponse)
def weather_prediction(req: WeatherRequest):
    return predict_weather(req)