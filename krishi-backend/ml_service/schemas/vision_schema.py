from typing import List, Optional

from pydantic import BaseModel, Field


class VisionRequest(BaseModel):
    image_data: str
    session_id: Optional[str] = None
    frame_index: Optional[int] = None


class BoundingBox(BaseModel):
    x: int
    y: int
    width: int
    height: int


class VisionResponse(BaseModel):
    is_crop_image: bool
    crop_probability: float
    health_score: float
    quality_score: float
    leaf_coverage: float
    blur_score: float
    brightness: float
    tracked_regions: List[BoundingBox] = Field(default_factory=list)
    recommendation: str
