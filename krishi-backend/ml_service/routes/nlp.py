from typing import Any, Dict, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from core.logger import get_logger
from services.nlp_service import nlp_engine

router = APIRouter()
logger = get_logger(__name__)


class NLPAnalyzeRequest(BaseModel):
    text: str
    context: Optional[Dict[str, Any]] = None


@router.post("/analyze")
async def analyze_text(request: NLPAnalyzeRequest) -> Dict[str, Any]:
    try:
        return nlp_engine.analyze(request.text, request.context)
    except Exception as exc:
        logger.error(f"NLP analyze failed: {exc}")
        raise HTTPException(status_code=500, detail="NLP analyze failed")
