import numpy as np
from services.model_registry import soil_model

def analyze_soil(data):
    X = np.array([[data.nitrogen, data.phosphorus, data.potassium, data.ph]])
    score = soil_model.predict(X)[0]

    if score > 0.7:
        return "HIGH"
    elif score > 0.4:
        return "MEDIUM"
    return "LOW"