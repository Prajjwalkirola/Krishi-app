from fastapi import APIRouter
from typing import Dict, Any

from services.nlp_service import nlp_engine
from services.openrouter_service import chat as openrouter_chat

router = APIRouter()

SUGGESTIONS = [
    "What crops suit my soil?",
    "Weather forecast for this week",
    "How to control pests organically?",
    "Best fertilizer for wheat",
    "Current market prices",
]


@router.post("/chat")
async def chat_with_ai(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    AI farming assistant via OpenRouter (FREE tier).
    Set OPENROUTER_API_KEY in .env for full AI replies.
    """
    message = data.get("message", "")
    context = data.get("context") or data.get("pageContext", "general")
    nlp = nlp_engine.analyze(message, {"context": context})
    intent = nlp.get("intent", "general")
    reply = openrouter_chat(message, context)

    return {
        "response": reply,
        "message": reply,
        "context": context,
        "intent": intent,
        "entities": nlp.get("entities", {}),
        "suggestions": SUGGESTIONS,
    }
