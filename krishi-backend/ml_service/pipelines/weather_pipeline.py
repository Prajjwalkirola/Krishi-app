from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from schemas.weather_schema import WeatherResponse
from core.logger import get_logger

logger = get_logger(__name__)

class WeatherPipeline:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.model_path = None
        self.load_model()

    def _candidate_paths(self, filename: str):
        base = Path(__file__).resolve().parents[1]
        return [
            base / "models" / filename,
            base.parent / "models" / filename,
        ]

    def load_model(self):
        """Load weather model and optional scaler from known model directories."""
        for path in self._candidate_paths("weather_model.pkl"):
            if path.exists():
                try:
                    self.model = joblib.load(path)
                    self.model_path = str(path)
                    logger.info(f"Weather model loaded successfully from {path}")
                    break
                except Exception as e:
                    logger.error(f"Failed to load weather model from {path}: {e}")

        for path in self._candidate_paths("weather_scaler.pkl"):
            if path.exists():
                try:
                    self.scaler = joblib.load(path)
                    logger.info(f"Weather scaler loaded from {path}")
                    break
                except Exception as e:
                    logger.warning(f"Failed to load weather scaler from {path}: {e}")

        if self.model is None:
            logger.warning("No valid weather model found. Using fallback predictions.")

    def preprocess_input(self, weather_data: dict):
        """Preprocess weather input data for model prediction."""
        try:
            normalized_input = {
                'temperature': float(weather_data.get('temperature', 0) or 0),
                'humidity': float(weather_data.get('humidity', 0) or 0),
                'rainfall': float(weather_data.get('rainfall', 0) or 0),
                'wind_speed': float(weather_data.get('wind_speed', 0) or 0),
                'pressure': float(weather_data.get('pressure', 0) or 0),
            }

            model_features = list(getattr(self.model, "feature_names_in_", [])) if self.model is not None else []
            features = model_features or ['temperature', 'humidity', 'rainfall', 'wind_speed', 'pressure']
            row = [normalized_input.get(f, 0.0) for f in features]
            df = pd.DataFrame([row], columns=features)

            processed_data = df
            if self.scaler is not None:
                scaler_features = list(getattr(self.scaler, "feature_names_in_", []))
                if not scaler_features or scaler_features == features:
                    processed_data = self.scaler.transform(df)

            return processed_data, normalized_input
        except Exception as e:
            logger.error(f"Error preprocessing weather data: {e}")
            raise ValueError("Invalid weather data format")

    def _infer_condition(self, model_output, proba=None) -> str:
        if proba is not None and hasattr(self.model, "classes_"):
            idx = int(np.argmax(proba))
            label = self.model.classes_[idx]
            try:
                label_num = int(label)
                return {0: "Clear", 1: "Cloudy", 2: "Rainy", 3: "Stormy"}.get(label_num, "Cloudy")
            except Exception:
                return str(label)
        if isinstance(model_output, str):
            return model_output
        try:
            val = float(model_output)
            if val > 20:
                return "Rainy"
            if val > 10:
                return "Cloudy"
            return "Sunny"
        except Exception:
            return "Cloudy"

    def predict(self, processed_data: np.ndarray, normalized_input: dict) -> dict:
        """Run model prediction on preprocessed data."""
        if self.model is None:
            # Mock prediction for development
            return {
                'temperature': normalized_input['temperature'] or 28.5,
                'humidity': normalized_input['humidity'] or 65.0,
                'rainfall': normalized_input['rainfall'] or 12.3,
                'wind_speed': normalized_input['wind_speed'] or 8.2,
                'pressure': normalized_input['pressure'] or 1013.2,
                'weather_condition': 'Partly Cloudy'
            }

        try:
            prediction = self.model.predict(processed_data)[0]
            proba = None
            if hasattr(self.model, "predict_proba"):
                try:
                    proba = self.model.predict_proba(processed_data)[0]
                except Exception:
                    proba = None
            condition = self._infer_condition(prediction, proba)

            return {
                # Preserve physical values from input features; model contributes condition/risk signal.
                'temperature': float(normalized_input['temperature']),
                'humidity': float(normalized_input['humidity']),
                'rainfall': float(normalized_input['rainfall']),
                'wind_speed': float(normalized_input['wind_speed']),
                'pressure': float(normalized_input['pressure']),
                'weather_condition': condition
            }
        except Exception as e:
            logger.error(f"Error during weather prediction: {e}")
            raise RuntimeError("Prediction failed")

    def postprocess_output(self, prediction_result: dict) -> WeatherResponse:
        """Postprocess model output into structured response."""
        return WeatherResponse(
            temperature=prediction_result['temperature'],
            humidity=prediction_result['humidity'],
            rainfall=prediction_result['rainfall'],
            wind_speed=prediction_result['wind_speed'],
            pressure=prediction_result['pressure'],
            weather_condition=prediction_result['weather_condition']
        )

    def run_pipeline(self, weather_data: dict) -> WeatherResponse:
        """Execute the complete weather prediction pipeline."""
        logger.info("Starting weather prediction pipeline")
        processed_data, normalized_input = self.preprocess_input(weather_data)
        prediction = self.predict(processed_data, normalized_input)
        response = self.postprocess_output(prediction)
        logger.info("Weather prediction pipeline completed")
        return response
