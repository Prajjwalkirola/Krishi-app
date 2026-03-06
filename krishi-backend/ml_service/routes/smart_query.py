from typing import Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from core.logger import get_logger
from core.neural_engine import neural_engine
from services.nlp_service import nlp_engine

logger = get_logger(__name__)
router = APIRouter()


class SmartQueryRequest(BaseModel):
    query: str
    context: Optional[Dict] = None


class SmartQueryResponse(BaseModel):
    intent: str
    confidence: float
    entities: Dict
    language: str
    response: str
    suggestions: List[str]


@router.post("/process", response_model=SmartQueryResponse)
async def process_smart_query(request: SmartQueryRequest):
    try:
        nlp_result = nlp_engine.analyze(request.query, request.context)

        # Keep compatibility with the existing neural engine fallback.
        legacy_result = neural_engine.process_smart_query(request.query, request.context)

        intent = nlp_result.get("intent", "general")
        entities = dict(nlp_result.get("entities", {}))
        confidence = float(nlp_result.get("confidence", 0.55))
        language = str(nlp_result.get("language", "en"))

        if intent == "general" and legacy_result.get("intent") not in (None, "general"):
            intent = legacy_result.get("intent", intent)
            confidence = max(confidence, float(legacy_result.get("confidence", confidence)))
            for key, value in legacy_result.get("entities", {}).items():
                entities.setdefault(key, value)

        response_text = generate_response(intent, entities, language)
        suggestions = generate_suggestions(intent, language)

        return SmartQueryResponse(
            intent=intent,
            confidence=confidence,
            entities=entities,
            language=language,
            response=response_text,
            suggestions=suggestions,
        )
    except Exception as exc:
        logger.error(f"Query error: {exc}")
        raise HTTPException(status_code=500, detail=str(exc))


def generate_response(intent: str, entities: Dict, language: str) -> str:
    location = entities.get("location")

    en_responses = {
        "weather": f"I will fetch the latest weather forecast{f' for {location}' if location else ''}.",
        "disease": "Please upload a crop photo or describe visible symptoms for diagnosis.",
        "market": "Checking current mandi prices and recent market trend.",
        "soil": "I can analyze your soil and suggest fertilizer and pH actions.",
        "crop": "I can suggest suitable crop and seed variety for your location and season.",
        "yield": "I can estimate expected yield using crop, soil, and weather data.",
        "task": "I can create a task plan for irrigation, fertilizer, pest checks, and harvest.",
        "general": "How can I help with your farming question?",
    }

    hi_responses = {
        "weather": f"Main mausam ka forecast nikal raha hoon{f' {location} ke liye' if location else ''}.",
        "disease": "Kripya fasal ki photo upload karein ya lakshan batayen.",
        "market": "Main mandi bhav aur market trend check kar raha hoon.",
        "soil": "Main mitti ka analysis karke khad aur pH sujhav de sakta hoon.",
        "crop": "Main location aur season ke hisab se upyukt fasal aur beej sujhav de sakta hoon.",
        "yield": "Main crop, soil aur weather data se paidavar ka estimate de sakta hoon.",
        "task": "Main sinchai, khad, rog-janch aur harvesting ka plan bana sakta hoon.",
        "general": "Aapka farming sawal batayen, main madad karta hoon.",
    }

    source = hi_responses if language == "hi" else en_responses
    return source.get(intent, source["general"])


def generate_suggestions(intent: str, language: str) -> List[str]:
    en_suggestions = {
        "weather": ["7-day forecast", "Rain chance", "Best spray window"],
        "disease": ["Upload disease photo", "Likely disease", "Treatment steps"],
        "market": ["Nearby mandi prices", "Price trend", "Best time to sell"],
        "soil": ["Soil test", "NPK recommendation", "pH correction"],
        "crop": ["Best crop for season", "Seed variety", "Crop planning"],
        "yield": ["Expected yield", "Yield risk", "Improve productivity"],
        "task": ["Create task plan", "Irrigation timing", "Harvest planning"],
        "general": ["Check weather", "Identify disease", "Market prices"],
    }
    hi_suggestions = {
        "weather": ["7 din ka mausam", "Barish ka chance", "Spray ka best time"],
        "disease": ["Photo upload", "Rog pehchan", "Ilaj ke steps"],
        "market": ["Nazdeeki mandi bhav", "Price trend", "Bechne ka sahi samay"],
        "soil": ["Soil test", "NPK sujhav", "pH sudhar"],
        "crop": ["Season ki best fasal", "Beej variety", "Crop planning"],
        "yield": ["Paidavar estimate", "Yield risk", "Utpadakta badhayein"],
        "task": ["Task plan banao", "Sinchai timing", "Harvest planning"],
        "general": ["Mausam dekhein", "Rog pehchan", "Mandi bhav"],
    }

    source = hi_suggestions if language == "hi" else en_suggestions
    return source.get(intent, source["general"])
