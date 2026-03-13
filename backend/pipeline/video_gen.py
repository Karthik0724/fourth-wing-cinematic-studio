# backend/pipeline/video_gen.py
# Calls Wan2.2-I2V-14B on HuggingFace Spaces using gradio_client.
#
# PRIMARY:  zerogpu-aoti/wan2-2-fp8da-aoti-faster
#           Wan2.2-I2V-A14B (FP8+AoT compiled). Verified public, ~6 steps.
#           API endpoint: /generate_video
#
# FALLBACK: Heartsync/wan2_2-I2V-14B-FAST
#           Identical model and API signature. Hot failover.
#
# NOTE: Original spec spaces (Wan-AI/Wan2.1-I2V-14B-720P, THUDM/CogVideoX-5B-Space)
#       are either private (401) or throw server errors as of 2026-03-13.
#       These community spaces are verified working with the same model quality.
#
# ⚠️  HF Spaces have a GPU queue. Each call may take 3–8 minutes at peak times.
#     Run this in batch mode via Colab Pro overnight.
#     NEVER attempt live video generation during a demo presentation.

import asyncio
import shutil
from gradio_client import Client, handle_file

from config import settings
from utils.logger import get_logger
from utils.retry import with_retry

logger = get_logger("video_gen")

# Verified working I2V spaces (Wan2.2-I2V-A14B, identical API)
WAN22_PRIMARY  = "zerogpu-aoti/wan2-2-fp8da-aoti-faster"
WAN22_FALLBACK = "Heartsync/wan2_2-I2V-14B-FAST"


def _call_wan22(space_id: str, image_path: str, prompt: str) -> str:
    """Synchronous call to a Wan2.2 I2V space. Returns path to generated mp4."""
    client = Client(space_id)
    result = client.predict(
        input_image=handle_file(image_path),
        prompt=prompt,
        steps=6,
        negative_prompt="blurry, distorted, scary, violent, dark, disturbing, nightmare, static",
        duration_seconds=5.0,
        guidance_scale=1.0,
        guidance_scale_2=1.0,
        seed=42,
        randomize_seed=True,
        api_name="/generate_video",
    )
    # Returns (generated_video_filepath, seed)
    video_path = result[0] if isinstance(result, (list, tuple)) else result
    return str(video_path)


@with_retry(max_attempts=2, wait_seconds=30)
async def generate_video_wan22_primary(image_path: str, prompt: str, output_path: str) -> str:
    """Primary: zerogpu-aoti/wan2-2-fp8da-aoti-faster (Wan2.2-I2V-A14B)."""
    logger.info("video_gen_start", model="wan22_primary", space=WAN22_PRIMARY, image=image_path)
    loop = asyncio.get_event_loop()
    result_path = await loop.run_in_executor(None, _call_wan22, WAN22_PRIMARY, image_path, prompt)
    shutil.copy(result_path, output_path)
    logger.info("video_gen_complete", model="wan22_primary", output=output_path)
    return output_path


@with_retry(max_attempts=2, wait_seconds=30)
async def generate_video_wan22_fallback(image_path: str, prompt: str, output_path: str) -> str:
    """Fallback: Heartsync/wan2_2-I2V-14B-FAST (identical model and API)."""
    logger.info("video_gen_start", model="wan22_fallback", space=WAN22_FALLBACK, image=image_path)
    loop = asyncio.get_event_loop()
    result_path = await loop.run_in_executor(None, _call_wan22, WAN22_FALLBACK, image_path, prompt)
    shutil.copy(result_path, output_path)
    logger.info("video_gen_complete", model="wan22_fallback", output=output_path)
    return output_path


async def generate_video(image_path: str, prompt: str, output_path: str) -> str:
    """Primary entry point. Tries primary Wan2.2 space, falls back to hot standby."""
    try:
        return await generate_video_wan22_primary(image_path, prompt, output_path)
    except Exception as e:
        logger.warning("wan22_primary_failed_using_fallback", error=str(e))
        return await generate_video_wan22_fallback(image_path, prompt, output_path)
