import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib
import os

os.makedirs("../models", exist_ok=True)

# Load real crop recommendation data for weather analysis
try:
    crop_data = pd.read_csv("Crop_recommendation.csv")
    print(f"Loaded {len(crop_data)} crop recommendation records for weather training")
except FileNotFoundError:
    print("Crop_recommendation.csv not found, using synthetic weather data")
    crop_data = None

if crop_data is not None and len(crop_data) > 0:
    # Use real weather data from crop recommendations
    data = crop_data.copy()

    # Create rain risk labels based on humidity, temperature, and rainfall
    # High risk: high humidity + high rainfall + moderate temperature
    conditions = [
        (data["humidity"] > 80) & (data["rainfall"] > 150) & (data["temperature"].between(20, 30)),  # High risk
        (data["humidity"] > 70) & (data["rainfall"] > 100),  # Medium risk
        (data["humidity"] > 60) & (data["rainfall"] > 50),  # Low risk
    ]
    choices = [2, 1, 0]  # 2=High risk, 1=Medium risk, 0=Low risk
    data["rain_risk"] = np.select(conditions, choices, default=0)

    # Features for weather prediction
    X = data[["temperature", "humidity", "rainfall"]]
    y = data["rain_risk"]

    print(f"Training weather model with {len(X)} real samples")
    print(f"Rain risk distribution: {y.value_counts().to_dict()}")

else:
    # Fallback to synthetic data if real data not available
    print("Using synthetic weather data for training")
    data = pd.DataFrame({
        "humidity": np.random.randint(30, 100, 500),
        "pressure": np.random.randint(980, 1050, 500),
        "wind_speed": np.random.randint(0, 30, 500),
    })

    data["rain_risk"] = np.where(
        (data["humidity"] > 70) & (data["pressure"] < 1005),
        1, 0
    )

    X = data[["humidity", "pressure", "wind_speed"]]
    y = data["rain_risk"]

# Split data for training and validation
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Scale features for better model performance
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

model = RandomForestClassifier(
    n_estimators=200,
    max_depth=10,
    random_state=42
)

model.fit(X_train_scaled, y_train)

# Evaluate model
train_score = model.score(X_train_scaled, y_train)
test_score = model.score(X_test_scaled, y_test)
print(".3f")
print(".3f")

# Save both model and scaler
joblib.dump(model, "../models/weather_model.pkl")
joblib.dump(scaler, "../models/weather_scaler.pkl")

print("✅ Weather model trained & saved with real data")
