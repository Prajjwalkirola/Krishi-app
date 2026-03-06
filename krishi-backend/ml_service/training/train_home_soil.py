"""
Training script for Home Soil Test ML model (optional augmentation).
The primary analysis uses rule-based logic in home_soil_analyzer.py.
This script trains a RandomForest regressor to predict soil_health_score
from home test inputs - useful for future refinements with more data.
"""
import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
import joblib

os.makedirs("../models", exist_ok=True)

# Encode categorical levels
NUTRIENT_MAP = {"low": 0, "medium": 1, "high": 2}
TEXTURE_MAP = {"clay": 0, "sandy": 1, "loamy": 2, "silty": 3}
MOISTURE_MAP = {"dry": 0, "moist": 1, "wet": 2}

# Generate synthetic training data (real data would come from farmer submissions)
np.random.seed(42)
n_samples = 2000

ph = np.random.uniform(4.0, 9.5, n_samples)
nitrogen = np.random.choice([0, 1, 2], n_samples, p=[0.3, 0.4, 0.3])
phosphorus = np.random.choice([0, 1, 2], n_samples, p=[0.25, 0.5, 0.25])
potassium = np.random.choice([0, 1, 2], n_samples, p=[0.3, 0.4, 0.3])
texture = np.random.choice([0, 1, 2, 3], n_samples, p=[0.2, 0.25, 0.35, 0.2])
moisture = np.random.choice([0, 1, 2], n_samples, p=[0.3, 0.5, 0.2])

# Target: soil health score (rule-based formula)
ph_score = np.where(ph < 5, 25, np.where(ph < 6, 55, np.where(ph <= 7.5, 95, np.where(ph <= 8.5, 60, 30))))
npk_score = (nitrogen * 32 + 30) + (phosphorus * 32 + 30) + (potassium * 32 + 30)
npk_avg = npk_score / 3
texture_score = np.array([60, 50, 90, 75])[texture]
moisture_score = np.array([60, 90, 70])[moisture]

soil_health = 0.25 * ph_score + 0.4 * npk_avg + 0.2 * texture_score + 0.15 * moisture_score
soil_health = np.clip(soil_health + np.random.normal(0, 5, n_samples), 0, 100)

X = np.column_stack([ph, nitrogen, phosphorus, potassium, texture, moisture])
y = soil_health

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42)
model.fit(X_train, y_train)

train_score = model.score(X_train, y_train)
test_score = model.score(X_test, y_test)
print(f"Train R²: {train_score:.3f}, Test R²: {test_score:.3f}")

joblib.dump(model, "../models/home_soil_model.pkl")
print("✅ Home soil model saved to models/home_soil_model.pkl")
