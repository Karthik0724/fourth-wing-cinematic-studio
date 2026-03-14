# backend/tests/test_text_extractor.py
import json
import pytest
from pathlib import Path
from pipeline.text_extractor import extract_pages, _split_into_scenes, _clean


SHORT_STORY = (
    "Once upon a time, a little rabbit named Peter lived with his mother and sisters. "
    "One sunny morning, Peter decided to sneak into Mr. McGregor's garden despite his mother's warnings. "
    "He squeezed under the gate and began to eat the vegetables hungrily. "
    "Suddenly, he heard the loud footsteps of Mr. McGregor coming around the corner. "
    "Peter ran as fast as he could, losing his little blue jacket along the way. "
    "He hid beneath a watering can and trembled with fear as Mr. McGregor passed by. "
    "Finally, Peter found the gate and escaped back into the forest at last. "
    "He ran all the way home to his mother, who put him straight to bed with chamomile tea. "
    "His sisters Flopsy, Mopsy, and Cottontail enjoyed a lovely supper of bread and blackberries. "
    "Peter learned his lesson that day and never went back to Mr. McGregor's garden again."
)


def test_split_produces_multiple_scenes():
    scenes = _split_into_scenes(SHORT_STORY)
    assert len(scenes) >= 2


def test_split_respects_max_pages():
    # Even very long text shouldn't exceed 10 pages
    long = (SHORT_STORY + " ") * 20
    scenes = _split_into_scenes(long)
    assert len(scenes) <= 10


def test_split_no_scene_shorter_than_10_words():
    scenes = _split_into_scenes(SHORT_STORY)
    for s in scenes:
        assert len(s.split()) >= 10, f"Scene too short: {s!r}"


def test_extract_pages_from_txt(tmp_path):
    pages = extract_pages(SHORT_STORY.encode(), "story.txt", tmp_path)
    assert len(pages) >= 2
    assert all(len(p) > 0 for p in pages)

    # Side effect: page_texts.json written
    texts_json = tmp_path / "page_texts.json"
    assert texts_json.exists()
    data = json.loads(texts_json.read_text())
    assert data["1"] == pages[0]


def test_extract_pages_writes_correct_keys(tmp_path):
    pages = extract_pages(SHORT_STORY.encode(), "story.txt", tmp_path)
    data = json.loads((tmp_path / "page_texts.json").read_text())
    for i in range(1, len(pages) + 1):
        assert str(i) in data


def test_unsupported_extension_raises(tmp_path):
    with pytest.raises(ValueError, match="Unsupported file type"):
        extract_pages(b"hello", "book.docx", tmp_path)


def test_empty_text_raises(tmp_path):
    with pytest.raises(ValueError, match="no readable text"):
        extract_pages(b"", "story.txt", tmp_path)


def test_too_short_raises(tmp_path):
    """A single sentence is too short to make a story."""
    with pytest.raises(ValueError, match="minimum 2 pages"):
        extract_pages(b"The end.", "story.txt", tmp_path)


def test_clean_normalises_whitespace():
    assert _clean("hello   world\n\tfoo") == "hello world foo"
