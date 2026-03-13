# backend/pipeline/tts.py
# Uses edge-tts: routes through Microsoft Edge cloud TTS service.
# Requires NO API key, NO account, NO payment.
# Voice: en-US-AriaNeural — warm, expressive, excellent for storytelling.
#
# ⚠️  Requires active internet connection during generation.
#     Pre-generate and cache all MP3s before demo day.

import edge_tts
from moviepy.editor import AudioFileClip
from config import settings
from utils.logger import get_logger

logger = get_logger("tts")

FALLBACK_TEXT = "Turn the page to continue the story."


async def generate_narration(text: str, output_path: str) -> float:
    """
    Generates a narration MP3 for the given text.
    Returns audio duration in seconds.

    Design note:
    - Narration is typically 15–25 seconds per page.
    - The video clip (3–5 sec) loops while narration plays — this is intentional.
    - assembler.py loops the video to match narration duration exactly.
    """
    if not text.strip():
        logger.warning("tts_empty_text_using_fallback", output=output_path)
        text = FALLBACK_TEXT

    communicate = edge_tts.Communicate(
        text=text,
        voice=settings.tts_voice,
        rate=settings.tts_rate,
        pitch=settings.tts_pitch,
    )
    await communicate.save(output_path)

    # Measure actual duration
    clip = AudioFileClip(output_path)
    duration = clip.duration
    clip.close()

    logger.info(
        "narration_generated",
        chars=len(text),
        duration_s=round(duration, 2),
        output=output_path,
    )
    return duration
