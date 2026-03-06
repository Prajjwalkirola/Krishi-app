from pydantic import BaseModel

class SoilRequest(BaseModel):
    nitrogen: float
    phosphorus: float
    potassium: float
    ph: float

class SoilResponse(BaseModel):
    fertility: str