from fastapi import APIRouter, HTTPException
import base64

from schemas.disease_schema import DiseaseRequest, DiseaseResponse
from pipelines.orchestrator import orchestrator
from core.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.post('/detect', response_model=DiseaseResponse)
async def detect_disease(request: DiseaseRequest) -> DiseaseResponse:
    try:
        image_bytes = base64.b64decode(request.image_data, validate=True)
    except Exception:
        raise HTTPException(status_code=400, detail='Invalid base64 image payload')

    try:
        return orchestrator.run_disease(image_bytes=image_bytes, crop_type=request.crop_type)
    except Exception as e:
        logger.error(f'Disease pipeline error: {e}')
        raise HTTPException(status_code=500, detail='Disease detection failed')
