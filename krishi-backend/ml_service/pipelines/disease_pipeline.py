import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import cv2
import numpy as np
from tensorflow.keras.models import load_model

from core.logger import get_logger
from schemas.disease_schema import DiseaseResponse
from services.genai_advisor import GenAIAdvisor
from utils.image_utils import ImageProcessor, preprocess_image

logger = get_logger(__name__)


def _env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return float(value)
    except ValueError:
        return default


class DiseasePipeline:
    def __init__(self):
        self.model = None
        self.model_type = None
        self.crop_detector = None
        self.advisor = GenAIAdvisor()
        self.image_processor = ImageProcessor()
        self.min_confidence = _env_float("DISEASE_MIN_CONFIDENCE", 0.58)
        self.healthy_min_confidence = _env_float("DISEASE_HEALTHY_MIN_CONFIDENCE", 0.50)
        self.min_crop_likelihood = _env_float("DISEASE_MIN_CROP_LIKELIHOOD", 0.10)
        self.min_crop_probability = _env_float("DISEASE_MIN_CROP_PROBABILITY", 0.30)
        self.min_blur_variance = _env_float("DISEASE_MIN_LAPLACIAN_VARIANCE", 40.0)
        self.disease_classes = self._load_disease_classes()
        self.load_model()
        self.crop_detector = self._load_crop_detector()

    def _candidate_paths(self, filename: str) -> List[Path]:
        base = Path(__file__).resolve().parents[1]
        return [
            base / "models" / filename,
            base.parent / "models" / filename,
            Path("models") / filename,
        ]

    def _load_disease_classes(self) -> List[str]:
        for path in self._candidate_paths("disease_classes.npy"):
            if not path.exists() or path.stat().st_size <= 0:
                continue
            try:
                classes = np.load(path, allow_pickle=True).tolist()
                if isinstance(classes, list) and classes:
                    return [str(item).strip() for item in classes if str(item).strip()]
            except Exception as exc:
                logger.warning("Failed to load disease classes from %s: %s", path, exc)
        return ["Healthy", "Blight", "Rust", "Powdery Mildew", "Leaf Spot"]

    def _load_torch_model(self, model_path: Path):
        import __main__
        import torch
        import torch.nn as nn
        from torchvision import models

        class DiseaseModel(nn.Module):
            def __init__(self, num_classes=3):
                super(DiseaseModel, self).__init__()
                self.model = models.resnet18(weights=None)
                self.model.fc = nn.Linear(self.model.fc.in_features, num_classes)

            def forward(self, x):
                return self.model(x)

        # Original checkpoint references "__main__.DiseaseModel"
        __main__.DiseaseModel = DiseaseModel
        model = torch.load(str(model_path), map_location="cpu", weights_only=False)
        model.eval()
        return model

    def load_model(self):
        """Load disease model from available artifacts (.h5 preferred, .pkl torch fallback)."""
        for path in self._candidate_paths("disease_model.h5"):
            if path.exists() and path.stat().st_size > 0:
                try:
                    self.model = load_model(str(path))
                    self.model_type = "keras"
                    logger.info("Disease model (keras) loaded from %s", path)
                    return
                except Exception as exc:
                    logger.error("Failed to load keras disease model from %s: %s", path, exc)

        for path in self._candidate_paths("disease_model.pkl"):
            if path.exists() and path.stat().st_size > 0:
                try:
                    self.model = self._load_torch_model(path)
                    self.model_type = "torch"
                    logger.info("Disease model (torch) loaded from %s", path)
                    return
                except Exception as exc:
                    logger.error("Failed to load torch disease model from %s: %s", path, exc)

        logger.warning("No valid disease model found. Returning safe non-diagnostic responses.")
        self.model = None
        self.model_type = None

    def _load_crop_detector(self):
        for path in self._candidate_paths("crop_detector.h5"):
            if path.exists() and path.stat().st_size > 0:
                try:
                    model = load_model(str(path))
                    logger.info("Crop detector model loaded from %s", path)
                    return model
                except Exception as exc:
                    logger.warning("Failed to load crop detector from %s: %s", path, exc)
        logger.warning("Crop detector model unavailable; using heuristic crop detection.")
        return None

    def _estimate_crop_probability(self, image_rgb: np.ndarray) -> Optional[float]:
        if self.crop_detector is None:
            return None
        try:
            resized = cv2.resize(image_rgb, (224, 224)).astype(np.float32)
            x = np.expand_dims((resized / 127.5) - 1.0, axis=0)
            pred = self.crop_detector.predict(x, verbose=0)
            if pred.ndim == 2 and pred.shape[1] == 1:
                return float(pred[0][0])
            return float(np.max(pred[0]))
        except Exception as exc:
            logger.warning("Crop detector inference failed: %s", exc)
            return None

    def _decode_image(self, image_bytes: bytes) -> np.ndarray:
        if not image_bytes or len(image_bytes) < 512:
            raise ValueError("Image payload is too small")
        raw = np.frombuffer(image_bytes, dtype=np.uint8)
        bgr = cv2.imdecode(raw, cv2.IMREAD_COLOR)
        if bgr is None:
            raise ValueError("Image decoding failed")
        return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)

    def _assess_image_quality(self, image_rgb: np.ndarray) -> Dict[str, Any]:
        height, width = image_rgb.shape[:2]
        gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
        brightness = float(np.mean(gray))
        blur_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())

        hsv = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2HSV)
        green_mask = cv2.inRange(hsv, np.array([25, 25, 20]), np.array([95, 255, 255]))
        green_ratio = float(np.count_nonzero(green_mask)) / float(green_mask.size)

        edges = cv2.Canny(gray, 70, 140)
        edge_ratio = float(np.count_nonzero(edges)) / float(edges.size)
        crop_likelihood = min(1.0, (green_ratio * 0.75) + min(edge_ratio * 4.0, 0.25))
        crop_probability = self._estimate_crop_probability(image_rgb)
        combined_crop_score = crop_likelihood if crop_probability is None else max(
            crop_likelihood * 0.7,
            float(crop_probability),
        )

        rejected_reason: Optional[str] = None
        if min(height, width) < 128:
            rejected_reason = "Image resolution is too low. Capture a closer and clearer leaf photo."
        elif brightness < 22.0:
            rejected_reason = "Image is too dark. Capture in better light."
        elif brightness > 242.0:
            rejected_reason = "Image is overexposed. Avoid direct glare."
        elif blur_var < self.min_blur_variance:
            rejected_reason = "Image is blurry. Keep camera steady and refocus on the leaf."
        elif combined_crop_score < max(self.min_crop_likelihood, self.min_crop_probability):
            rejected_reason = "Image does not appear to contain a crop leaf."

        return {
            "height": height,
            "width": width,
            "brightness": brightness,
            "blur_variance": blur_var,
            "green_ratio": green_ratio,
            "edge_ratio": edge_ratio,
            "crop_likelihood": crop_likelihood,
            "crop_probability": crop_probability,
            "combined_crop_score": combined_crop_score,
            "accepted": rejected_reason is None,
            "rejection_reason": rejected_reason,
        }

    def preprocess_input(self, image_rgb: np.ndarray) -> np.ndarray:
        """Preprocess input image for model prediction."""
        image = preprocess_image(image_rgb)
        if image is None:
            raise ValueError("Image preprocessing failed")
        return image

    def predict(self, processed_image: np.ndarray) -> Dict[str, Any]:
        """Run model prediction on preprocessed image."""
        if self.model is None:
            return {
                "model_available": False,
                "disease_index": 0,
                "confidence": 0.0,
                "predictions": [],
            }

        try:
            if self.model_type == "keras":
                predictions = self.model.predict(np.expand_dims(processed_image, axis=0), verbose=0)[0]
                disease_index = int(np.argmax(predictions))
                confidence = float(predictions[disease_index])
                return {
                    "model_available": True,
                    "disease_index": disease_index,
                    "confidence": confidence,
                    "predictions": predictions.tolist(),
                }

            if self.model_type == "torch":
                import torch

                x = torch.tensor(processed_image, dtype=torch.float32).permute(2, 0, 1).unsqueeze(0)
                with torch.no_grad():
                    logits = self.model(x)
                    probs = torch.softmax(logits, dim=1).cpu().numpy()[0]
                disease_index = int(np.argmax(probs))
                confidence = float(probs[disease_index])
                return {
                    "model_available": True,
                    "disease_index": disease_index,
                    "confidence": confidence,
                    "predictions": probs.tolist(),
                }
        except Exception as exc:
            logger.error("Error during disease prediction: %s", exc)

        return {
            "model_available": False,
            "disease_index": 0,
            "confidence": 0.0,
            "predictions": [],
        }

    @staticmethod
    def _is_healthy_label(label: str) -> bool:
        token = (label or "").strip().lower()
        return token in {"healthy", "normal", "no_disease", "no disease", "safe"}

    @staticmethod
    def _severity_from_confidence(confidence: float) -> str:
        if confidence >= 0.82:
            return "high"
        if confidence >= 0.68:
            return "medium"
        return "low"

    def _build_rejection_response(self, reason: str) -> DiseaseResponse:
        return DiseaseResponse(
            disease_detected=False,
            disease_name=None,
            confidence=0.0,
            severity="none",
            remedies=[
                "Capture one close-up photo of a single leaf.",
                "Use daylight and avoid blur.",
            ],
            precautions=["Retake photo before applying any pesticide."],
            affected_area_percentage=0.0,
            analysis_status="rejected",
            rejection_reason=reason,
            is_crop_image=False,
            ai_advice="Image quality is not suitable for diagnosis. Retake a clear crop-leaf image.",
        )

    def postprocess_output(
        self,
        prediction_result: Dict[str, Any],
        image_rgb: np.ndarray,
        crop_type: Optional[str] = None,
    ) -> DiseaseResponse:
        """Postprocess model output into structured response."""
        disease_index = int(prediction_result.get("disease_index", 0))
        confidence = float(prediction_result.get("confidence", 0.0))
        model_available = bool(prediction_result.get("model_available", False))
        classes = self.disease_classes or ["Healthy", "Unknown"]
        disease_name = classes[disease_index] if 0 <= disease_index < len(classes) else "Unknown"

        affected_area = 0.0
        try:
            bgr = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)
            affected_area = float(self.image_processor.calculate_affected_area(bgr))
        except Exception:
            affected_area = 0.0

        if not model_available:
            return DiseaseResponse(
                disease_detected=False,
                disease_name="Unknown",
                confidence=0.0,
                severity="none",
                remedies=["Disease model unavailable. Please contact support and retry later."],
                precautions=["Do not apply heavy pesticide without field verification."],
                affected_area_percentage=affected_area,
                analysis_status="model_unavailable",
                rejection_reason="Disease model is not loaded",
                is_crop_image=True,
                ai_advice="Model service is temporarily unavailable for disease diagnosis.",
            )

        if confidence < self.min_confidence:
            return DiseaseResponse(
                disease_detected=False,
                disease_name="Unknown",
                confidence=confidence,
                severity="none",
                remedies=["Retake image with closer leaf framing and better light."],
                precautions=["Cross-check symptoms manually before treatment."],
                affected_area_percentage=affected_area,
                analysis_status="low_confidence",
                rejection_reason="Prediction confidence is too low for reliable diagnosis",
                is_crop_image=True,
                ai_advice="I am not confident with this image. Please capture a sharper leaf photo.",
            )

        healthy = self._is_healthy_label(disease_name)
        if healthy and confidence >= self.healthy_min_confidence:
            return DiseaseResponse(
                disease_detected=False,
                disease_name="Healthy",
                confidence=confidence,
                severity="none",
                remedies=["Maintain current nutrient and irrigation schedule."],
                precautions=["Continue weekly crop monitoring."],
                affected_area_percentage=affected_area,
                analysis_status="ok",
                rejection_reason=None,
                is_crop_image=True,
                ai_advice="Crop appears healthy. Continue preventive care and periodic scouting.",
            )

        severity = self._severity_from_confidence(confidence)
        advice_context = {
            "disease": disease_name,
            "crop_type": crop_type,
            "severity": severity,
            "confidence": round(confidence, 4),
        }
        ai_advice = self.advisor.get_advice(advice_context)
        remedies = [
            "Remove severely affected leaves from the field.",
            "Use crop-specific fungicide or pesticide per label dose.",
            "Recheck symptoms after 3-4 days.",
        ]
        precautions = [
            "Spray in calm weather and avoid overdose.",
            "Use protective gear while spraying.",
            "Avoid mixing multiple chemicals without expert advice.",
        ]

        return DiseaseResponse(
            disease_detected=True,
            disease_name=disease_name,
            confidence=confidence,
            severity=severity,
            remedies=remedies,
            precautions=precautions,
            affected_area_percentage=affected_area,
            analysis_status="ok",
            rejection_reason=None,
            is_crop_image=True,
            ai_advice=ai_advice,
        )

    def run_pipeline(self, image_bytes: bytes, crop_type: Optional[str] = None) -> DiseaseResponse:
        """Execute the complete disease detection pipeline."""
        logger.info("Starting disease detection pipeline")
        try:
            image_rgb = self._decode_image(image_bytes)
            quality = self._assess_image_quality(image_rgb)
            if not quality.get("accepted", False):
                reason = str(quality.get("rejection_reason") or "Invalid image quality")
                logger.info("Disease image rejected: %s", reason)
                return self._build_rejection_response(reason)

            processed_image = self.preprocess_input(image_rgb)
            prediction = self.predict(processed_image)
            response = self.postprocess_output(prediction, image_rgb, crop_type)
            logger.info(
                "Disease detection completed (status=%s, disease=%s, confidence=%.3f)",
                response.analysis_status or "unknown",
                response.disease_name or "none",
                response.confidence,
            )
            return response
        except ValueError as exc:
            logger.warning("Disease pipeline validation error: %s", exc)
            return self._build_rejection_response(str(exc))
        except Exception as exc:
            logger.error("Disease detection pipeline failed: %s", exc)
            return DiseaseResponse(
                disease_detected=False,
                disease_name="Unknown",
                confidence=0.0,
                severity="none",
                remedies=["Retry after a few minutes."],
                precautions=["Do not take treatment action based on failed analysis."],
                affected_area_percentage=0.0,
                analysis_status="model_unavailable",
                rejection_reason="Disease pipeline internal failure",
                is_crop_image=None,
                ai_advice="Disease analysis service is temporarily unavailable.",
            )
