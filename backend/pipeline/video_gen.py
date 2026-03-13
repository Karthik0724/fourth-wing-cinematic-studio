# backend/pipeline/video_gen.py
# Calls Wan2.1-I2V via HuggingFace Spaces using gradio_client.
# Falls back to CogVideoX-5B if Wan2.1 fails.
#
# ⚠️  IMPORTANT: HF Spaces have a GPU queue. Each call may take 3–8 minutes
#     at peak times. Run this in batch mode via Colab Pro overnight.
#     NEVER attempt live video generation during a demo presentation.

import asyncio
import shutil
from gradio_client import Client, handle_file

from config import settings
from utils.logger import get_logger
from utils.retry import with_retry

logger = get_logger("video_gen")


@with_retry(max_attempts=2, wait_seconds=30)
async def generate_video_wan21(image_path: str, prompt: str, output_path: str) -> str:
    """
    Calls Wan2.1-I2V-14B on HuggingFace Spaces.
    Blocks until Space returns a result (can be several minutes).
    Returns path to generated mp4.
    """
    logger.info("video_gen_start", model="wan21", image=image_path)
    loop = asyncio.get_event_loop()

    def _sync_call():
        client = Client(settings.wan21_space)
        result = client.predict(
            image=handle_file(image_path),
            prompt=prompt,
            negative_prompt="blurry, distorted, scary, violent, dark, disturbing, nightmare",
            num_inference_steps=30,
            guidance_scale=5.0,
            api_name="/generate",
        )
        return result

    result_path = await loop.run_in_executor(None, _sync_call)
    shutil.copy(result_path, output_path)
    logger.info("video_gen_complete", model="wan21", output=output_path)
    return output_path


@with_retry(max_attempts=2, wait_seconds=30)
async def generate_video_cogvideox(image_path: str, prompt: str, output_path: str) -> str:
    """
    Fallback: CogVideoX-5B on HuggingFace Spaces.
    Used automatically if Wan2.1 fails twice.
    """
    logger.info("video_gen_start", model="cogvideox", image=image_path)
    loop = asyncio.get_event_loop()

    def _sync_call():
        client = Client(settings.cogvideox_space)
        result = client.predict(
            prompt=prompt,
            image=handle_file(image_path),
            api_name="/generate",
        )
        return result

    result_path = await loop.run_in_executor(None, _sync_call)
    shutil.copy(result_path, output_path)
    logger.info("video_gen_complete", model="cogvideox", output=output_path)
    return output_path


async def generate_video(image_path: str, prompt: str, output_path: str) -> str:
    """Primary entry point. Tries Wan2.1 first, falls back to CogVideoX."""
    try:
        return await generate_video_wan21(image_path, prompt, output_path)
    except Exception as e:
        logger.warning("wan21_failed_using_fallback", error=str(e))
        return await generate_video_cogvideox(image_path, prompt, output_path)
