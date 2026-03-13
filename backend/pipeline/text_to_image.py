# backend/pipeline/text_to_image.py
# Generates storybook page illustrations using:
#
# PRIMARY:   black-forest-labs/FLUX.1-schnell  (/infer)
#            4-step fast inference. Used to generate the character reference sheet.
#
# CONSISTENCY: InstantX/flux-IP-adapter  (/process_image)
#            FLUX.1-dev + IP-Adapter. Conditions on a reference image to preserve
#            character appearance across all pages.
#            scale=0.75 → strong character fidelity, moderate scene freedom.
#
# FLOW:
#   1. generate_reference_image() — called ONCE per book
#      Produces book_dir/character_reference.jpg (white-bg character sheet)
#   2. generate_page_image() — called per page
#      Takes reference + scene prompt → consistent page illustration
#
# ZeroGPU quota: ~15–40s per call. Run overnight for 10 pages.
# Images are saved as 1024×1024 JPEG, then the video pipeline downsamples to 832×624.

import asyncio
import shutil
from pathlib import Path

from gradio_client import Client, handle_file

from config import settings
from utils.logger import get_logger
from utils.retry import with_retry

logger = get_logger("text_to_image")

# Verified working spaces (March 2026, ZeroGPU)
FLUX_SCHNELL_SPACE = "black-forest-labs/FLUX.1-schnell"
FLUX_IP_ADAPTER_SPACE = "InstantX/flux-IP-adapter"

# Appended to every prompt for consistent storybook look
_STYLE_SUFFIX = "children's storybook illustration, soft watercolor, warm pastel colors, gentle lighting, safe for children"


def _call_flux_schnell(prompt: str, seed: int, width: int, height: int) -> str:
    """Synchronous FLUX.1-schnell call. Returns local path to generated image."""
    client = Client(FLUX_SCHNELL_SPACE)
    result = client.predict(
        prompt=prompt,
        seed=seed,
        randomize_seed=False,
        width=width,
        height=height,
        num_inference_steps=4,
        api_name="/infer",
    )
    # Returns (image_filepath_or_dict, seed_int)
    image_result = result[0] if isinstance(result, (list, tuple)) else result
    # Gradio may return a dict {"path": "..."} or a plain string
    if isinstance(image_result, dict):
        return str(image_result.get("path", image_result))
    return str(image_result)


def _call_flux_ip_adapter(
    reference_path: str,
    prompt: str,
    scale: float,
    seed: int,
    width: int,
    height: int,
) -> str:
    """Synchronous flux-IP-adapter call. Returns local path to generated image."""
    client = Client(FLUX_IP_ADAPTER_SPACE)
    result = client.predict(
        image=handle_file(reference_path),
        prompt=prompt,
        scale=scale,
        seed=seed,
        randomize_seed=False,
        width=width,
        height=height,
        api_name="/process_image",
    )
    image_result = result[0] if isinstance(result, (list, tuple)) else result
    if isinstance(image_result, dict):
        return str(image_result.get("path", image_result))
    return str(image_result)


@with_retry(max_attempts=2, wait_seconds=30)
async def generate_reference_image(
    character_prompt: str,
    output_path: str,
    seed: int = None,
    width: int = None,
    height: int = None,
) -> str:
    """
    Generates a character reference sheet using FLUX.1-schnell.
    Called ONCE per book. Produces a white-background portrait of the main characters.
    This image is the identity anchor for all subsequent page illustrations.
    """
    seed = seed if seed is not None else settings.t2i_seed
    width = width or settings.t2i_width
    height = height or settings.t2i_height

    full_prompt = f"{character_prompt}, full body portrait, white background, {_STYLE_SUFFIX}"
    logger.info("t2i_reference_start", prompt_chars=len(full_prompt), seed=seed)

    loop = asyncio.get_event_loop()
    result_path = await loop.run_in_executor(
        None, _call_flux_schnell, full_prompt, seed, width, height
    )
    shutil.copy(result_path, output_path)
    logger.info("t2i_reference_complete", output=output_path)
    return output_path


@with_retry(max_attempts=2, wait_seconds=30)
async def generate_page_image(
    reference_path: str,
    scene_prompt: str,
    output_path: str,
    seed: int = None,
    scale: float = 0.75,
    width: int = None,
    height: int = None,
) -> str:
    """
    Generates a page illustration via flux-IP-adapter.
    reference_path: the character reference sheet (output of generate_reference_image)
    scale: IP-Adapter influence — 0.6 = more scene freedom, 0.85 = stronger character lock
    """
    seed = seed if seed is not None else settings.t2i_seed
    width = width or settings.t2i_width
    height = height or settings.t2i_height

    full_prompt = f"{scene_prompt}, {_STYLE_SUFFIX}"
    logger.info(
        "t2i_page_start",
        prompt_chars=len(full_prompt),
        scale=scale,
        seed=seed,
        reference=reference_path,
    )

    loop = asyncio.get_event_loop()
    result_path = await loop.run_in_executor(
        None,
        _call_flux_ip_adapter,
        reference_path,
        full_prompt,
        scale,
        seed,
        width,
        height,
    )
    shutil.copy(result_path, output_path)
    logger.info("t2i_page_complete", output=output_path)
    return output_path


async def generate_image(
    scene_prompt: str,
    output_path: str,
    reference_path: str | None = None,
    seed: int = None,
    scale: float = 0.75,
    width: int = None,
    height: int = None,
) -> str:
    """
    Primary entry point for T2I image generation.
    - If reference_path is provided: uses flux-IP-adapter for character consistency.
    - If no reference: falls back to plain FLUX.1-schnell (first page or reference gen).
    """
    seed = seed if seed is not None else settings.t2i_seed
    width = width or settings.t2i_width
    height = height or settings.t2i_height

    if reference_path and Path(reference_path).exists():
        return await generate_page_image(
            reference_path, scene_prompt, output_path, seed, scale, width, height
        )

    # No reference available — plain FLUX schnell
    full_prompt = f"{scene_prompt}, {_STYLE_SUFFIX}"
    logger.info("t2i_page_start_no_ref", prompt_chars=len(full_prompt), seed=seed)
    loop = asyncio.get_event_loop()
    result_path = await loop.run_in_executor(
        None, _call_flux_schnell, full_prompt, seed, width, height
    )
    shutil.copy(result_path, output_path)
    logger.info("t2i_page_complete", output=output_path)
    return output_path
