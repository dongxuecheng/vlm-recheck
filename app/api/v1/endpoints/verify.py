"""Verification endpoint for image-task matching."""

from fastapi import APIRouter, HTTPException, Form
from pydantic import BaseModel, Field
from loguru import logger
from app.schemas.response import VerifyResponse
from app.services.verification import verify_image_task
from app.exceptions import VLMServiceError

router = APIRouter()


class VerifyRequest(BaseModel):
    """Verification request model."""

    image: str = Field(..., description="Base64-encoded image data")
    task_name: str = Field(..., description="Task identifier from config.yaml")


@router.post(
    "/verify", response_model=VerifyResponse, summary="Verify image-task match"
)
async def verify(request: VerifyRequest) -> VerifyResponse:
    """
    Verify if an image matches the given task using VLM.

    This endpoint receives a base64-encoded image and task name,
    then uses the Qwen3-VL model to determine if the image content matches the task.

    Args:
        request: Verification request with base64 image and task_name

    Returns:
        VerifyResponse with match result, reason, and processing time

    Raises:
        HTTPException: If validation fails or VLM service is unavailable
    """
    try:
        logger.info(f"Received verification request for task: {request.task_name}")
        result = await verify_image_task(request.image, request.task_name)
        return result

    except VLMServiceError as e:
        logger.error(f"VLM service error: {str(e)}")
        raise HTTPException(
            status_code=503,
            detail="VLM service is currently unavailable. Please try again later.",
        )

    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        logger.error(f"Unexpected error during verification: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during verification.",
        )
