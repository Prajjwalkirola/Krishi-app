from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from schemas.soil_schema import SoilResponse
from core.logger import get_logger

logger = get_logger(__name__)

class SoilPipeline:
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
        """Load soil model and optional scaler from known model directories."""
        for path in self._candidate_paths("soil_model.pkl"):
            if path.exists():
                try:
                    self.model = joblib.load(path)
                    self.model_path = str(path)
                    logger.info(f"Soil model loaded successfully from {path}")
                    break
                except Exception as e:
                    logger.error(f"Failed to load soil model from {path}: {e}")

        for path in self._candidate_paths("soil_scaler.pkl"):
            if path.exists():
                try:
                    self.scaler = joblib.load(path)
                    logger.info(f"Soil scaler loaded from {path}")
                    break
                except Exception as e:
                    logger.warning(f"Failed to load soil scaler from {path}: {e}")

        if self.model is None:
            logger.warning("No valid soil model found. Using fallback predictions.")

    def preprocess_input(self, soil_data: dict):
        """Preprocess soil input data for model prediction."""
        try:
            normalized_input = {
                'N': float(soil_data.get('N', soil_data.get('nitrogen', 0)) or 0),
                'P': float(soil_data.get('P', soil_data.get('phosphorus', 0)) or 0),
                'K': float(soil_data.get('K', soil_data.get('potassium', 0)) or 0),
                'pH': float(soil_data.get('pH', soil_data.get('ph', 7)) or 7),
                'temperature': float(soil_data.get('temperature', 25) or 25),
                'humidity': float(soil_data.get('humidity', 60) or 60),
                'rainfall': float(soil_data.get('rainfall', 0) or 0),
                'moisture': float(soil_data.get('moisture', soil_data.get('humidity', 60)) or 60),
                'nitrogen': float(soil_data.get('nitrogen', soil_data.get('N', 0)) or 0),
                'ph': float(soil_data.get('ph', soil_data.get('pH', 7)) or 7),
            }

            model_features = list(getattr(self.model, "feature_names_in_", [])) if self.model is not None else []
            features = model_features or ['N', 'P', 'K', 'pH', 'temperature', 'humidity', 'rainfall']
            data = [normalized_input.get(str(f), 0.0) for f in features]
            df = pd.DataFrame([data], columns=[str(f) for f in features])

            processed_data = df
            if self.scaler is not None:
                scaler_features = [str(f) for f in getattr(self.scaler, "feature_names_in_", [])]
                if not scaler_features or scaler_features == [str(f) for f in features]:
                    processed_data = self.scaler.transform(df)
            return processed_data, normalized_input
        except Exception as e:
            logger.error(f"Error preprocessing soil data: {e}")
            raise ValueError("Invalid soil data format")

    def predict(self, processed_data: np.ndarray, normalized_input: dict) -> dict:
        """Run model prediction on preprocessed data."""
        if self.model is None:
            # Mock prediction for development
            return {
                'soil_health_score': 75.5,
                'fertility_class': 'Medium',
                'recommendations': ['Add organic matter', 'Balance pH'],
                'confidence': 0.7
            }

        try:
            prediction = self.model.predict(processed_data)[0]
            confidence = None
            fertility_class = None

            if hasattr(self.model, "predict_proba"):
                proba = self.model.predict_proba(processed_data)[0]
                idx = int(np.argmax(proba))
                confidence = float(proba[idx])
                if hasattr(self.model, "classes_"):
                    fertility_class = str(self.model.classes_[idx]).capitalize()
                else:
                    fertility_class = ['Low', 'Medium', 'High'][min(idx, 2)]
            else:
                try:
                    pred_num = float(prediction)
                    if pred_num > 1.5:
                        fertility_class = 'High'
                    elif pred_num > 0.5:
                        fertility_class = 'Medium'
                    else:
                        fertility_class = 'Low'
                except Exception:
                    fertility_class = str(prediction).capitalize()

            if fertility_class not in {'Low', 'Medium', 'High'}:
                fertility_class = 'Medium'

            score_map = {'Low': 45.0, 'Medium': 70.0, 'High': 88.0}
            soil_health_score = score_map[fertility_class]

            return {
                'soil_health_score': soil_health_score,
                'fertility_class': fertility_class,
                'recommendations': self._generate_recommendations(fertility_class),
                'confidence': confidence or 0.75
            }
        except Exception as e:
            logger.error(f"Error during soil prediction: {e}")
            raise RuntimeError("Prediction failed")

    def postprocess_output(self, prediction_result: dict) -> SoilResponse:
        """Postprocess model output into structured response."""
        return SoilResponse(
            soil_health_score=prediction_result['soil_health_score'],
            fertility_class=prediction_result['fertility_class'],
            recommendations=prediction_result['recommendations'],
            confidence=prediction_result.get('confidence')
        )

    def _generate_recommendations(self, fertility_class: str) -> list:
        """Generate soil improvement recommendations based on fertility class."""
        recommendations = {
            'Low': ['Add organic compost', 'Test soil pH and adjust', 'Use balanced NPK fertilizers'],
            'Medium': ['Maintain organic matter', 'Monitor nutrient levels', 'Crop rotation'],
            'High': ['Continue good practices', 'Prevent nutrient leaching', 'Sustainable farming']
        }
        return recommendations.get(fertility_class, [])

    def run_pipeline(self, soil_data: dict) -> SoilResponse:
        """Execute the complete soil analysis pipeline."""
        logger.info("Starting soil analysis pipeline")
        processed_data, normalized_input = self.preprocess_input(soil_data)
        prediction = self.predict(processed_data, normalized_input)
        response = self.postprocess_output(prediction)
        logger.info("Soil analysis pipeline completed")
        return response
