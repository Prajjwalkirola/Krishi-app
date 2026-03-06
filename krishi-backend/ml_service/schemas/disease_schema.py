from pydantic import BaseModel, Field
from typing import Optional, List, Dict

class DiseaseRequest(BaseModel):
    image_data: str  # Base64 encoded image
    crop_type: Optional[str] = None
    location: Optional[Dict[str, float]] = None  # latitude, longitude

class DiseaseResponse(BaseModel):
    disease_detected: bool
    disease_name: Optional[str] = None
    confidence: float
    severity: Optional[str] = None  # e.g., "low", "medium", "high"
    remedies: List[str] = Field(default_factory=list)
    precautions: List[str] = Field(default_factory=list)
    affected_area_percentage: Optional[float] = None
    analysis_status: Optional[str] = None  # ok, rejected, low_confidence, model_unavailable
    rejection_reason: Optional[str] = None
    is_crop_image: Optional[bool] = None
    ai_advice: Optional[str] = None
