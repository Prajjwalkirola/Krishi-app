from fastapi import APIRouter, HTTPException

from core.logger import get_logger
from schemas.task_plan_schema import TaskPlanRequest, TaskPlanResponse
from services.task_planner_service import build_task_plan

router = APIRouter()
logger = get_logger(__name__)


@router.post("/plan", response_model=TaskPlanResponse)
async def plan_crop_tasks(request: TaskPlanRequest) -> TaskPlanResponse:
    """
    Predict crop task schedule using weather, soil, and yield ML signals.
    Returns task timing for irrigation, fertilizer, pesticide, and harvest.
    """
    try:
        return build_task_plan(request)
    except Exception as exc:
        logger.error(f"Task planning failed: {exc}")
        raise HTTPException(status_code=500, detail="Task planning failed")
