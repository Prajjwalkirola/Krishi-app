"""Open-Meteo weather API - FREE. Enhanced with Prophet for trend forecasting."""
import requests
from typing import Dict, Any, Optional

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


def get_weather_forecast(lat: float, lon: float, days: int = 10, use_prophet: bool = True) -> Dict[str, Any]:
    """
    Fetch weather forecast from Open-Meteo.
    Free tier: 10,000 calls/day, no API key needed.
    """
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max",
        "forecast_days": min(days, 16),
        "timezone": "auto",
    }
    try:
        resp = requests.get(OPEN_METEO_URL, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        current = data.get("current", {})
        daily = data.get("daily", {})

        wmo_codes = {
            0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
            45: "Fog", 48: "Depositing rime fog", 51: "Light drizzle",
            61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
            71: "Slight snow", 80: "Slight rain showers", 81: "Moderate rain showers",
            95: "Thunderstorm", 96: "Thunderstorm with hail",
        }
        weather_code = current.get("weather_code", 0)
        condition = wmo_codes.get(weather_code, "Unknown")

        forecast_days = []
        if daily.get("time"):
            for i in range(min(7, len(daily["time"]))):
                forecast_days.append({
                    "date": daily["time"][i],
                    "temp_max": daily.get("temperature_2m_max", [0] * 7)[i] if i < len(daily.get("temperature_2m_max", [])) else None,
                    "temp_min": daily.get("temperature_2m_min", [0] * 7)[i] if i < len(daily.get("temperature_2m_min", [])) else None,
                    "precipitation": daily.get("precipitation_sum", [0] * 7)[i] if i < len(daily.get("precipitation_sum", [])) else 0,
                    "rain_chance": daily.get("precipitation_probability_max", [0] * 7)[i] if i < len(daily.get("precipitation_probability_max", [])) else 0,
                })

        result = {
            "temperature": current.get("temperature_2m"),
            "humidity": current.get("relative_humidity_2m"),
            "precipitation": current.get("precipitation", 0),
            "wind_speed": current.get("wind_speed_10m"),
            "condition": condition,
            "weather_code": weather_code,
            "forecast": forecast_days,
            "timezone": data.get("timezone", "auto"),
        }
        if use_prophet and forecast_days and len(forecast_days) >= 3:
            try:
                from services.prophet_weather_service import forecast_weather_trends
                temps = [(f.get("temp_max") or f.get("temp_min") or 0) for f in forecast_days[:7]]
                precips = [(f.get("precipitation") or 0) for f in forecast_days[:7]]
                dates = [(f.get("date") or "") for f in forecast_days[:7]]
                if len(temps) >= 3 and dates[0]:
                    trend = forecast_weather_trends(temps, precips, dates, forecast_days=5)
                    result["prophet_forecast"] = trend
            except Exception:
                pass
        return result
    except Exception as e:
        return {
            "temperature": 25.0,
            "humidity": 60.0,
            "precipitation": 0,
            "wind_speed": 5.0,
            "condition": "Data unavailable",
            "error": str(e),
            "forecast": [],
        }
