from fastapi import APIRouter, HTTPException, Query
from typing import Dict, Any, Optional

from schemas.home_soil_schema import HomeSoilTestInput
from schemas.soil_schema import SoilRequest, SoilResponse
from services.home_soil_analyzer import analyze_home_soil
from services.soilgrids_service import get_soil_data as get_soilgrids_data
from pipelines.orchestrator import orchestrator
from core.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.get("/location")
async def soil_by_location(
    lat: float = Query(...),
    lon: float = Query(...),
) -> Dict[str, Any]:
    """
    Soil data from SoilGrids (FREE) for given coordinates.
    Fair use: 5 calls/min.
    """
    return get_soilgrids_data(lat, lon)


@router.post("/analyze", response_model=SoilResponse)
async def analyze_soil(data: SoilRequest) -> SoilResponse:
    """Run soil ML pipeline for fertility and recommendation output."""
    try:
        return orchestrator.run_soil(data.model_dump())
    except Exception as e:
        logger.error(f"Soil pipeline error: {e}")
        raise HTTPException(status_code=500, detail="Soil analysis failed")


@router.post("/home-test", response_model=dict)
async def home_soil_test(input_data: HomeSoilTestInput) -> dict:
    """
    Analyze farmer's home soil test results.
    Farmer performs DIY tests (pH, texture, NPK from kit) and submits.
    Returns soil condition, deficiencies, and recommendations.
    No API key required.
    """
    try:
        result = analyze_home_soil(input_data)
        return result.model_dump()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
