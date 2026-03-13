import pytest
from pipeline.ingestion import load_book_pages


def test_returns_correct_page_count(tmp_book_dir):
    assert len(load_book_pages(tmp_book_dir)) == 3


def test_each_page_has_required_keys(tmp_book_dir):
    for page in load_book_pages(tmp_book_dir):
        for key in ("page_number", "image_path", "text", "image_width", "image_height"):
            assert key in page


def test_raises_on_missing_text_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_book_pages(tmp_path)


def test_stops_at_missing_image(tmp_book_dir):
    (tmp_book_dir / "page_02_original.jpg").unlink()
    pages = load_book_pages(tmp_book_dir)
    assert len(pages) == 1
