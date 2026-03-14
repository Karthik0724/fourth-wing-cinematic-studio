# backend/pipeline/runner.py
# Async pipeline runner for the StoryVerse backend.
# Called as a FastAPI BackgroundTask from POST /api/books/{book_id}/generate.
#
# Orchestrates all pipeline modules in sequence:
#   1. CharacterBible  (Gemini, once per book)
#   2. Reference image (FLUX schnell, once per book)
#   3. Per-page loop   (T2I prompt → illustration → video → TTS → assemble)
#   4. Write manifest.json
#
# Mutates `status` (PipelineStatus) in-place throughout.
# The status endpoint reads the same object for live progress.

import asyncio
import json
from pathlib import Path

from pipeline.character_bible import generate_character_bible
from pipeline.gemini_client import analyze_page, generate_image_prompt
from pipeline.text_to_image import generate_reference_image, generate_image
from pipeline.video_gen import generate_video
from pipeline.tts import generate_narration
from pipeline.assembler import assemble_page
from models import PipelineStatus, PageManifest, BookManifest
from utils.file_utils import get_page_paths, clean_raw_files
from utils.logger import get_logger

logger = get_logger("runner")


async def run_pipeline(
    status: PipelineStatus,
    book_dir: Path,
    page_texts: list[str],
) -> None:
    """
    Full pipeline execution for one book.
    Mutates `status` throughout; never raises (exceptions are caught and recorded).
    """
    try:
        status.status = "running"
        status.total_pages = len(page_texts)
        status.pages_complete = 0

        # ── Step 1: Character Bible ──────────────────────────────────────────
        status.current_step = "character_bible"
        bible = await generate_character_bible(page_texts, book_dir)

        # ── Step 2: Reference image ──────────────────────────────────────────
        status.current_step = "reference_image"
        if bible.characters:
            ref_prompt = " and ".join(c.visual_description for c in bible.characters)
        else:
            ref_prompt = f"storybook character, {bible.art_style}"

        ref_path = str(book_dir / "character_reference.jpg")
        await generate_reference_image(
            character_prompt=ref_prompt,
            output_path=ref_path,
            seed=bible.seed,
        )

        # ── Step 3: Per-page pipeline ────────────────────────────────────────
        page_manifests: list[PageManifest] = []

        for i, text in enumerate(page_texts):
            page_num = i + 1
            paths = get_page_paths(book_dir, page_num)

            # 3a. Generate illustration
            status.current_step = f"image_page_{page_num}"
            img_prompt = await generate_image_prompt(page_num, text, bible)
            await generate_image(
                scene_prompt=img_prompt.t2i_prompt,
                output_path=paths["original"],
                reference_path=ref_path,
                seed=bible.seed,
            )

            # 3b. Gemini scene analysis (needs the image)
            status.current_step = f"video_page_{page_num}"
            page_prompt = await analyze_page(page_num, paths["original"], text)
            await generate_video(
                paths["original"],
                page_prompt.full_video_prompt,
                paths["raw_video"],
            )

            # 3c. Narration
            status.current_step = f"audio_page_{page_num}"
            duration_s = await generate_narration(text, paths["narration"])

            # 3d. Assemble
            status.current_step = f"assemble_page_{page_num}"
            assemble_page(paths["raw_video"], paths["narration"], paths["final_video"])

            page_manifests.append(PageManifest(
                page_number=page_num,
                original_image_url=f"/outputs/{status.book_id}/page_{page_num:02d}_original.jpg",
                video_url=f"/outputs/{status.book_id}/page_{page_num:02d}.mp4",
                narration_url=f"/outputs/{status.book_id}/page_{page_num:02d}_narration.mp3",
                narration_duration_ms=int(duration_s * 1000),
                background_color=page_prompt.color_palette[0],
                page_text=text,
                scene_type=page_prompt.scene_type,
            ))

            status.pages_complete = page_num
            logger.info("page_complete", book_id=status.book_id, page=page_num)

        # ── Step 4: Write manifest ───────────────────────────────────────────
        clean_raw_files(book_dir)

        manifest = BookManifest(
            title=status.title or status.book_id.replace("_", " ").title(),
            book_id=status.book_id,
            total_pages=len(page_manifests),
            pages=page_manifests,
        )
        (book_dir / "manifest.json").write_text(manifest.model_dump_json(indent=2))

        status.current_step = "complete"
        status.status = "complete"
        logger.info("pipeline_complete", book_id=status.book_id, pages=len(page_manifests))

    except asyncio.CancelledError:
        raise  # let FastAPI handle task cancellation cleanly

    except Exception as e:
        status.status = "failed"
        status.error = str(e)
        logger.error("pipeline_failed", book_id=status.book_id, error=str(e))
