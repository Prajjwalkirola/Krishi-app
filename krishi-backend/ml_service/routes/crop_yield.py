from fastapi import APIRouter, HTTPException
from schemas.yield_schema import YieldRequest, YieldResponse
from pipelines.orchestrator import orchestrator
from core.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

@router.post("/predict", response_model=YieldResponse)
async def predict_yield(data: YieldRequest) -> YieldResponse:
    try:
        return orchestrator.run_yield(data.model_dump())
    except Exception as e:
        logger.error(f"Yield pipeline error: {e}")
        raise HTTPException(status_code=500, detail="Yield prediction failed")
