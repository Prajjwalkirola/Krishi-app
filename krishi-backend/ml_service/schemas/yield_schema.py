from pydantic import BaseModel
from typing import Optional

class YieldRequest(BaseModel):
    crop_type: str = "rice"
    temperature: float = 25.0
    humidity: float = 60.0
    rainfall: float = 5.0
    soil_N: float = 40.0
    soil_P: float = 30.0
    soil_K: float = 40.0
    soil_pH: float = 6.8

class YieldResponse(BaseModel):
    predicted_yield: float
    yield_unit: str = "tons/hectare"
    confidence: float
    factors: Optional[dict] = None
    recommendations: Optional[str] = None
