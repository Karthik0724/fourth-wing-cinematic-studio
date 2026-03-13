# backend/pipeline/assembler.py
# Merges generated video + narration audio into a final per-page mp4.
# The video is looped to match the narration duration.
# Output is a self-contained mp4 with narration baked in.
# Uses moviepy (wraps FFmpeg) — completely free and local.

from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips
from utils.logger import get_logger

logger = get_logger("assembler")


def assemble_page(video_path: str, audio_path: str, output_path: str) -> str:
    """
    Loops the video clip to match the narration audio duration.
    Overlays narration audio.
    Writes final mp4 to output_path.
    Returns output_path.
    """
    video = VideoFileClip(video_path)
    audio = AudioFileClip(audio_path)

    # Calculate loops needed (add 2 for safety margin)
    loops_needed = int(audio.duration / video.duration) + 2
    looped = concatenate_videoclips([video] * loops_needed)
    final = looped.subclip(0, audio.duration).set_audio(audio)

    final.write_videofile(
        output_path,
        codec="libx264",
        audio_codec="aac",
        fps=24,
        preset="fast",
        logger=None,  # suppress moviepy verbose stdout
    )

    video.close()
    audio.close()
    looped.close()
    final.close()

    logger.info(
        "page_assembled",
        output=output_path,
        narration_duration_s=round(audio.duration, 2),
        video_loops=loops_needed,
    )
    return output_path
