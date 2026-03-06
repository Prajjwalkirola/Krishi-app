import numpy as np
from services.model_registry import yield_model

def predict_yield(data):
    X = np.array([[data.rainfall, data.temperature, data.soil_score]])
    return float(yield_model.predict(X)[0])