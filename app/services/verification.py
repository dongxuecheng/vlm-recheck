"""Verification service for image-task matching."""

import asyncio
import time
import base64
from datetime import datetime
from pathlib import Path
from loguru import logger
from app.clients import vlm_client
from app.config import get_settings
from app.schemas.response import VerifyResponse, VerificationResult
from app.utils.task_config import get_task_config

# Semaphore for concurrency control
settings = get_settings()
task_config = get_task_config()
request_semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT_REQUESTS)


def save_image(image_b64: str, task_name: str) -> str:
    """
    Save image to task-specific daily folder.

    Args:
        image_b64: Base64-encoded image data
        task_name: Task identifier

    Returns:
        Saved file path
    """
    # Decode base64
    image_bytes = base64.b64decode(image_b64)

    # Create folder structure: images/{task_name}/{date}/
    today = datetime.now().strftime("%Y-%m-%d")
    save_dir = Path(f"/app/images/{task_name}/{today}")
    save_dir.mkdir(parents=True, exist_ok=True)

    # Generate unique filename with timestamp
    timestamp = datetime.now().strftime("%H%M%S_%f")
    save_path = save_dir / f"{timestamp}.jpg"

    # Save image
    save_path.write_bytes(image_bytes)

    return str(save_path)


async def verify_image_task(image_b64: str, task_name: str) -> VerifyResponse:
    """
    Verify if an image matches the given task using VLM.

    Args:
        image_b64: Base64-encoded image data
        task_name: Task identifier from config.yaml

    Returns:
        VerifyResponse with match result, reason, and processing time

    Raises:
        ValueError: If task_name not found in config
        Exception: If VLM service fails or returns invalid data
    """
    start_time = time.perf_counter()

    # Get task configuration
    prompt = task_config.get_prompt(task_name)
    task_display_name = task_config.get_task_name(task_name)

    logger.info(f"Starting verification for task: {task_display_name}")

    async with request_semaphore:
        try:
            # Save image to task-specific daily folder
            image_path = save_image(image_b64, task_name)
            logger.info(f"Image saved: {image_path}")

            # Prepare messages with image
            messages = [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"},
                        },
                    ],
                }
            ]

            # Call VLM with guided JSON output
            logger.debug(f"Calling VLM service at {settings.VLM_BASE_URL}")
            response = await vlm_client.client.chat.completions.create(
                model=settings.VLM_MODEL_NAME,
                messages=messages,
                extra_body={
                    "guided_json": VerificationResult.model_json_schema(),
                },
                temperature=0,
                max_tokens=512,
            )

            # Parse structured output
            content = response.choices[0].message.content
            result = VerificationResult.model_validate_json(content)

            # Log complete verification result
            logger.info(
                f"Verification completed | "
                f"Task: {task_display_name} | "
                f"Image: {image_path} | "
                f"Match: {result.match} | "
                f"Reason: {result.reason}"
            )

        except Exception as e:
            logger.error(f"Verification failed: {str(e)}")
            raise

    processing_time = time.perf_counter() - start_time

    return VerifyResponse(
        match=result.match,
        reason=result.reason,
        processing_time=round(processing_time, 3),
    )
