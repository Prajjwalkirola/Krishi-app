from fastapi import APIRouter, HTTPException, Query
from services.yield_predictor import YieldPredictor
from schemas.yield_schema import YieldResponse

router = APIRouter()
predictor = YieldPredictor()

@router.get("/predict", response_model=YieldResponse)
async def predict_yield(crop_id: int = Query(..., description="Crop ID for yield prediction")):
    try:
        return predictor.predict(crop_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
