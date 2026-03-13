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


def test_missing_image_sets_null_image_path(tmp_book_dir):
    """Text-only mode: missing image → image_path is None, page is still returned."""
    (tmp_book_dir / "page_02_original.jpg").unlink()
    pages = load_book_pages(tmp_book_dir)
    # All 3 pages are returned; page 2 has no image
    assert len(pages) == 3
    assert pages[1]["image_path"] is None
    assert pages[1]["image_width"] is None
    assert pages[0]["image_path"] is not None  # page 1 still has its image


def test_text_only_book_returns_all_pages(tmp_path):
    """No images at all → all pages returned with image_path=None."""
    import json
    texts = {str(i): f"Page {i} text." for i in range(1, 4)}
    (tmp_path / "page_texts.json").write_text(json.dumps(texts))

    pages = load_book_pages(tmp_path)
    assert len(pages) == 3
    for page in pages:
        assert page["image_path"] is None
        assert page["image_width"] is None
