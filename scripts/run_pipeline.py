# scripts/run_pipeline.py
# CLI entry point to run the full pipeline for a book.
# Usage: python scripts/run_pipeline.py --book_dir demo_data/peter_rabbit
#
# Run this overnight — either locally or via the Colab notebook.
# All 10 pages are processed in parallel via asyncio.gather().

import asyncio
import argparse
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from pipeline.ingestion import load_book_pages
from pipeline.gemini_client import analyze_page
from pipeline.video_gen import generate_video
from pipeline.tts import generate_narration
from pipeline.assembler import assemble_page
from config import settings
from utils.logger import configure_logging, get_logger
from utils.file_utils import get_page_paths, clean_raw_files
from models import PageManifest, BookManifest

configure_logging(settings.log_dir, settings.log_level)
logger = get_logger("pipeline")


async def process_page(page: dict, book_dir: Path) -> PageManifest:
    pn = page["page_number"]
    paths = get_page_paths(book_dir, pn)
    logger.info("page_start", page=pn)
    t0 = time.time()

    # Step 1: Gemini scene analysis
    prompt = await analyze_page(pn, page["image_path"], page["text"])

    # Step 2: Video generation via HF Spaces (slow — sits in GPU queue)
    await generate_video(page["image_path"], prompt.full_video_prompt, paths["raw_video"])

    # Step 3: Narration generation via edge-tts
    duration_s = await generate_narration(page["text"], paths["narration"])

    # Step 4: Assemble video + narration into final mp4
    assemble_page(paths["raw_video"], paths["narration"], paths["final_video"])

    elapsed = round(time.time() - t0, 1)
    logger.info("page_complete", page=pn, elapsed_s=elapsed)

    return PageManifest(
        page_number=pn,
        original_image_url=f"/demo/peter_rabbit/page_{pn:02d}_original.jpg",
        video_url=f"/demo/peter_rabbit/page_{pn:02d}.mp4",
        narration_url=f"/demo/peter_rabbit/page_{pn:02d}_narration.mp3",
        narration_duration_ms=int(duration_s * 1000),
        background_color=prompt.color_palette[0],
        page_text=page["text"],
        scene_type=prompt.scene_type,
    )


async def run_pipeline(book_dir: Path, book_title: str):
    pages = load_book_pages(book_dir)
    logger.info("pipeline_start", total_pages=len(pages))

    # All pages hit the HF Spaces queue simultaneously — critical for speed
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
