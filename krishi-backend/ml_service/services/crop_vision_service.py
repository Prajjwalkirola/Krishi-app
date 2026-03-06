import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from tensorflow.keras.models import load_model

from core.logger import get_logger

logger = get_logger(__name__)


def _env_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return float(raw)
    except ValueError:
        return default


class CropVisionService:
    """
    Lightweight CV service for:
    - crop vs non-crop screening
    - frame-level crop region tracking
    - image quality and health scoring
    """

    def __init__(self) -> None:
        self._crop_detector = self._load_crop_detector()
        self._sessions: Dict[str, Dict[str, List[Tuple[int, int, int, int]]]] = {}
        self.min_crop_probability = _env_float("VISION_MIN_CROP_PROBABILITY", 0.35)

    def _candidate_paths(self, filename: str) -> List[Path]:
        base = Path(__file__).resolve().parents[1]
        return [
            base / "models" / filename,
            base.parent / "models" / filename,
            Path("models") / filename,
        ]

    def _load_crop_detector(self):
        for path in self._candidate_paths("crop_detector.h5"):
            if not path.exists() or path.stat().st_size <= 0:
                continue
            try:
                model = load_model(str(path))
                logger.info("Crop detector model loaded from %s", path)
                return model
            except Exception as exc:
                logger.warning("Failed to load crop detector at %s: %s", path, exc)
        logger.warning("Crop detector model not found; using heuristic crop detection.")
        return None

    @staticmethod
    def decode_image(image_bytes: bytes) -> np.ndarray:
        if not image_bytes or len(image_bytes) < 512:
            raise ValueError("Image payload is too small")
        arr = np.frombuffer(image_bytes, dtype=np.uint8)
        bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if bgr is None:
            raise ValueError("Image decoding failed")
        return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)

    @staticmethod
    def _green_leaf_mask(image_rgb: np.ndarray) -> np.ndarray:
        hsv = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2HSV)
        # Wide range to include leaves at different maturity stages.
        return cv2.inRange(hsv, np.array([20, 25, 20]), np.array([100, 255, 255]))

    @staticmethod
    def _disease_spot_mask(image_rgb: np.ndarray) -> np.ndarray:
        hsv = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2HSV)
        # Yellow/brown range often associated with stress spots.
        return cv2.inRange(hsv, np.array([5, 35, 20]), np.array([30, 255, 255]))

    def _model_crop_probability(self, image_rgb: np.ndarray) -> Optional[float]:
        if self._crop_detector is None:
            return None
        try:
            resized = cv2.resize(image_rgb, (224, 224)).astype(np.float32)
            x = np.expand_dims((resized / 127.5) - 1.0, axis=0)
            pred = self._crop_detector.predict(x, verbose=0)
            prob = float(pred[0][0]) if pred.ndim == 2 and pred.shape[1] == 1 else float(np.max(pred[0]))
            return max(0.0, min(1.0, prob))
        except Exception as exc:
            logger.warning("Crop detector inference failed: %s", exc)
            return None

    def _track_regions(
        self,
        image_rgb: np.ndarray,
        session_id: Optional[str],
        frame_index: Optional[int],
    ) -> List[Tuple[int, int, int, int]]:
        mask = self._green_leaf_mask(image_rgb)
        kernel = np.ones((5, 5), np.uint8)
        cleaned = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        boxes: List[Tuple[int, int, int, int]] = []
        min_area = max(600, int(image_rgb.shape[0] * image_rgb.shape[1] * 0.005))
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < min_area:
                continue
            x, y, w, h = cv2.boundingRect(contour)
            boxes.append((int(x), int(y), int(w), int(h)))

        boxes.sort(key=lambda b: b[2] * b[3], reverse=True)
        boxes = boxes[:5]

        if session_id:
            session = self._sessions.setdefault(session_id, {"last_boxes": []})
            session["last_boxes"] = boxes
            session["last_frame"] = [frame_index] if frame_index is not None else []
        return boxes

    def analyze_frame(
        self,
        image_bytes: bytes,
        session_id: Optional[str] = None,
        frame_index: Optional[int] = None,
    ) -> Dict:
        image_rgb = self.decode_image(image_bytes)
        gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)

        blur_score = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        brightness = float(np.mean(gray))

        leaf_mask = self._green_leaf_mask(image_rgb)
        leaf_coverage = float(np.count_nonzero(leaf_mask)) / float(leaf_mask.size)

        spot_mask = self._disease_spot_mask(image_rgb)
        spot_coverage = float(np.count_nonzero(spot_mask)) / float(spot_mask.size)

        heuristic_crop_prob = min(1.0, (leaf_coverage * 1.4) + min(blur_score / 250.0, 0.25))
        model_crop_prob = self._model_crop_probability(image_rgb)
        crop_probability = model_crop_prob if model_crop_prob is not None else heuristic_crop_prob
        crop_probability = max(crop_probability, heuristic_crop_prob * 0.8)
        is_crop_image = crop_probability >= self.min_crop_probability

        # Health score: high green coverage + low spot coverage + acceptable quality.
        blur_component = min(1.0, blur_score / 180.0)
        light_penalty = 0.0
        if brightness < 30 or brightness > 235:
            light_penalty = 0.18
        health_score = max(
            0.0,
            min(1.0, (leaf_coverage * 1.2) + (blur_component * 0.2) - (spot_coverage * 1.6) - light_penalty),
        )
        quality_score = max(
            0.0,
            min(1.0, (blur_component * 0.55) + (1.0 - min(abs(brightness - 128.0) / 170.0, 1.0)) * 0.45),
        )

        regions = self._track_regions(image_rgb, session_id=session_id, frame_index=frame_index)
        if not is_crop_image:
            recommendation = "Capture a closer crop-leaf photo; avoid soil/background-only images."
        elif quality_score < 0.45:
            recommendation = "Image quality is low. Improve focus and natural lighting."
        elif health_score < 0.45:
            recommendation = "Possible stress detected. Run disease diagnosis and verify in field."
        else:
            recommendation = "Crop frame quality is acceptable for disease/health analysis."

        return {
            "is_crop_image": bool(is_crop_image),
            "crop_probability": float(crop_probability),
            "health_score": float(health_score),
            "quality_score": float(quality_score),
            "leaf_coverage": float(leaf_coverage),
            "blur_score": float(blur_score),
            "brightness": float(brightness),
            "tracked_regions": regions,
            "recommendation": recommendation,
        }
