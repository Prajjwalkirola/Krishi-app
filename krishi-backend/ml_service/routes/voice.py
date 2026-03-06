from __future__ import annotations

import re
from datetime import date, timedelta
from statistics import mean
from typing import Any, Dict, List, Optional, Tuple

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from core.logger import get_logger
from pipelines.orchestrator import orchestrator
from schemas.task_plan_schema import TaskPlanRequest
from services.agmarknet_service import get_commodity_prices
from services.nlp_service import nlp_engine
from services.nominatim_service import geocode
from services.open_meteo_service import get_weather_forecast
from services.openrouter_service import chat as openrouter_chat
from services.task_planner_service import build_task_plan

router = APIRouter()
logger = get_logger(__name__)

INTENT_TO_QUERY_TYPE = {
    "weather": "WEATHER",
    "disease": "DISEASE",
    "market": "MARKET",
    "soil": "SOIL",
    "crop": "CROP",
    "yield": "YIELD",
    "task": "TASK",
    "general": "GENERAL",
}

CROP_ALIASES: Dict[str, List[str]] = {
    "rice": ["rice", "paddy", "dhan", "dhaan", "chawal"],
    "wheat": ["wheat", "gehun", "gehu"],
    "maize": ["maize", "corn", "makka", "makai"],
    "cotton": ["cotton", "kapas"],
    "soybean": ["soybean", "soya", "soyabean"],
    "mustard": ["mustard", "sarson"],
    "sugarcane": ["sugarcane", "ganna"],
    "chickpea": ["chickpea", "chana"],
    "pigeonpea": ["pigeonpea", "arhar", "tur"],
    "millet": ["millet", "bajra", "jowar", "ragi"],
}

SEASON_CROPS = {
    "kharif": ["rice", "maize", "soybean", "cotton", "millet"],
    "rabi": ["wheat", "mustard", "chickpea", "maize"],
    "zaid": ["maize", "millet", "pigeonpea", "rice"],
}

LOCATION_STOPWORDS = {
    "aaj", "kal", "agle", "agla", "din", "ka", "ki", "ke", "mein", "me",
    "mausam", "forecast", "weather", "rate", "bhav", "mandi", "crop",
    "fasal", "kaunsi", "ugani", "chahiye", "batao", "kya", "chal", "raha",
    "hai", "for", "next", "days", "day", "temperature", "rain", "barish",
}

INTENT_HINTS = {"weather", "market", "crop", "disease", "soil", "yield", "task"}
TRANSLITERATED_LANGUAGE_HINTS: Dict[str, set[str]] = {
    "hi": {"kisan", "fasal", "mausam", "mitti", "sinchai", "kheti", "mandi", "bhav"},
    "pa": {"sat", "sri", "akal", "tusi", "punjab", "chahida", "kinna", "kheti"},
    "gu": {"kem", "cho", "khedut", "havaaman", "mara", "chhe", "nathi", "pak"},
    "bn": {"amar", "tomar", "foshol", "abohawa", "bajar", "dhaner", "kibhabe"},
    "mr": {"majha", "sheti", "havaman", "pik", "bajar", "kay", "kasa", "ahe"},
}
ENGLISH_DETECTION_HINTS = {
    "hello",
    "weather",
    "market",
    "price",
    "disease",
    "yield",
    "soil",
    "crop",
    "advice",
    "today",
    "tomorrow",
    "please",
    "help",
}


class VoiceQueryRequest(BaseModel):
    text: str
    language: str = "auto"
    farmer_context: Optional[dict] = None


class VoiceQueryResponse(BaseModel):
    response: str
    confidence: float
    query_type: str


class FarmerQueryRequest(BaseModel):
    query: Optional[str] = None
    text: Optional[str] = None
    language: str = "auto"
    caller_number: Optional[str] = None
    farmer_context: Optional[dict] = None


@router.post("/process-query", response_model=VoiceQueryResponse)
async def process_voice_query(request: VoiceQueryRequest):
    """Process voice query and return AI response."""
    try:
        analysis = nlp_engine.analyze(request.text, request.farmer_context)
        resolved_language = _resolve_query_language(
            request.text,
            request.language,
            analysis.get("language"),
        )
        intent = analysis.get("intent", "general")
        query_type = INTENT_TO_QUERY_TYPE.get(intent, "GENERAL")
        confidence = float(analysis.get("confidence", 0.55))
        entities = analysis.get("entities", {})

        response = _build_voice_response(
            text=request.text,
            intent=intent,
            entities=entities,
            language=resolved_language,
            farmer_context=request.farmer_context or {},
        )

        return VoiceQueryResponse(
            response=response,
            confidence=confidence,
            query_type=query_type,
        )
    except Exception as exc:
        logger.error(f"Voice query error: {exc}")
        raise HTTPException(status_code=500, detail=str(exc))


async def execute_farmer_query(request: FarmerQueryRequest) -> Dict[str, str]:
    """
    Process farmer query for GSM call gateway.
    Returns a simple contract:
      { "response_text": "<hindi advice>" }
    """
    text = (request.query or request.text or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="query or text is required")

    farmer_context = request.farmer_context or {}
    analysis = nlp_engine.analyze(text, farmer_context)
    resolved_language = _resolve_query_language(
        text,
        request.language,
        analysis.get("language"),
    )
    if (request.language or "").strip().lower() in {"", "auto"}:
        context_lang = _normalize_language_tag(farmer_context.get("detected_language"))
        if context_lang not in {"", "auto"}:
            resolved_language = context_lang
    intent = str(analysis.get("intent", "general")).strip().lower() or "general"
    confidence = float(analysis.get("confidence", 0.0))
    intent_hint = _normalize_intent_hint(farmer_context.get("intent_hint"))
    if intent_hint and (intent == "general" or confidence < 0.6):
        intent = intent_hint
    entities = analysis.get("entities", {})

    response = _build_voice_response(
        text=text,
        intent=intent,
        entities=entities,
        language=resolved_language,
        farmer_context=farmer_context,
    )
    return {"response_text": response}


@router.post("/farmer-query")
async def farmer_query(request: FarmerQueryRequest):
    return await execute_farmer_query(request)


@router.post("/translate")
async def translate_text(text: str, source_lang: str = "en", target_lang: str = "hi"):
    """Translate text between languages (placeholder implementation)."""
    return {"translated_text": text, "source": source_lang, "target": target_lang}


def _resolve_query_language(text: str, requested: Optional[str], analyzed: Optional[str]) -> str:
    req = _normalize_language_tag(requested)
    if req not in {"", "auto"}:
        return req
    script_lang = _detect_script_language(text)
    if script_lang:
        return script_lang
    analyzed_lang = _normalize_language_tag(analyzed)
    if analyzed_lang not in {"", "auto"}:
        return analyzed_lang
    return "hi"


def _normalize_language_tag(value: Optional[str]) -> str:
    token = (value or "").strip().lower()
    if not token:
        return ""
    token = token.replace("_", "-")
    if "-" in token:
        token = token.split("-", 1)[0]
    aliases = {
        "hindi": "hi",
        "hinglish": "hi",
        "english": "en",
        "bangla": "bn",
        "bengali": "bn",
        "marathi": "mr",
        "gujarati": "gu",
        "punjabi": "pa",
        "tamil": "ta",
        "telugu": "te",
        "kannada": "kn",
        "malayalam": "ml",
    }
    return aliases.get(token, token)


def _normalize_intent_hint(value: Any) -> Optional[str]:
    token = str(value or "").strip().lower()
    if token in INTENT_HINTS:
        return token
    return None


def _detect_script_language(text: str) -> Optional[str]:
    if not text:
        return None
    if any("\u0900" <= ch <= "\u097F" for ch in text):
        return "hi"
    if any("\u0980" <= ch <= "\u09FF" for ch in text):
        return "bn"
    if any("\u0A80" <= ch <= "\u0AFF" for ch in text):
        return "gu"
    if any("\u0A00" <= ch <= "\u0A7F" for ch in text):
        return "pa"
    if any("\u0B80" <= ch <= "\u0BFF" for ch in text):
        return "ta"
    if any("\u0C00" <= ch <= "\u0C7F" for ch in text):
        return "te"
    if any("\u0C80" <= ch <= "\u0CFF" for ch in text):
        return "kn"
    if any("\u0D00" <= ch <= "\u0D7F" for ch in text):
        return "ml"
    transliterated = _detect_transliterated_language(text)
    if transliterated:
        return transliterated
    latin_chars = sum(ch.isalpha() and ch.isascii() for ch in text)
    if latin_chars >= max(4, len(text) // 3):
        tokens = set(re.findall(r"[a-zA-Z']+", (text or "").lower()))
        if len(tokens & ENGLISH_DETECTION_HINTS) >= 2:
            return "en"
        # Romanized local-language speech should remain Hindi by default.
        return "hi"
    return None


def _detect_transliterated_language(text: str) -> Optional[str]:
    tokens = set(re.findall(r"[a-zA-Z']+", (text or "").lower()))
    if len(tokens) < 2:
        return None
    scores: Dict[str, int] = {}
    for lang, hints in TRANSLITERATED_LANGUAGE_HINTS.items():
        score = len(tokens & hints)
        if score > 0:
            scores[lang] = score
    if not scores:
        return None
    top_lang = max(scores, key=scores.get)
    top_score = scores[top_lang]
    second = sorted(scores.values(), reverse=True)[1] if len(scores) > 1 else 0
    if top_score >= 2 and (top_score - second) >= 1:
        return top_lang
    return None


def _build_voice_response(
    text: str,
    intent: str,
    entities: Dict,
    language: str,
    farmer_context: Dict,
) -> str:
    lang_code = _normalize_language_tag(language) or "hi"
    hi = lang_code == "hi"
    response: Optional[str] = None

    if intent == "weather":
        response = _weather_response(text, entities, farmer_context, hi)
    elif intent == "market":
        response = _market_response(text, entities, farmer_context, hi)
    elif intent == "crop":
        response = _crop_recommendation_response(text, entities, farmer_context, hi)
    elif intent == "yield":
        response = _yield_response(text, entities, farmer_context, hi)
    elif intent == "task":
        response = _task_plan_response(text, entities, farmer_context, hi)
    elif intent == "soil":
        response = _soil_response(farmer_context, hi)
    elif intent == "disease":
        if hi:
            response = (
                "Patton par daag ya sukha-pan dikhe to prabhavit hissa hata kar copper ya "
                "mancozeb based spray label ke hisab se karein. Agar photo bhejenge to main rog pehchan aur sahi dose de sakta hoon."
            )
        else:
            response = (
                "If you see leaf spots or blight, remove infected parts and spray a label-approved copper or mancozeb fungicide. "
                "Share a crop photo for accurate diagnosis and dose."
            )
    else:
        if _should_ask_clarification(text, entities):
            response = _clarification_prompt(lang_code)
        else:
            context = {
                "channel": "voice",
                "language": lang_code,
                "entities": entities,
                "farmer_context": farmer_context,
            }
            prompt = _build_general_openrouter_prompt(text, lang_code)
            reply = openrouter_chat(prompt, context)
            if reply and isinstance(reply, str):
                cleaned = reply.strip()
                if hi and "i'm your farming assistant" in cleaned.lower():
                    response = "Main aapki krishi sahayata ke liye taiyar hoon. Kripya fasal, mausam ya mandi ka sawal spasht batayein."
                else:
                    response = cleaned

    if not response:
        if hi:
            response = "Aapka sawal samajh gaya. Kripya fasal, location ya samasya ka thoda aur detail dein."
        else:
            response = "I understand your query. Please share more crop, location, or issue details for precise advice."

    return _translate_if_needed(response, lang_code)


def _translate_if_needed(text: str, lang_code: str) -> str:
    if lang_code in {"", "auto", "hi", "en"}:
        return text
    prompt = (
        f"Translate this farming response to {lang_code}. "
        "Return only translated text. Do not mix languages. Keep it short and clear for a voice call.\n\n"
        f"{text}"
    )
    translated = openrouter_chat(prompt, {"channel": "voice_translate", "language": lang_code})
    if isinstance(translated, str) and translated.strip():
        first = translated.strip()
        if _looks_like_target_language(first, lang_code):
            return first
        retry_prompt = (
            f"Rewrite ONLY in {lang_code} language script. "
            "Do not include English or Hindi words unless they are proper nouns.\n\n"
            f"{first}"
        )
        retried = openrouter_chat(retry_prompt, {"channel": "voice_translate_retry", "language": lang_code})
        if isinstance(retried, str) and retried.strip() and _looks_like_target_language(retried, lang_code):
            return retried.strip()
        logger.warning("Translation output did not match target language '%s'. Keeping original response.", lang_code)
        return text
    return text


def _looks_like_target_language(text: str, lang_code: str) -> bool:
    lang = _normalize_language_tag(lang_code)
    if lang in {"", "auto", "en"}:
        return True
    script_ranges = {
        "hi": ("\u0900", "\u097F"),
        "bn": ("\u0980", "\u09FF"),
        "gu": ("\u0A80", "\u0AFF"),
        "pa": ("\u0A00", "\u0A7F"),
        "ta": ("\u0B80", "\u0BFF"),
        "te": ("\u0C00", "\u0C7F"),
        "kn": ("\u0C80", "\u0CFF"),
        "ml": ("\u0D00", "\u0D7F"),
    }
    bounds = script_ranges.get(lang)
    if not bounds:
        return True
    lo, hi = bounds
    letters = [ch for ch in text if ch.isalpha()]
    if not letters:
        return False
    in_script = sum(1 for ch in letters if lo <= ch <= hi)
    return (in_script / len(letters)) >= 0.6


def _should_ask_clarification(text: str, entities: Dict[str, Any]) -> bool:
    cleaned = (text or "").strip().lower()
    if len(cleaned) < 8:
        return True
    tokens = re.findall(r"[a-zA-Z\u0900-\u097F]{2,}", cleaned)
    if len(tokens) <= 2:
        return True
    if any(word in cleaned for word in {"hello", "namaste", "sat sri", "kem cho"}):
        return True
    if entities:
        return False
    generic = {"help", "madad", "batao", "bolo", "info", "information", "poochna", "puchna"}
    return bool(set(tokens) & generic)


def _clarification_prompt(lang_code: str) -> str:
    lang = _normalize_language_tag(lang_code)
    if lang == "en":
        return "Please tell crop name, location, and issue in one line so I can give accurate advice."
    return "Kripya ek line me fasal ka naam, gaon/shehar aur samasya batayen, tab main sahi salah dunga."


def _build_general_openrouter_prompt(text: str, lang_code: str) -> str:
    lang = _normalize_language_tag(lang_code) or "hi"
    return (
        "You are an agriculture advisor for Indian farmers. "
        f"Reply strictly in {lang} language. "
        "Give only practical, verifiable guidance. "
        "If details are missing, ask one short clarifying question instead of guessing.\n\n"
        f"Farmer query: {text}"
    )


def _weather_response(text: str, entities: Dict[str, Any], farmer_context: Dict[str, Any], hi: bool) -> str:
    days = _extract_forecast_days(text)
    location, lat, lon = _resolve_location(text, entities, farmer_context)
    if lat is None or lon is None:
        if hi:
            return "Mausam aur forecast dene ke liye apna gaon ya shehar ka naam batayen, jaise Jaipur ya Nagpur."
        return "Please share your village or city name so I can fetch weather and forecast."

    weather_data = get_weather_forecast(lat, lon, days=max(3, days), use_prophet=True)
    temp = _as_float(weather_data.get("temperature"), 0.0)
    humidity = _as_float(weather_data.get("humidity"), 0.0)
    condition = str(weather_data.get("condition", "Unknown"))
    forecast = weather_data.get("forecast") if isinstance(weather_data.get("forecast"), list) else []

    peak_rain = 0.0
    high_temp = temp
    low_temp = temp
    for day in forecast[:days]:
        peak_rain = max(peak_rain, _as_float(day.get("rain_chance"), 0.0))
        high_temp = max(high_temp, _as_float(day.get("temp_max"), temp))
        low_temp = min(low_temp, _as_float(day.get("temp_min"), temp))

    if hi:
        loc_text = f"{location} mein " if location else ""
        return (
            f"{loc_text}abhi tapman lagbhag {temp:.0f}C, nami {humidity:.0f}% aur mausam {condition} hai. "
            f"Agle {days} din me barish ka max chance {peak_rain:.0f}% rahega, tapman {low_temp:.0f}-{high_temp:.0f}C reh sakta hai."
        )
    loc_text = f"in {location} " if location else ""
    return (
        f"Currently {loc_text}temperature is around {temp:.0f}C, humidity {humidity:.0f}% and condition is {condition}. "
        f"For the next {days} days, peak rain chance is {peak_rain:.0f}% with {low_temp:.0f}-{high_temp:.0f}C range."
    )


def _market_response(text: str, entities: Dict[str, Any], farmer_context: Dict[str, Any], hi: bool) -> str:
    crop = _extract_crop(text, entities, farmer_context)
    location, _, _ = _resolve_location(text, entities, farmer_context, geocode_if_needed=False)
    market_data = get_commodity_prices(commodity=crop)
    records = _normalize_market_records(market_data.get("prices"))
    if not records:
        if hi:
            return "Mandi data abhi uplabdh nahi hai. Kripya thodi der baad dobara koshish karein."
        return "Market data is currently unavailable. Please try again shortly."

    filtered = records
    if location:
        loc = location.lower()
        near = [
            item
            for item in records
            if loc in item["market"].lower() or loc in item["district"].lower() or loc in item["state"].lower()
        ]
        if near:
            filtered = near

    modal_values = [item["modal_price"] for item in filtered if item["modal_price"] > 0]
    min_values = [item["min_price"] for item in filtered if item["min_price"] > 0]
    max_values = [item["max_price"] for item in filtered if item["max_price"] > 0]
    if not modal_values:
        if hi:
            return "Mandi bhav mil gaya, lekin rate adhura hai. Kripya crop naam ke saath dobara puchhein."
        return "Market records were found but rates are incomplete. Please retry with crop name."

    avg_modal = mean(modal_values)
    min_price = min(min_values or modal_values)
    max_price = max(max_values or modal_values)
    best = max(filtered, key=lambda item: item["modal_price"])
    crop_name = crop or best["commodity"] or "selected crop"

    if hi:
        place = best["market"] or best["district"] or "nazdeeki mandi"
        return (
            f"{crop_name} ka ausat mandi bhav lagbhag {avg_modal:.0f} rupaye/quintal hai, range {min_price:.0f}-{max_price:.0f} rupaye hai. "
            f"Sabse acha bhav {place} mandi me {best['modal_price']:.0f} rupaye/quintal dikha, bechne se pehle local kharcha compare karein."
        )
    place = best["market"] or best["district"] or "nearby mandi"
    return (
        f"Average mandi rate for {crop_name} is about {avg_modal:.0f} INR/quintal, with a {min_price:.0f}-{max_price:.0f} range. "
        f"Highest listed modal price is {best['modal_price']:.0f} INR/quintal at {place}."
    )


def _crop_recommendation_response(text: str, entities: Dict[str, Any], farmer_context: Dict[str, Any], hi: bool) -> str:
    location, lat, lon = _resolve_location(text, entities, farmer_context)
    weather_snapshot = _resolve_weather_snapshot(lat, lon, farmer_context)
    soil_features = _resolve_soil_features(farmer_context)
    season = _current_season(date.today())

    candidate_crops = list(SEASON_CROPS.get(season, SEASON_CROPS["kharif"]))
    if weather_snapshot["rainfall"] < 2.0:
        candidate_crops = [c for c in candidate_crops if c != "rice"] + ["millet", "chickpea"]
    if weather_snapshot["rainfall"] > 6.0 and "rice" not in candidate_crops:
        candidate_crops.insert(0, "rice")
    candidate_crops = _dedupe_keep_order(candidate_crops)

    ranked = _rank_crops_by_yield(candidate_crops, weather_snapshot, soil_features)
    top = ranked[:3] if ranked else candidate_crops[:3]
    crop_text = ", ".join(top)
    loc_text = f" {location}" if location else ""

    if hi:
        return (
            f"Abhi {season} season aur current weather{loc_text} ke hisab se {crop_text} fasal upyukt lag rahi hain. "
            f"Beej bowaai se pehle mitti pH aur NPK test karke paani uplabdhata ke hisab se final crop chunen."
        )
    return (
        f"For {season} season and current weather{loc_text}, suitable crop options are {crop_text}. "
        f"Confirm final crop after checking soil pH/NPK and irrigation availability."
    )


def _yield_response(text: str, entities: Dict[str, Any], farmer_context: Dict[str, Any], hi: bool) -> str:
    crop = _extract_crop(text, entities, farmer_context) or "rice"
    location, lat, lon = _resolve_location(text, entities, farmer_context)
    weather_snapshot = _resolve_weather_snapshot(lat, lon, farmer_context)
    soil_features = _resolve_soil_features(farmer_context)

    payload = {
        "crop_type": crop,
        "temperature": weather_snapshot["temperature"],
        "humidity": weather_snapshot["humidity"],
        "rainfall": weather_snapshot["rainfall"],
        "soil_N": soil_features["N"],
        "soil_P": soil_features["P"],
        "soil_K": soil_features["K"],
        "soil_pH": soil_features["pH"],
    }
    try:
        prediction = orchestrator.run_yield(payload)
        data = prediction.model_dump() if hasattr(prediction, "model_dump") else dict(prediction)
        predicted = _as_float(data.get("predicted_yield"), 0.0)
        confidence = _as_float(data.get("confidence"), 0.0) * 100.0
        unit = str(data.get("yield_unit", "tons/hectare"))
        loc_text = f" {location}" if location else ""
        if hi:
            return (
                f"{crop} ke liye expected paidavar{loc_text} lagbhag {predicted:.2f} {unit} aa sakti hai. "
                f"Model confidence {confidence:.0f}% hai, isko sudharne ke liye santulit NPK aur samay par sinchai rakhein."
            )
        return (
            f"Estimated yield for {crop}{loc_text} is about {predicted:.2f} {unit}. "
            f"Model confidence is {confidence:.0f}%; improve with balanced nutrients and timely irrigation."
        )
    except Exception as exc:
        logger.warning(f"Yield estimate failed: {exc}")
        if hi:
            return "Paidavar estimate ke liye crop, location aur basic soil details (NPK, pH) den, fir main turant estimate dunga."
        return "Please share crop, location, and basic soil values (NPK, pH) for yield estimation."


def _task_plan_response(text: str, entities: Dict[str, Any], farmer_context: Dict[str, Any], hi: bool) -> str:
    crop = _extract_crop(text, entities, farmer_context) or "rice"
    location, lat, lon = _resolve_location(text, entities, farmer_context)
    weather_snapshot = _resolve_weather_snapshot(lat, lon, farmer_context)
    soil_features = _resolve_soil_features(farmer_context)
    sowing_date = _parse_sowing_date(farmer_context.get("sowing_date")) or (date.today() - timedelta(days=25))

    try:
        request = TaskPlanRequest(
            crop_type=crop,
            sowing_date=sowing_date,
            latitude=lat,
            longitude=lon,
            location=location,
            soil_data=soil_features,
            weather_data={
                "temperature": weather_snapshot["temperature"],
                "humidity": weather_snapshot["humidity"],
                "rainfall": weather_snapshot["rainfall"],
                "condition": weather_snapshot["condition"],
                "forecast": weather_snapshot.get("forecast", []),
            },
        )
        plan = build_task_plan(request)
        tasks = plan.tasks[:2]
        if not tasks:
            if hi:
                return "Task plan taiyar hai, lekin specific kaam nahi nikla. Kripya crop stage details dein."
            return "Task plan generated but no specific tasks were returned; share crop stage details."

        first = tasks[0]
        second = tasks[1] if len(tasks) > 1 else None
        if hi:
            if second:
                return (
                    f"Pehla kaam: {first.title} {first.due_date.isoformat()} tak karein. "
                    f"Dusra kaam: {second.title} {second.due_date.isoformat()} tak rakhein."
                )
            return f"Agla mukhya kaam: {first.title} {first.due_date.isoformat()} tak karein."

        if second:
            return (
                f"First task: {first.title} by {first.due_date.isoformat()}. "
                f"Second task: {second.title} by {second.due_date.isoformat()}."
            )
        return f"Next priority task is {first.title} by {first.due_date.isoformat()}."
    except Exception as exc:
        logger.warning(f"Task planning failed: {exc}")
        if hi:
            return "Task planning ke liye bowaai ki tareekh aur crop naam batayein, fir main sinchai-khad schedule bana dunga."
        return "Share sowing date and crop name to generate irrigation and fertilizer schedule."


def _soil_response(farmer_context: Dict[str, Any], hi: bool) -> str:
    soil_features = _resolve_soil_features(farmer_context)
    try:
        result = orchestrator.run_soil(soil_features)
        data = result.model_dump() if hasattr(result, "model_dump") else dict(result)
        fertility = str(data.get("fertility_class", "Medium")).lower()
        rec = data.get("recommendations") or []
        top_rec = rec[0] if isinstance(rec, list) and rec else "balanced NPK use karein"
        if hi:
            return f"Mitti ki fertility {fertility} dikh rahi hai. Salah: {top_rec}."
        return f"Soil fertility appears {fertility}. Recommendation: {top_rec}."
    except Exception as exc:
        logger.warning(f"Soil analysis fallback used: {exc}")
        if hi:
            return "Mitti test me NPK aur pH value bhejen, tab main exact khad aur sudhar plan dunga."
        return "Share soil NPK and pH values for exact fertilizer recommendation."


def _resolve_location(
    text: str,
    entities: Dict[str, Any],
    farmer_context: Dict[str, Any],
    geocode_if_needed: bool = True,
) -> Tuple[Optional[str], Optional[float], Optional[float]]:
    lat = _as_optional_float(farmer_context.get("latitude") or farmer_context.get("lat"))
    lon = _as_optional_float(farmer_context.get("longitude") or farmer_context.get("lon"))
    location = _first_non_empty(
        entities.get("location"),
        farmer_context.get("location"),
        _extract_location_from_text(text),
    )
    location = _clean_location_candidate(location)
    if lat is not None and lon is not None:
        return location, lat, lon
    if geocode_if_needed and not location:
        inferred = _infer_location_candidate(text)
        if inferred:
            location = inferred
    if geocode_if_needed and location:
        coords = geocode(location)
        if coords:
            return location, float(coords[0]), float(coords[1])
    return location, None, None


def _resolve_weather_snapshot(
    lat: Optional[float],
    lon: Optional[float],
    farmer_context: Dict[str, Any],
) -> Dict[str, Any]:
    weather_ctx = farmer_context.get("weather") if isinstance(farmer_context.get("weather"), dict) else {}
    snapshot = {
        "temperature": _as_float(weather_ctx.get("temperature"), 28.0),
        "humidity": _as_float(weather_ctx.get("humidity"), 60.0),
        "rainfall": _as_float(weather_ctx.get("rainfall", weather_ctx.get("precipitation")), 3.0),
        "condition": str(weather_ctx.get("condition", "Unknown")),
        "forecast": weather_ctx.get("forecast") if isinstance(weather_ctx.get("forecast"), list) else [],
    }
    if lat is None or lon is None:
        return snapshot
    try:
        data = get_weather_forecast(lat, lon, days=7, use_prophet=True)
        snapshot["temperature"] = _as_float(data.get("temperature"), snapshot["temperature"])
        snapshot["humidity"] = _as_float(data.get("humidity"), snapshot["humidity"])
        snapshot["rainfall"] = _as_float(data.get("precipitation"), snapshot["rainfall"])
        snapshot["condition"] = str(data.get("condition", snapshot["condition"]))
        snapshot["forecast"] = data.get("forecast") if isinstance(data.get("forecast"), list) else snapshot["forecast"]
    except Exception as exc:
        logger.warning(f"Weather snapshot fallback used: {exc}")
    return snapshot


def _resolve_soil_features(farmer_context: Dict[str, Any]) -> Dict[str, float]:
    soil = farmer_context.get("soil") if isinstance(farmer_context.get("soil"), dict) else {}
    return {
        "N": _as_float(soil.get("N", soil.get("nitrogen")), 40.0),
        "P": _as_float(soil.get("P", soil.get("phosphorus")), 30.0),
        "K": _as_float(soil.get("K", soil.get("potassium")), 40.0),
        "pH": _as_float(soil.get("pH", soil.get("ph")), 6.8),
        "temperature": _as_float(soil.get("temperature"), 28.0),
        "humidity": _as_float(soil.get("humidity"), 60.0),
        "rainfall": _as_float(soil.get("rainfall"), 3.0),
    }


def _rank_crops_by_yield(crops: List[str], weather: Dict[str, Any], soil: Dict[str, float]) -> List[str]:
    ranked: List[Tuple[str, float]] = []
    for crop in crops:
        payload = {
            "crop_type": crop,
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
            data = result.model_dump() if hasattr(result, "model_dump") else dict(result)
            ranked.append((crop, _as_float(data.get("predicted_yield"), 0.0)))
        except Exception:
            continue
    if not ranked:
        return []
    ranked.sort(key=lambda pair: pair[1], reverse=True)
    return [pair[0] for pair in ranked]


def _normalize_market_records(raw: Any) -> List[Dict[str, Any]]:
    if not isinstance(raw, list):
        return []
    normalized: List[Dict[str, Any]] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        normalized.append(
            {
                "commodity": str(item.get("commodity", item.get("Commodity", ""))).strip(),
                "market": str(item.get("market", item.get("Market", ""))).strip(),
                "district": str(item.get("district", item.get("District", ""))).strip(),
                "state": str(item.get("state", item.get("State", ""))).strip(),
                "modal_price": _as_float(item.get("modal_price", item.get("Modal_Price")), 0.0),
                "min_price": _as_float(item.get("min_price", item.get("Min_Price")), 0.0),
                "max_price": _as_float(item.get("max_price", item.get("Max_Price")), 0.0),
            }
        )
    return normalized


def _extract_forecast_days(text: str) -> int:
    query = (text or "").lower()
    numbers = re.findall(r"\b(\d{1,2})\b", query)
    for token in numbers:
        value = int(token)
        if 1 <= value <= 16:
            return value
    if "week" in query or "hafte" in query:
        return 7
    if "tomorrow" in query or "kal" in query:
        return 2
    return 5


def _extract_crop(text: str, entities: Dict[str, Any], farmer_context: Dict[str, Any]) -> Optional[str]:
    crops = entities.get("crops")
    if isinstance(crops, list):
        for crop in crops:
            normalized = _normalize_crop_name(str(crop))
            if normalized:
                return normalized

    from_context = farmer_context.get("crop_type") or farmer_context.get("crop")
    normalized_ctx = _normalize_crop_name(str(from_context)) if from_context else None
    if normalized_ctx:
        return normalized_ctx

    query = (text or "").lower()
    for canonical, aliases in CROP_ALIASES.items():
        if any(alias in query for alias in aliases):
            return canonical
    return None


def _normalize_crop_name(raw: str) -> Optional[str]:
    value = (raw or "").strip().lower()
    if not value:
        return None
    for canonical, aliases in CROP_ALIASES.items():
        if value == canonical or value in aliases:
            return canonical
    return value


def _extract_location_from_text(text: str) -> Optional[str]:
    query = (text or "").strip()
    patterns = [
        r"\b(?:in|at|near|around)\s+([A-Za-z][A-Za-z\-]{1,40}(?:\s+[A-Za-z][A-Za-z\-]{1,40})?)\b",
        r"\b([A-Za-z][A-Za-z\-]{1,40}(?:\s+[A-Za-z][A-Za-z\-]{1,40})?)\s+(?:district|mandi|state)\b",
        r"\b([A-Za-z][A-Za-z\-]{1,40}(?:\s+[A-Za-z][A-Za-z\-]{1,40})?)\s+(?:me|mein)\b",
        r"\b([A-Za-z][A-Za-z\-]{1,40}(?:\s+[A-Za-z][A-Za-z\-]{1,40})?)\s+(?:ka|ki|ke)\b",
        r"([\u0900-\u097F]{2,40})\s+(?:\u092e\u0947\u0902|\u092e\u0947)",
        r"([\u0900-\u097F]{2,40})\s+\u091c\u093f\u0932\u0947",
        r"([\u0900-\u097F]{2,40})\s+(?:\u0915\u093e|\u0915\u0940|\u0915\u0947)",
    ]
    for pattern in patterns:
        match = re.search(pattern, query, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return None


def _infer_location_candidate(text: str) -> Optional[str]:
    raw = (text or "").strip()
    if not raw:
        return None
    tokens = re.findall(r"[A-Za-z\u0900-\u097F]{2,}", raw)
    filtered = [token for token in tokens if token.lower() not in LOCATION_STOPWORDS]
    if not filtered:
        return None

    candidates: List[str] = []
    for i in range(len(filtered) - 1):
        candidates.append(f"{filtered[i]} {filtered[i + 1]}")
    candidates.extend(filtered)

    seen = set()
    for candidate in candidates:
        key = candidate.lower()
        if key in seen:
            continue
        seen.add(key)
        coords = geocode(candidate)
        if coords:
            return _clean_location_candidate(candidate)
    return None


def _clean_location_candidate(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    tokens = re.findall(r"[A-Za-z\u0900-\u097F]{2,}", value)
    cleaned = [token for token in tokens if token.lower() not in LOCATION_STOPWORDS]
    if not cleaned:
        return None
    if len(cleaned) > 2:
        cleaned = cleaned[-2:]
    return " ".join(cleaned)


def _parse_sowing_date(value: Any) -> Optional[date]:
    if isinstance(value, date):
        return value
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text:
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def _current_season(today: date) -> str:
    month = today.month
    if month in {6, 7, 8, 9, 10}:
        return "kharif"
    if month in {11, 12, 1, 2, 3}:
        return "rabi"
    return "zaid"


def _dedupe_keep_order(items: List[str]) -> List[str]:
    seen = set()
    out: List[str] = []
    for item in items:
        if item in seen:
            continue
        seen.add(item)
        out.append(item)
    return out


def _first_non_empty(*values: Any) -> Optional[str]:
    for value in values:
        if isinstance(value, str):
            text = value.strip()
            if text:
                return text
    return None


def _as_optional_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            return float(text)
        except ValueError:
            return None
    return None


def _as_float(value: Any, default: float) -> float:
    parsed = _as_optional_float(value)
    if parsed is None:
        return default
    return parsed
