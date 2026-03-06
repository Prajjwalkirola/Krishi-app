from pydantic import BaseModel

class YieldRequest(BaseModel):
    crop: str
    rainfall: float
    temperature: float
    soil_score: float

class YieldResponse(BaseModel):
    expected_yield: float