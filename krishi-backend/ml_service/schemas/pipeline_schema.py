from typing import Optional
from pydantic import BaseModel

from schemas.weather_schema import WeatherResponse
from schemas.soil_schema import SoilRequest, SoilResponse
from schemas.yield_schema import YieldRequest, YieldResponse
from schemas.disease_schema import DiseaseResponse


class PipelineWorkflowRequest(BaseModel):
    weather: dict
    soil: SoilRequest
    yield_data: YieldRequest
    disease_image_base64: Optional[str] = None
    crop_type: Optional[str] = None


class PipelineWorkflowResponse(BaseModel):
    weather: WeatherResponse
    soil: SoilResponse
    yield_prediction: YieldResponse
    disease: Optional[DiseaseResponse] = None
