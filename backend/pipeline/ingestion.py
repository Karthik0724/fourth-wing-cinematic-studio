# backend/pipeline/ingestion.py
# Loads book pages from a folder containing page_texts.json and optionally
# pre-cropped JPEGs.
#
# Two modes:
#   IMAGE MODE  — page_NN_original.jpg files exist → image_path is set
#   TEXT MODE   — no image files → image_path is None (T2I step will generate them)

import json
from pathlib import Path
from PIL import Image
from utils.logger import get_logger

logger = get_logger("ingestion")


def load_book_pages(book_dir: Path) -> list[dict]:
    """
    Expects book_dir to contain:
      - page_texts.json  : {"1": "Once upon a time...", "2": "...", ...}
      - (optional) page_01_original.jpg ... page_NN_original.jpg

    Returns a list of dicts with keys:
      page_number (int), image_path (str | None), text (str),
      image_width (int | None), image_height (int | None)

    image_path is None when no image file exists for that page —
    the T2I pipeline step will generate the image before video generation.
    """
    text_file = book_dir / "page_texts.json"
    if not text_file.exists():
        raise FileNotFoundError(f"page_texts.json not found in {book_dir}")

    texts = json.loads(text_file.read_text())
    pages = []

    for i in range(1, 11):  # supports up to 10 pages
        text = texts.get(str(i), "")
        if not text:
            break  # no more pages in the text file

        img_path = book_dir / f"page_{i:02d}_original.jpg"
        if img_path.exists():
            img = Image.open(img_path)
            width, height = img.size
            img.close()
            image_path = str(img_path)
            logger.info("page_loaded", page=i, mode="image", text_chars=len(text))
        else:
            image_path = None
            width = None
            height = None
            logger.info("page_loaded", page=i, mode="text_only", text_chars=len(text))

        pages.append({
            "page_number": i,
            "image_path": image_path,
            "text": text,
            "image_width": width,
            "image_height": height,
        })

    logger.info("book_loaded", total_pages=len(pages))
    return pages
