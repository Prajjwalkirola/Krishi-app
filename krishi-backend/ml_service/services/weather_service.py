import requests
from schemas.weather_schema import WeatherRequest, WeatherResponse
from core.config import Config

def predict_weather(req: WeatherRequest) -> WeatherResponse:
    # External API (real-world)
    api_key = Config.OPENWEATHER_API_KEY
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={req.latitude}&lon={req.longitude}&appid={api_key}&units=metric"
    data = requests.get(url).json()

    return WeatherResponse(
        temperature=data["main"]["temp"],
        rainfall=data.get("rain", {}).get("1h", 0.0),
        humidity=data["main"]["humidity"],
        wind_speed=data.get("wind", {}).get("speed"),
        pressure=data["main"].get("pressure"),
        weather_condition=data["weather"][0]["main"],
        forecast_summary=data["weather"][0]["description"]
    )
