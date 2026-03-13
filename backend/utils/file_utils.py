# backend/utils/file_utils.py
from pathlib import Path


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def clean_raw_files(book_dir: Path):
    """Delete intermediate _raw.mp4 files after assembly to save disk space.
    Skips macOS AppleDouble ._* shadow files (present on ExFAT volumes)."""
    for f in book_dir.glob("*_raw.mp4"):
        if f.name.startswith("._"):
            continue
        try:
            f.unlink()
        except FileNotFoundError:
            pass  # shadow file already gone


def get_page_paths(book_dir: Path, page_number: int) -> dict:
    """Returns all expected file paths for a given page number."""
    pn = f"{page_number:02d}"
    return {
        "original":    str(book_dir / f"page_{pn}_original.jpg"),
        "raw_video":   str(book_dir / f"page_{pn}_raw.mp4"),
        "narration":   str(book_dir / f"page_{pn}_narration.mp3"),
        "final_video": str(book_dir / f"page_{pn}.mp4"),
    }
