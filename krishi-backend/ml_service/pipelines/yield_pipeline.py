from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from schemas.yield_schema import YieldResponse
from core.logger import get_logger

logger = get_logger(__name__)

class YieldPipeline:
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
        """Load yield model and optional scaler from known model directories."""
        for path in self._candidate_paths("yield_model.pkl"):
            if path.exists():
                try:
                    self.model = joblib.load(path)
                    self.model_path = str(path)
                    logger.info(f"Yield model loaded successfully from {path}")
                    break
                except Exception as e:
                    logger.error(f"Failed to load yield model from {path}: {e}")

        for path in self._candidate_paths("yield_scaler.pkl"):
            if path.exists():
                try:
                    self.scaler = joblib.load(path)
                    logger.info(f"Yield scaler loaded from {path}")
                    break
                except Exception as e:
                    logger.warning(f"Failed to load yield scaler from {path}: {e}")

        if self.model is None:
            logger.warning("No valid yield model found. Using fallback predictions.")

    def preprocess_input(self, yield_data: dict):
        """Preprocess yield input data for model prediction."""
        try:
            # Encode crop_type (simple label encoding for backward compatibility)
            crop_mapping = {'rice': 0, 'wheat': 1, 'maize': 2, 'cotton': 3, 'sugarcane': 4}
            crop_type = str(yield_data.get('crop_type', 'rice')).lower()

            normalized_input = {
                'crop_type': float(crop_mapping.get(crop_type, 0)),
                'temperature': float(yield_data.get('temperature', 25) or 25),
                'humidity': float(yield_data.get('humidity', 60) or 60),
                'rainfall': float(yield_data.get('rainfall', 0) or 0),
                'soil_N': float(yield_data.get('soil_N', 0) or 0),
                'soil_P': float(yield_data.get('soil_P', 0) or 0),
                'soil_K': float(yield_data.get('soil_K', 0) or 0),
                'soil_pH': float(yield_data.get('soil_pH', 6.8) or 6.8),
            }

            model_features = [str(f) for f in getattr(self.model, "feature_names_in_", [])] if self.model is not None else []
            features = model_features or ['crop_type', 'temperature', 'humidity', 'rainfall', 'soil_N', 'soil_P', 'soil_K', 'soil_pH']
            row = [normalized_input.get(f, 0.0) for f in features]
            df = pd.DataFrame([row], columns=features).astype(float)

            processed_data = df
            if self.scaler is not None:
                scaler_features = [str(f) for f in getattr(self.scaler, "feature_names_in_", [])]
                if not scaler_features or scaler_features == features:
                    processed_data = self.scaler.transform(df)
            return processed_data
        except Exception as e:
            logger.error(f"Error preprocessing yield data: {e}")
            raise ValueError("Invalid yield data format")

    def predict(self, processed_data: np.ndarray) -> dict:
        """Run model prediction on preprocessed data."""
        if self.model is None:
            # Mock prediction for development
            return {
                'predicted_yield': 45.7,
                'yield_unit': 'tons/hectare',
                'confidence': 0.82
            }

        try:
            prediction = self.model.predict(processed_data)[0]
            # Assuming model outputs yield value
            predicted_yield = float(prediction)

            # Calculate confidence (mock - in production use prediction intervals)
            confidence = 0.85  # Placeholder

            return {
                'predicted_yield': predicted_yield,
                'yield_unit': 'tons/hectare',
                'confidence': confidence
            }
        except Exception as e:
            logger.error(f"Error during yield prediction: {e}")
            raise RuntimeError("Prediction failed")

    def postprocess_output(self, prediction_result: dict) -> YieldResponse:
        """Postprocess model output into structured response."""
        return YieldResponse(
            predicted_yield=prediction_result['predicted_yield'],
            yield_unit=prediction_result['yield_unit'],
            confidence=prediction_result['confidence']
        )

    def run_pipeline(self, yield_data: dict) -> YieldResponse:
        """Execute the complete yield prediction pipeline."""
        logger.info("Starting yield prediction pipeline")
        processed_data = self.preprocess_input(yield_data)
        prediction = self.predict(processed_data)
        response = self.postprocess_output(prediction)
        logger.info("Yield prediction pipeline completed")
        return response
