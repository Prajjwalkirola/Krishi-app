import pandas as pd
import numpy as np
import joblib
import os

try:
    import xgboost as xgb
    USE_XGB = True
except ImportError:
    from sklearn.ensemble import RandomForestRegressor as xgb
    USE_XGB = False

os.makedirs("../models", exist_ok=True)

# Load Crop_recommendation data if available
try:
    crop_data = pd.read_csv("Crop_recommendation.csv")
    X = crop_data[["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]]
    y = crop_data["N"] * 0.3 + crop_data["P"] * 0.2 + crop_data["K"] * 0.1 + crop_data["rainfall"] * 0.02 + np.random.rand(len(crop_data)) * 5
    print(f"Training on {len(X)} crop records")
except (FileNotFoundError, KeyError):
    data = pd.DataFrame({
        "rainfall": np.random.randint(200, 1200, 500),
        "soil_N": np.random.randint(20, 100, 500),
        "soil_P": np.random.randint(10, 80, 500),
        "soil_K": np.random.randint(20, 150, 500),
        "temperature": np.random.uniform(20, 35, 500),
        "humidity": np.random.uniform(50, 95, 500),
    })
    data["yield"] = (
        data["rainfall"] * 0.02 + data["soil_N"] * 0.3 +
        data["soil_P"] * 0.2 + data["soil_K"] * 0.1 +
        data["temperature"] * 0.5 + np.random.normal(0, 5, 500)
    )
    X = data.drop("yield", axis=1)
    y = data["yield"]

if USE_XGB:
    model = xgb.XGBRegressor(n_estimators=200, max_depth=8, learning_rate=0.1, random_state=42)
else:
    model = xgb(n_estimators=200, max_depth=8, random_state=42)

model.fit(X, y)
joblib.dump(model, "../models/yield_model.pkl")
joblib.dump(list(X.columns), "../models/yield_features.pkl")
print("✅ Yield model (XGBoost) trained & saved")