# scripts/run_pipeline.py
# CLI entry point to run the full pipeline for a book.
# Usage: python scripts/run_pipeline.py --book_dir demo_data/peter_rabbit
#
# Two modes are detected automatically:
#
#   IMAGE MODE  — book_dir already has page_NN_original.jpg files.
#                 Skips T2I; goes straight to Gemini scene analysis → video → TTS → assemble.
#
#   TEXT MODE   — book_dir has only page_texts.json (no images).
#                 Runs full T2I pipeline:
#                   0a. Gemini generates CharacterBible (once)
#                   0b. FLUX.1-schnell generates character reference sheet (once)
#                   0c. For each page: Gemini T2I prompt → flux-IP-adapter illustration
#                 Then continues with the standard pipeline for each page.
#
# All pages are processed in parallel via asyncio.gather() for maximum throughput.
# Run overnight — either locally or via the Colab notebook.

import asyncio
import argparse
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from pipeline.ingestion import load_book_pages
from pipeline.gemini_client import analyze_page, generate_image_prompt
from pipeline.character_bible import generate_character_bible
from pipeline.text_to_image import generate_reference_image, generate_image
from pipeline.video_gen import generate_video
from pipeline.tts import generate_narration
from pipeline.assembler import assemble_page
from config import settings
from utils.logger import configure_logging, get_logger
from utils.file_utils import get_page_paths, clean_raw_files
from models import PageManifest, BookManifest

configure_logging(settings.log_dir, settings.log_level)
logger = get_logger("pipeline")


async def run_t2i_step(pages: list[dict], book_dir: Path) -> None:
    """
    TEXT MODE: generates illustrations for all pages that lack image_path.
    Mutates each page dict in-place, setting image_path after generation.

    Phase 1: generate CharacterBible (Gemini, cached)
    Phase 2: generate character reference sheet (FLUX schnell, once)
    Phase 3: generate per-page illustrations (flux-IP-adapter, parallel)
    """
    all_texts = [p["text"] for p in pages]
    bible = await generate_character_bible(all_texts, book_dir)

    # Build the reference prompt from the bible's first/main character
    if bible.characters:
        ref_prompt = bible.characters[0].visual_description
    else:
        ref_prompt = f"storybook character, {bible.art_style}"

    ref_path = str(book_dir / "character_reference.jpg")
    await generate_reference_image(
        character_prompt=ref_prompt,
        output_path=ref_path,
        seed=bible.seed,
    )
    logger.info("t2i_reference_ready", path=ref_path)

    # Generate per-page prompts and images in parallel
    async def generate_one_page_image(page: dict) -> None:
        pn = page["page_number"]
        output_path = str(book_dir / f"page_{pn:02d}_original.jpg")

        img_prompt = await generate_image_prompt(pn, page["text"], bible)
        await generate_image(
            scene_prompt=img_prompt.t2i_prompt,
            output_path=output_path,
            reference_path=ref_path,
            seed=bible.seed,
        )
        page["image_path"] = output_path
        logger.info("t2i_page_image_ready", page=pn, path=output_path)

    text_only_pages = [p for p in pages if p["image_path"] is None]
    tasks = [generate_one_page_image(p) for p in text_only_pages]
    await asyncio.gather(*tasks)
    logger.info("t2i_step_complete", pages_generated=len(text_only_pages))


async def process_page(page: dict, book_dir: Path) -> PageManifest:
    """Processes a single page through scene analysis → video → TTS → assembly."""
    pn = page["page_number"]
    paths = get_page_paths(book_dir, pn)
    logger.info("page_start", page=pn)
    t0 = time.time()

    # Step 1: Gemini scene analysis (uses the image for visual context)
    prompt = await analyze_page(pn, page["image_path"], page["text"])

    # Step 2: Video generation via HF Spaces (GPU queue — slow)
    await generate_video(page["image_path"], prompt.full_video_prompt, paths["raw_video"])

    # Step 3: Narration generation via edge-tts
    duration_s = await generate_narration(page["text"], paths["narration"])

    # Step 4: Assemble video + narration into final mp4
    assemble_page(paths["raw_video"], paths["narration"], paths["final_video"])

    elapsed = round(time.time() - t0, 1)
    logger.info("page_complete", page=pn, elapsed_s=elapsed)

    return PageManifest(
        page_number=pn,
        original_image_url=f"/demo/{book_dir.name}/page_{pn:02d}_original.jpg",
        video_url=f"/demo/{book_dir.name}/page_{pn:02d}.mp4",
        narration_url=f"/demo/{book_dir.name}/page_{pn:02d}_narration.mp3",
        narration_duration_ms=int(duration_s * 1000),
        background_color=prompt.color_palette[0],
        page_text=page["text"],
        scene_type=prompt.scene_type,
    )


async def run_pipeline(book_dir: Path, book_title: str):
    pages = load_book_pages(book_dir)
    logger.info("pipeline_start", total_pages=len(pages), book_dir=str(book_dir))

    # Detect mode: any page without an image → run T2I step first
    needs_t2i = any(p["image_path"] is None for p in pages)
    if needs_t2i:
        logger.info("pipeline_mode", mode="text_to_image")
        await run_t2i_step(pages, book_dir)
    else:
        logger.info("pipeline_mode", mode="image")

    # All pages hit the GPU queue simultaneously — critical for throughput
    tasks = [process_page(p, book_dir) for p in pages]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    page_manifests = []
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            logger.error("page_failed", page=i + 1, error=str(result))
        else:
            page_manifests.append(result)

    clean_raw_files(book_dir)

    book = BookManifest(
        title=book_title,
        book_id=book_dir.name,
        total_pages=len(page_manifests),
        pages=sorted(page_manifests, key=lambda p: p.page_number),
    )
    manifest_path = book_dir / "manifest.json"
    manifest_path.write_text(book.model_dump_json(indent=2))

    logger.info("pipeline_complete", total_pages=len(page_manifests))
    print(f"\n✅ Done. {len(page_manifests)}/{len(pages)} pages. Manifest: {manifest_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--book_dir", required=True)
    parser.add_argument("--title", default="The Tale of Peter Rabbit")
    args = parser.parse_args()
    asyncio.run(run_pipeline(Path(args.book_dir), args.title))
