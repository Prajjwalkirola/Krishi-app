import base64
import cv2
import numpy as np
from typing import Tuple, Optional
from PIL import Image
import io
from core.logger import setup_logger

logger = setup_logger()


def preprocess_image(image_input) -> Optional[np.ndarray]:
    """
    Preprocess image for MobileNetV2 (224x224, RGB, normalized for ImageNet).
    Accepts bytes or np.ndarray.
    """
    try:
        if isinstance(image_input, bytes):
            pil = Image.open(io.BytesIO(image_input)).convert("RGB")
            img = np.array(pil)
        else:
            img = image_input
            if len(img.shape) == 2:
                img = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
            elif img.shape[2] == 4:
                img = cv2.cvtColor(img, cv2.COLOR_RGBA2RGB)
        img = cv2.resize(img, (224, 224))
        img = img.astype(np.float32) / 127.5 - 1.0  # MobileNetV2 normalization
        return img
    except Exception as e:
        logger.error(f"preprocess_image error: {e}")
        return None


class ImageProcessor:
    def __init__(self):
        self.max_size = (1024, 1024)  # Max dimensions for processing
        self.target_size = (224, 224)  # Standard size for ML models

    def decode_base64_image(self, base64_string: str) -> Optional[np.ndarray]:
        """
        Decode base64 string to OpenCV image array
        """
        try:
            # Remove data URL prefix if present
            if ',' in base64_string:
                base64_string = base64_string.split(',')[1]

            # Decode base64
            image_data = base64.b64decode(base64_string)

            # Convert to PIL Image first
            pil_image = Image.open(io.BytesIO(image_data))

            # Convert to RGB if necessary
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')

            # Convert to numpy array
            image_array = np.array(pil_image)

            # Convert RGB to BGR for OpenCV
            image_array = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)

            logger.info("Successfully decoded base64 image")
            return image_array

        except Exception as e:
            logger.error(f"Error decoding base64 image: {str(e)}")
            return None

    def preprocess_image(self, image: np.ndarray) -> Optional[np.ndarray]:
        """
        Preprocess image for ML model input with proper normalization
        """
        try:
            if image is None:
                return None

            # Convert BGR to RGB (OpenCV uses BGR)
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

            # Resize to target size (224x224 for MobileNet/ResNet)
            image_resized = cv2.resize(image_rgb, self.target_size, interpolation=cv2.INTER_AREA)

            # Normalize to [-1, 1] for MobileNetV2 or [0, 1] for other models
            # Using ImageNet preprocessing: (pixel - mean) / std
            image_normalized = image_resized.astype(np.float32)
            image_normalized = (image_normalized / 127.5) - 1.0  # Scale to [-1, 1]

            logger.info(f"Preprocessed image shape: {image_normalized.shape}, range: [{image_normalized.min():.2f}, {image_normalized.max():.2f}]")
            return image_normalized

        except Exception as e:
            logger.error(f"Error preprocessing image: {str(e)}")
            return None

    def _resize_image(self, image: np.ndarray, max_size: Tuple[int, int]) -> np.ndarray:
        """
        Resize image while maintaining aspect ratio
        """
        height, width = image.shape[:2]
        max_width, max_height = max_size

        # Calculate scaling factor
        scale = min(max_width / width, max_height / height)

        if scale < 1.0:
            new_width = int(width * scale)
            new_height = int(height * scale)
            image = cv2.resize(image, (new_width, new_height))

        return image

    def extract_features(self, image: np.ndarray) -> Optional[np.ndarray]:
        """
        Extract basic features from image (placeholder for advanced feature extraction)
        """
        try:
            if image is None:
                return None

            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

            # Calculate basic statistics
            features = [
                np.mean(gray),  # Mean intensity
                np.std(gray),   # Standard deviation
                np.min(gray),   # Min intensity
                np.max(gray),   # Max intensity
            ]

            # Add color features
            for channel in cv2.split(image):
                features.extend([
                    np.mean(channel),
                    np.std(channel)
                ])

            return np.array(features)

        except Exception as e:
            logger.error(f"Error extracting features: {str(e)}")
            return None

    def calculate_affected_area(self, image: np.ndarray) -> float:
        """
        Calculate percentage of affected area (simplified version)
        """
        try:
            if image is None:
                return 0.0

            # Convert to HSV for better disease detection
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

            # Define range for diseased areas (yellow/brown spots)
            lower_disease = np.array([5, 50, 50])
            upper_disease = np.array([30, 255, 255])

            # Create mask
            mask = cv2.inRange(hsv, lower_disease, upper_disease)

            # Calculate percentage
            total_pixels = image.shape[0] * image.shape[1]
            affected_pixels = cv2.countNonZero(mask)

            percentage = (affected_pixels / total_pixels) * 100

            return round(percentage, 2)

        except Exception as e:
            logger.error(f"Error calculating affected area: {str(e)}")
            return 0.0
