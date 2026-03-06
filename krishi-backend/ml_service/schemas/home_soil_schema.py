"""Schema for home soil test input and response."""
from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class NutrientLevel(str, Enum):
    """NPK level from home test kit."""
    low = "low"
    medium = "medium"
    high = "high"


class SoilTexture(str, Enum):
    """Soil texture from squeeze test."""
    clay = "clay"
    sandy = "sandy"
    loamy = "loamy"
    silty = "silty"


class MoistureLevel(str, Enum):
    """Moisture from squeeze test."""
    dry = "dry"
    moist = "moist"
    wet = "wet"


class HomeSoilTestInput(BaseModel):
    """Input from farmer's home soil test."""
    ph: float = Field(..., ge=3.5, le=10, description="Soil pH (3.5-10)")
    nitrogen: NutrientLevel = Field(..., description="Nitrogen level from test kit")
    phosphorus: NutrientLevel = Field(..., description="Phosphorus level from test kit")
    potassium: NutrientLevel = Field(..., description="Potassium level from test kit")
    soil_texture: SoilTexture = Field(..., description="Soil texture from squeeze test")
    moisture: MoistureLevel = Field(..., description="Moisture level from squeeze test")
    crop_name: Optional[str] = Field(None, description="Crop to grow (for recommendations)")


class HomeSoilTestResponse(BaseModel):
    """Response with soil condition and recommendations."""
    soil_health_score: float = Field(..., description="0-100 score")
    fertility_class: str = Field(..., description="Poor/Moderate/Good/Excellent")
    ph_status: str = Field(..., description="pH interpretation")
    nutrient_summary: dict = Field(..., description="NPK status")
    deficiencies: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    fertilizer_advice: List[str] = Field(default_factory=list)
    confidence: float = Field(..., ge=0, le=1)
