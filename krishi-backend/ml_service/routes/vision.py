import base64

from fastapi import APIRouter, HTTPException

from core.logger import get_logger
from schemas.vision_schema import BoundingBox, VisionRequest, VisionResponse
from services.crop_vision_service import CropVisionService

logger = get_logger(__name__)
router = APIRouter()
vision_service = CropVisionService()


@router.post("/analyze-frame", response_model=VisionResponse)
async def analyze_frame(request: VisionRequest) -> VisionResponse:
    try:
        image_bytes = base64.b64decode(request.image_data, validate=True)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid base64 image payload")

    try:
        result = vision_service.analyze_frame(
            image_bytes=image_bytes,
            session_id=request.session_id,
            frame_index=request.frame_index,
        )
        boxes = [
            BoundingBox(x=b[0], y=b[1], width=b[2], height=b[3])
            for b in result.get("tracked_regions", [])
        ]
        return VisionResponse(
            is_crop_image=result["is_crop_image"],
            crop_probability=result["crop_probability"],
            health_score=result["health_score"],
            quality_score=result["quality_score"],
            leaf_coverage=result["leaf_coverage"],
            blur_score=result["blur_score"],
            brightness=result["brightness"],
            tracked_regions=boxes,
            recommendation=result["recommendation"],
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        logger.error("Vision analysis failed: %s", exc)
        raise HTTPException(status_code=500, detail="Vision analysis failed")
