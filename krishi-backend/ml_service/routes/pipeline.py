import base64
from fastapi import APIRouter, HTTPException

from core.logger import get_logger
from pipelines.orchestrator import orchestrator
from schemas.pipeline_schema import PipelineWorkflowRequest, PipelineWorkflowResponse

logger = get_logger(__name__)
router = APIRouter()


@router.post("/run", response_model=PipelineWorkflowResponse)
async def run_pipeline_workflow(request: PipelineWorkflowRequest) -> PipelineWorkflowResponse:
    """
    Integrated ML workflow endpoint.
    Runs weather + soil + yield and optional disease detection in a single call.
    """
    disease_bytes = None
    if request.disease_image_base64:
        try:
            disease_bytes = base64.b64decode(request.disease_image_base64)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid base64 disease image")

    try:
        results = orchestrator.run_workflow(
            weather_data=request.weather,
            soil_data=request.soil.model_dump(),
            yield_data=request.yield_data.model_dump(),
            disease_image_bytes=disease_bytes,
            crop_type=request.crop_type,
        )
        return PipelineWorkflowResponse(**results)
    except Exception as e:
        logger.error(f"Integrated pipeline workflow failed: {e}")
        raise HTTPException(status_code=500, detail="Integrated pipeline workflow failed")


@router.get("/health/models")
async def pipeline_model_health():
    """Detailed model loading and pipeline readiness status."""
    return orchestrator.model_status()
