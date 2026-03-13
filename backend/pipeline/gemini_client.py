# backend/pipeline/gemini_client.py
# analyze_page:          image + text → PagePrompt (for video generation)
# generate_image_prompt: text + CharacterBible → ImageGenerationPrompt (for T2I step)
# Uses Gemini 2.5 Flash (free tier via Google AI Studio) to analyze each
# storybook page image + text and produce a structured video generation prompt.
#
# FREE TIER LIMITS: 15 requests/minute, 1M tokens/day.
# 10 pages = 10 requests — well within limits.
# Add asyncio.sleep(4) between calls if rate limit errors occur.
#
# NOTE: gemini-2.0-flash (unversioned) deprecated for new API keys as of 2026.
# Using gemini-2.5-flash — same free tier, better quality.

import base64
import json
from pathlib import Path

import google.generativeai as genai

from config import settings
from models import PagePrompt, CharacterBible, ImageGenerationPrompt
from utils.logger import get_logger
from utils.retry import with_retry

logger = get_logger("gemini")
genai.configure(api_key=settings.gemini_api_key)
model = genai.GenerativeModel("gemini-2.5-flash")

SYSTEM_PROMPT = """
You are a cinematic director adapting a children's illustrated storybook
into a short animated film. You analyze each page and return ONLY a JSON
object. No markdown, no code fences, no preamble, no explanation — raw JSON only.

Return this exact JSON structure:
{
  "scene_description": "2-sentence vivid description of what to animate",
  "character_motion": "specific movement for each visible character",
  "camera_movement": "one of: slow_zoom_in | gentle_pan_left | gentle_pan_right | static | slow_push_in",
  "style_keywords": ["keyword1", "keyword2", "keyword3"],
  "scene_type": "one of: indoor | outdoor | forest | underwater | night | magic",
  "color_palette": ["#HEXCOLOR1", "#HEXCOLOR2", "#HEXCOLOR3"],
  "sound_atmosphere": "1-sentence ambient sound description",
  "full_video_prompt": "assembled cinematic prompt string for the video model"
}

Rules for full_video_prompt:
- Combine scene_description + character_motion + camera_movement + style_keywords into one fluent string.
- Always end with: "Warm, gentle, child-friendly atmosphere. Safe for children."
- Never describe scary, violent, dark, or disturbing content.
- Keep it under 200 characters.
"""


@with_retry(max_attempts=3, wait_seconds=5)
async def analyze_page(page_number: int, image_path: str, text: str) -> PagePrompt:
    """
    Sends page image + text to Gemini 2.0 Flash.
    Returns a PagePrompt with all fields populated.
    """
    img_bytes = Path(image_path).read_bytes()
    b64 = base64.b64encode(img_bytes).decode()
    ext = Path(image_path).suffix.lstrip(".")
    mime = f"image/{ext}" if ext in ["jpg", "jpeg", "png", "webp"] else "image/jpeg"

    user_prompt = f"{SYSTEM_PROMPT}\n\nPage text: {text}"

    response = model.generate_content([
        {"mime_type": mime, "data": b64},
        user_prompt,
    ])

    raw = response.text.strip()
    # Strip markdown code fences if model adds them despite instructions
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]

    data = json.loads(raw)
    result = PagePrompt(page_number=page_number, **data)

    logger.info(
        "page_analyzed",
        page=page_number,
        scene_type=result.scene_type,
        prompt_chars=len(result.full_video_prompt),
    )
    return result


_T2I_PROMPT_SYSTEM = """
You are a prompt engineer for a text-to-image model (FLUX.1) generating children's storybook illustrations.
Given a page text and a character bible, write a FLUX-style image generation prompt.
Return ONLY a JSON object. No markdown, no code fences, raw JSON only.

Return this exact structure:
{
  "t2i_prompt": "the full image generation prompt string"
}

Rules for t2i_prompt:
- Start with the scene description (what is happening on this page)
- Include the exact character appearance from the character bible verbatim for any characters present
- Add scene-specific environmental details (setting, time of day, weather, props)
- End with the art_style from the character bible
- Keep it under 300 characters total
- Use comma-separated descriptive phrases, not sentences
- Never describe scary, violent, or disturbing content
"""


@with_retry(max_attempts=3, wait_seconds=5)
async def generate_image_prompt(
    page_number: int,
    page_text: str,
    character_bible: CharacterBible,
) -> ImageGenerationPrompt:
    """
    Generates a T2I prompt for a single page by combining page text with
    the character bible descriptions. Character descriptions are embedded
    verbatim for cross-page visual consistency.
    """
    bible_summary = f"Art style: {character_bible.art_style}\n"
    bible_summary += "Characters:\n" + "\n".join(
        f"  - {c.name}: {c.visual_description}" for c in character_bible.characters
    )

    user_prompt = (
        f"{_T2I_PROMPT_SYSTEM}\n\n"
        f"Character bible:\n{bible_summary}\n\n"
        f"Page {page_number} text: {page_text}"
    )

    response = _model.generate_content(user_prompt)
    raw = response.text.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]

    data = json.loads(raw)
    result = ImageGenerationPrompt(page_number=page_number, **data)

    logger.info(
        "t2i_prompt_generated",
        page=page_number,
        prompt_chars=len(result.t2i_prompt),
    )
    return result
