from pydantic import BaseModel
from typing import Optional, Dict, List

class SoilRequest(BaseModel):
    N: float = 0.0
    P: float = 0.0
    K: float = 0.0
    pH: float = 7.0
    temperature: float = 25.0
    humidity: float = 60.0
    rainfall: float = 5.0
    location_data: Optional[Dict[str, float]] = None

class SoilResponse(BaseModel):
    soil_health_score: float
    fertility_class: str
    recommendations: List[str] = []
    ph_level: Optional[float] = None
    nitrogen: Optional[float] = None
    phosphorus: Optional[float] = None
    potassium: Optional[float] = None
    organic_matter: Optional[float] = None
    moisture: Optional[float] = None
    confidence: Optional[float] = None
    location_data: Optional[Dict[str, float]] = None
