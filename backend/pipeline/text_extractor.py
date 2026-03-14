# backend/pipeline/text_extractor.py
# Converts an uploaded PDF or TXT file into a list of page texts.
#
# Splitting strategy:
#   - Accumulate words until >= 100 AND text ends with sentence punctuation
#   - Hard break at 150 words if no sentence boundary found
#   - Cap at MAX_PAGES (10) pages
#
# Both PDF and TXT go through the same scene-splitter after text extraction,
# so behavior is consistent regardless of input format.

import io
import json
import re
from pathlib import Path

from utils.logger import get_logger

logger = get_logger("text_extractor")

MAX_PAGES = 10
TARGET_WORDS = 100
HARD_BREAK_WORDS = 150


def extract_pages(file_bytes: bytes, filename: str, book_dir: Path) -> list[str]:
    """
    Extracts and splits page texts from a PDF or TXT file.
    Writes book_dir/page_texts.json as a side effect.

    Returns list of page text strings (1–MAX_PAGES items).
    Raises ValueError if the file yields fewer than 2 readable pages.
    """
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        raw_text = _extract_pdf_text(file_bytes)
    elif ext == ".txt":
        raw_text = file_bytes.decode("utf-8", errors="replace")
    else:
        raise ValueError(f"Unsupported file type '{ext}'. Upload a PDF or TXT file.")

    raw_text = _clean(raw_text)
    if not raw_text:
        raise ValueError("The uploaded file contains no readable text.")

    pages = _split_into_scenes(raw_text)

    if len(pages) < 2:
        raise ValueError(
            "Not enough text to create a story (minimum 2 pages). "
            "Check that the file contains readable text."
        )

    page_texts = {str(i + 1): text for i, text in enumerate(pages)}
    (book_dir / "page_texts.json").write_text(json.dumps(page_texts, indent=2))

    logger.info(
        "pages_extracted",
        filename=filename,
        total_pages=len(pages),
        total_words=sum(len(t.split()) for t in pages),
    )
    return pages


def _extract_pdf_text(file_bytes: bytes) -> str:
    """Extracts all text from a PDF as a single string."""
    try:
        import pdfplumber
    except ImportError:
        raise RuntimeError("pdfplumber is not installed. Run: pip install pdfplumber==0.11.2")

    texts = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                texts.append(text.strip())

    return " ".join(texts)


def _split_into_scenes(text: str) -> list[str]:
    """
    Splits a long text string into scenes of ~TARGET_WORDS words each.
    Breaks at sentence boundaries when possible; hard-breaks at HARD_BREAK_WORDS.
    """
    words = text.split()
    scenes = []
    buf: list[str] = []

    for word in words:
        buf.append(word)
        count = len(buf)

        at_sentence_end = buf[-1][-1] in ".!?" if buf else False

        if (count >= TARGET_WORDS and at_sentence_end) or count >= HARD_BREAK_WORDS:
            scenes.append(" ".join(buf))
            buf = []
            if len(scenes) == MAX_PAGES:
                break

    # Flush remaining words into the last scene (or a new one)
    if buf and len(scenes) < MAX_PAGES:
        if scenes and len(buf) < 20:
            # Merge tiny remainder into last scene
            scenes[-1] = scenes[-1] + " " + " ".join(buf)
        else:
            scenes.append(" ".join(buf))

    return scenes


def _clean(text: str) -> str:
    """Normalise whitespace."""
    return re.sub(r"\s+", " ", text).strip()
