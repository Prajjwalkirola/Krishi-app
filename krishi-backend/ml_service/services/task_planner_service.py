from datetime import date, timedelta
from typing import Any, Dict, List, Optional, Tuple

from core.logger import get_logger
from pipelines.orchestrator import orchestrator
from schemas.task_plan_schema import TaskPlanRequest, TaskPlanResponse, TaskRecommendation
from services.nominatim_service import geocode
from services.open_meteo_service import get_weather_forecast

logger = get_logger(__name__)


CROP_DURATION_DAYS = {
    "rice": 115,
    "wheat": 120,
    "maize": 100,
    "corn": 100,
    "cotton": 160,
    "sugarcane": 300,
    "soybean": 110,
    "mustard": 125,
}


def build_task_plan(request: TaskPlanRequest) -> TaskPlanResponse:
    crop_type = (request.crop_type or "rice").strip().lower()
    sowing_date = request.sowing_date
    today = date.today()
    days_after_sowing = max(0, (today - sowing_date).days)
    crop_stage = _resolve_crop_stage(days_after_sowing)

    lat, lon = _resolve_coordinates(request)
    weather_raw = request.weather_data or {}
    if not weather_raw and lat is not None and lon is not None:
        weather_raw = get_weather_forecast(lat, lon, days=10, use_prophet=False)

    weather = _normalize_weather(weather_raw)
    soil_features = _build_soil_features(request.soil_data or {}, weather)
    soil_result = _safe_soil_prediction(soil_features)
    weather_result = _safe_weather_prediction(weather)
    yield_result = _safe_yield_prediction(crop_type, weather, soil_features)

    tasks = _generate_tasks(
        crop_type=crop_type,
        sowing_date=sowing_date,
        today=today,
        crop_stage=crop_stage,
        weather=weather,
        soil_result=soil_result,
        yield_result=yield_result,
    )

    summary = {
        "days_after_sowing": days_after_sowing,
        "fertility_class": soil_result.get("fertility_class", "Medium"),
        "soil_health_score": soil_result.get("soil_health_score", 70.0),
        "weather_condition": weather_result.get("weather_condition", weather.get("condition", "Unknown")),
        "rain_risk": _rain_risk(weather),
        "predicted_yield": yield_result.get("predicted_yield"),
        "yield_unit": yield_result.get("yield_unit", "tons/hectare"),
    }

    return TaskPlanResponse(
        crop_type=crop_type,
        sowing_date=sowing_date,
        crop_stage=crop_stage,
        summary=summary,
        tasks=tasks,
    )


def _resolve_coordinates(request: TaskPlanRequest) -> Tuple[Optional[float], Optional[float]]:
    lat = request.latitude
    lon = request.longitude
    if lat is not None and lon is not None:
        return lat, lon
    if request.location:
        coords = geocode(request.location)
        if coords:
            return coords
    return None, None


def _normalize_weather(raw: Dict[str, Any]) -> Dict[str, Any]:
    forecast = raw.get("forecast") if isinstance(raw.get("forecast"), list) else []
    return {
        "temperature": _as_float(raw.get("temperature"), 28.0),
        "humidity": _as_float(raw.get("humidity"), 60.0),
        "rainfall": _as_float(raw.get("rainfall", raw.get("precipitation")), 0.0),
        "wind_speed": _as_float(raw.get("wind_speed"), 6.0),
        "pressure": _as_float(raw.get("pressure"), 1012.0),
        "condition": str(raw.get("condition", raw.get("weather_condition", "Unknown"))),
        "forecast": forecast,
    }


def _build_soil_features(soil_data: Dict[str, Any], weather: Dict[str, Any]) -> Dict[str, float]:
    return {
        "N": _as_float(soil_data.get("N", soil_data.get("nitrogen")), 40.0),
        "P": _as_float(soil_data.get("P", soil_data.get("phosphorus")), 30.0),
        "K": _as_float(soil_data.get("K", soil_data.get("potassium")), 35.0),
        "pH": _as_float(soil_data.get("pH", soil_data.get("ph")), 6.8),
        "temperature": _as_float(soil_data.get("temperature"), weather["temperature"]),
        "humidity": _as_float(soil_data.get("humidity"), weather["humidity"]),
        "rainfall": _as_float(soil_data.get("rainfall"), weather["rainfall"]),
    }


def _safe_soil_prediction(soil_features: Dict[str, float]) -> Dict[str, Any]:
    try:
        result = orchestrator.run_soil(soil_features)
        return result.model_dump() if hasattr(result, "model_dump") else dict(result)
    except Exception as exc:
        logger.warning(f"Soil prediction unavailable for task planning: {exc}")
        return {
            "fertility_class": "Medium",
            "soil_health_score": 70.0,
            "recommendations": [],
            "confidence": 0.0,
        }


def _safe_weather_prediction(weather: Dict[str, Any]) -> Dict[str, Any]:
    payload = {
        "temperature": weather["temperature"],
        "humidity": weather["humidity"],
        "rainfall": weather["rainfall"],
        "wind_speed": weather["wind_speed"],
        "pressure": weather["pressure"],
    }
    try:
        result = orchestrator.run_weather(payload)
        return result.model_dump() if hasattr(result, "model_dump") else dict(result)
    except Exception as exc:
        logger.warning(f"Weather prediction unavailable for task planning: {exc}")
        return {
            "weather_condition": weather.get("condition", "Unknown"),
            "confidence": 0.0,
        }


def _safe_yield_prediction(crop_type: str, weather: Dict[str, Any], soil: Dict[str, float]) -> Dict[str, Any]:
    payload = {
        "crop_type": crop_type,
        "temperature": weather["temperature"],
        "humidity": weather["humidity"],
        "rainfall": weather["rainfall"],
        "soil_N": soil["N"],
        "soil_P": soil["P"],
        "soil_K": soil["K"],
        "soil_pH": soil["pH"],
    }
    try:
        result = orchestrator.run_yield(payload)
        return result.model_dump() if hasattr(result, "model_dump") else dict(result)
    except Exception as exc:
        logger.warning(f"Yield prediction unavailable for task planning: {exc}")
        return {
            "predicted_yield": None,
            "yield_unit": "tons/hectare",
            "confidence": 0.0,
        }


def _generate_tasks(
    crop_type: str,
    sowing_date: date,
    today: date,
    crop_stage: str,
    weather: Dict[str, Any],
    soil_result: Dict[str, Any],
    yield_result: Dict[str, Any],
) -> List[TaskRecommendation]:
    tasks: List[TaskRecommendation] = []
    rain_chance_peak = _forecast_peak_rain_chance(weather.get("forecast", []))
    fertility_class = str(soil_result.get("fertility_class", "Medium")).lower()

    irrigation_gap = _irrigation_gap_days(crop_stage, weather["temperature"], weather["humidity"], rain_chance_peak)
    tasks.append(
        TaskRecommendation(
            task_type="IRRIGATION",
            title="Irrigate Crop",
            description=f"Apply light irrigation in {irrigation_gap} day(s). Avoid overwatering if rain is expected.",
            due_date=today + timedelta(days=irrigation_gap),
            priority="HIGH" if irrigation_gap <= 2 else "MEDIUM",
            reason=f"Stage={crop_stage}, forecast rain chance={rain_chance_peak:.0f}%",
            stage=crop_stage,
        )
    )

    fertilizer_days = _fertilizer_gap_days(crop_stage, fertility_class)
    tasks.append(
        TaskRecommendation(
            task_type="FERTILIZER",
            title="Apply Fertilizer",
            description=_fertilizer_description(crop_stage, fertility_class),
            due_date=today + timedelta(days=fertilizer_days),
            priority="HIGH" if fertility_class == "low" else "MEDIUM",
            reason=f"Soil fertility={fertility_class.capitalize()}",
            stage=crop_stage,
        )
    )

    pesticide_days = _pesticide_gap_days(weather["humidity"], rain_chance_peak, weather["condition"])
    tasks.append(
        TaskRecommendation(
            task_type="PESTICIDE",
            title="Pest and Disease Check",
            description="Scout 20 random plants. Spray only if pest threshold is reached.",
            due_date=today + timedelta(days=pesticide_days),
            priority="HIGH" if pesticide_days <= 2 else "MEDIUM",
            reason=f"Humidity={weather['humidity']:.1f}%, rain chance={rain_chance_peak:.0f}%",
            stage=crop_stage,
        )
    )

    harvest_due = _harvest_due_date(crop_type, sowing_date)
    days_to_harvest = (harvest_due - today).days
    yield_text = yield_result.get("predicted_yield")
    yield_note = (
        f" Predicted yield: {yield_text:.2f} {yield_result.get('yield_unit', 'tons/hectare')}."
        if isinstance(yield_text, (int, float))
        else ""
    )
    tasks.append(
        TaskRecommendation(
            task_type="HARVEST",
            title="Plan Harvest",
            description="Prepare labor, storage, and transport before maturity." + yield_note,
            due_date=harvest_due,
            priority="HIGH" if days_to_harvest <= 14 else "MEDIUM",
            reason=f"Estimated crop duration for {crop_type} is {(harvest_due - sowing_date).days} days",
            stage="harvest_window" if days_to_harvest <= 21 else crop_stage,
        )
    )

    return sorted(tasks, key=lambda task: task.due_date)


def _resolve_crop_stage(days_after_sowing: int) -> str:
    if days_after_sowing < 15:
        return "establishment"
    if days_after_sowing < 45:
        return "vegetative"
    if days_after_sowing < 80:
        return "flowering"
    if days_after_sowing < 110:
        return "maturity"
    return "harvest_ready"


def _irrigation_gap_days(stage: str, temperature: float, humidity: float, rain_chance_peak: float) -> int:
    base_gap = {
        "establishment": 3,
        "vegetative": 5,
        "flowering": 4,
        "maturity": 7,
        "harvest_ready": 9,
    }.get(stage, 5)

    if rain_chance_peak >= 70:
        base_gap += 2
    elif rain_chance_peak <= 20 and temperature >= 34 and humidity <= 45:
        base_gap -= 2
    elif temperature >= 36:
        base_gap -= 1

    return max(1, min(10, base_gap))


def _fertilizer_gap_days(stage: str, fertility_class: str) -> int:
    base_days = {
        "establishment": 8,
        "vegetative": 3,
        "flowering": 5,
        "maturity": 10,
        "harvest_ready": 14,
    }.get(stage, 5)

    if fertility_class == "low":
        base_days = max(1, base_days - 2)
    elif fertility_class == "high":
        base_days += 2

    return base_days


def _fertilizer_description(stage: str, fertility_class: str) -> str:
    if stage in {"establishment", "vegetative"}:
        stage_tip = "Use split NPK dose and irrigate lightly after application."
    elif stage == "flowering":
        stage_tip = "Use potassium-rich top dressing and avoid excess nitrogen."
    else:
        stage_tip = "Use only corrective micronutrients if deficiency symptoms appear."

    if fertility_class == "low":
        soil_tip = "Low fertility detected, prioritize compost and balanced NPK."
    elif fertility_class == "high":
        soil_tip = "Soil fertility is already good; avoid over-fertilization."
    else:
        soil_tip = "Maintain balanced nutrient application based on crop stage."

    return f"{stage_tip} {soil_tip}"


def _pesticide_gap_days(humidity: float, rain_chance_peak: float, condition: str) -> int:
    condition_text = (condition or "").lower()
    if humidity >= 80 or rain_chance_peak >= 70 or "rain" in condition_text:
        return 2
    if humidity >= 65 or rain_chance_peak >= 50 or "cloud" in condition_text:
        return 4
    return 7


def _harvest_due_date(crop_type: str, sowing_date: date) -> date:
    duration = CROP_DURATION_DAYS.get(crop_type, 110)
    return sowing_date + timedelta(days=duration)


def _rain_risk(weather: Dict[str, Any]) -> str:
    peak = _forecast_peak_rain_chance(weather.get("forecast", []))
    if peak >= 70:
        return "high"
    if peak >= 40:
        return "moderate"
    return "low"


def _forecast_peak_rain_chance(forecast: List[Dict[str, Any]]) -> float:
    peak = 0.0
    for day in forecast[:7]:
        peak = max(peak, _as_float(day.get("rain_chance"), 0.0))
    return peak


def _as_float(value: Any, fallback: float) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return fallback
        try:
            return float(text)
        except ValueError:
            return fallback
    return fallback
