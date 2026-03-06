from datetime import date, datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TaskPlanRequest(BaseModel):
    crop_type: str = "rice"
    sowing_date: date
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    location: Optional[str] = None
    area_in_acre: Optional[float] = 1.0
    soil_data: Optional[Dict[str, float]] = None
    weather_data: Optional[Dict[str, Any]] = None


class TaskRecommendation(BaseModel):
    task_type: str
    title: str
    description: str
    due_date: date
    priority: str = "MEDIUM"
    reason: Optional[str] = None
    stage: Optional[str] = None


class TaskPlanResponse(BaseModel):
    crop_type: str
    sowing_date: date
    crop_stage: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    summary: Dict[str, Any] = Field(default_factory=dict)
    tasks: List[TaskRecommendation] = Field(default_factory=list)
