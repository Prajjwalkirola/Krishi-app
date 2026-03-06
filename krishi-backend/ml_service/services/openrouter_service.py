"""AI Assistant chat provider.

Priority:
1) OPENROUTER_API_KEY
2) OPENAI_API_KEY / AI_API_KEY
"""
import os
import requests
from typing import Dict, Any

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENAI_URL = "https://api.openai.com/v1/chat/completions"
FREE_MODEL = "deepseek/deepseek-chat:free"
OPENROUTER_MODEL_CANDIDATES = [
    FREE_MODEL,
    "openai/gpt-4o-mini",
    "google/gemma-2-9b-it:free",
    "meta-llama/llama-3.1-8b-instruct:free",
    "mistralai/mistral-7b-instruct:free",
]


def chat(message: str, context: Dict[str, Any] = None) -> str:
    openrouter_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    openai_key = os.getenv("OPENAI_API_KEY", "").strip() or os.getenv("AI_API_KEY", "").strip()

    if openrouter_key:
        openrouter_reply = _chat_openrouter(message, context, openrouter_key)
        # If OpenRouter fails but OpenAI key is available, try OpenAI before fallback text.
        if (
            openrouter_reply.startswith("I'm your farming assistant. Add OPENROUTER_API_KEY")
            and openai_key
        ):
            return _chat_openai(message, context, openai_key)
        return openrouter_reply

    if openai_key:
        return _chat_openai(message, context, openai_key)

    return _fallback_reply(message)


def _chat_openrouter(message: str, context: Dict[str, Any], api_key: str) -> str:
    """Cloud AI via OpenRouter."""
    system = """You are a friendly farming expert for Indian farmers. 
Answer in simple language. Focus on crops, weather, soil, pests, market. Keep responses concise."""

    messages = [{"role": "system", "content": system}]
    if context:
        ctx = f"Context: {context}" if isinstance(context, dict) else str(context)
        messages.append({"role": "user", "content": f"[{ctx}]\n\n{message}"})
    else:
        messages.append({"role": "user", "content": message})

    configured_model = os.getenv("OPENROUTER_MODEL", "").strip()
    candidates = []
    if configured_model:
        candidates.append(configured_model)
    for model in OPENROUTER_MODEL_CANDIDATES:
        if model not in candidates:
            candidates.append(model)

    last_err = None
    for model in candidates:
        try:
            resp = requests.post(
                OPENROUTER_URL,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "messages": messages,
                    "max_tokens": 300,
                    "temperature": 0.7,
                },
                timeout=15,
            )
            if resp.status_code >= 400:
                last_err = f"OpenRouter {resp.status_code}: {resp.text[:180]}"
                # Try next model on model-not-found or bad request.
                if resp.status_code in {400, 404}:
                    continue
                return _fallback_reply(message, err=last_err)

            data = resp.json()
            content = data["choices"][0]["message"]["content"].strip()
            if content:
                return content
            last_err = "OpenRouter empty response"
        except Exception as exc:
            last_err = f"OpenRouter exception: {exc}"

    return _fallback_reply(message, err=last_err)


def _chat_openai(message: str, context: Dict[str, Any], api_key: str) -> str:
    """Cloud AI via OpenAI API when OpenRouter key is not configured."""
    model = os.getenv("OPENAI_MODEL", "").strip() or os.getenv("AI_MODEL", "").strip() or "gpt-4o-mini"
    system = (
        "You are a friendly farming expert for Indian farmers. "
        "Answer in simple language about crops, weather, soil, pests, and market."
    )

    messages = [{"role": "system", "content": system}]
    if context:
        ctx = f"Context: {context}" if isinstance(context, dict) else str(context)
        messages.append({"role": "user", "content": f"[{ctx}]\n\n{message}"})
    else:
        messages.append({"role": "user", "content": message})

    try:
        resp = requests.post(
            OPENAI_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": messages,
                "max_tokens": 300,
                "temperature": 0.7,
            },
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()
    except Exception as exc:
        return _fallback_reply(message, err=f"OpenAI exception: {exc}")


def _fallback_reply(msg: str, err: str = None) -> str:
    if err:
        return (
            "AI service temporarily unavailable. Please check model availability "
            "or API quota and try again."
        )
    replies = {
        "weather": "Check the Weather tab for forecast. Plan irrigation based on rainfall.",
        "soil": "Use the Soil tab to test your soil. Add compost for better fertility.",
        "price": "Check the Market tab for current commodity prices.",
        "disease": "Use the Disease Detection camera to identify crop issues.",
    }
    m = msg.lower()
    for k, v in replies.items():
        if k in m:
            return v
    return "I'm your farming assistant. Add OPENROUTER_API_KEY or OPENAI_API_KEY for full AI chat."
