import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
import joblib
import os

try:
    import xgboost as xgb
except ImportError:
    from sklearn.ensemble import RandomForestClassifier as xgb  # fallback

os.makedirs("../models", exist_ok=True)

# Load real crop recommendation data for soil analysis
try:
    crop_data = pd.read_csv("Crop_recommendation.csv")
    print(f"Loaded {len(crop_data)} crop recommendation records")
except FileNotFoundError:
    print("Crop_recommendation.csv not found, using synthetic data")
    crop_data = None

if crop_data is not None and len(crop_data) > 0:
    # Use real data from crop recommendations
    # Map soil quality based on pH and other factors
    data = crop_data.copy()

    # Create soil quality labels based on pH and other soil factors
    conditions = [
        (data["ph"].between(6.0, 7.5)) & (data["N"] > 40) & (data["P"] > 30) & (data["K"] > 30),  # Excellent
        (data["ph"].between(5.5, 8.0)) & (data["N"] > 20) & (data["P"] > 15) & (data["K"] > 15),  # Good
        (data["ph"].between(5.0, 8.5)),  # Moderate
    ]
    choices = [2, 1, 0]  # 2=Excellent, 1=Good, 0=Poor
    data["soil_quality"] = np.select(conditions, choices, default=0)

    # Features for soil quality prediction
    X = data[["N", "P", "K", "ph", "humidity", "rainfall"]]
    y = data["soil_quality"]

    print(f"Training soil model with {len(X)} real samples")
    print(f"Soil quality distribution: {y.value_counts().to_dict()}")

else:
    # Fallback to synthetic data if real data not available
    print("Using synthetic soil data for training")
    data = pd.DataFrame({
        "ph": np.random.uniform(4.5, 9.0, 500),
        "moisture": np.random.randint(10, 90, 500),
        "nitrogen": np.random.randint(20, 120, 500),
    })

    data["soil_quality"] = np.select(
        [
            (data["ph"].between(6, 7.5)) & (data["moisture"] > 40),
            (data["ph"] < 5.5)
        ],
        [2, 0],
        default=1
    )

    X = data[["ph", "moisture", "nitrogen"]]
    y = data["soil_quality"]

# Split data for training and validation
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# XGBoost for soil quality (industry favorite)
try:
    model = xgb.XGBClassifier(n_estimators=200, max_depth=8, learning_rate=0.1, random_state=42)
except AttributeError:
    model = xgb(n_estimators=200, max_depth=8, random_state=42)

model.fit(X_train, y_train)

train_score = model.score(X_train, y_train)
test_score = model.score(X_test, y_test)
print(f"Train: {train_score:.3f}, Test: {test_score:.3f}")

joblib.dump(model, "../models/soil_model.pkl")
print("✅ Soil model (XGBoost) trained & saved")
