# backend/pipeline/ingestion.py
# Loads book pages from a folder containing pre-cropped JPEGs and a page_texts.json.
# For the hackathon demo, the source is always demo_data/peter_rabbit/.

import json
from pathlib import Path
from PIL import Image
from utils.logger import get_logger

logger = get_logger("ingestion")


def load_book_pages(book_dir: Path) -> list[dict]:
    """
    Expects book_dir to contain:
      - page_texts.json  : {"1": "Once upon a time...", "2": "...", ...}
      - page_01_original.jpg ... page_10_original.jpg

    Returns a list of dicts with keys:
      page_number (int), image_path (str), text (str),
      image_width (int), image_height (int)
    """
    text_file = book_dir / "page_texts.json"
    if not text_file.exists():
        raise FileNotFoundError(f"page_texts.json not found in {book_dir}")

    texts = json.loads(text_file.read_text())
    pages = []

    for i in range(1, 11):  # supports up to 10 pages
        img_path = book_dir / f"page_{i:02d}_original.jpg"
        if not img_path.exists():
            logger.warning("page_image_missing", page=i, path=str(img_path))
            break

        img = Image.open(img_path)
        width, height = img.size
        img.close()

        pages.append({
            "page_number": i,
            "image_path": str(img_path),
            "text": texts.get(str(i), ""),
            "image_width": width,
            "image_height": height,
        })
        logger.info("page_loaded", page=i, text_chars=len(texts.get(str(i), "")))

    logger.info("book_loaded", total_pages=len(pages))
    return pages
