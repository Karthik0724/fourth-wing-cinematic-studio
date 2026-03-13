# backend/tests/conftest.py
import pytest
import json
import subprocess
import numpy as np
from pathlib import Path
from PIL import Image


@pytest.fixture
def tmp_book_dir(tmp_path):
    texts = {"1": "Once upon a time.", "2": "The end.", "3": "Fin."}
    (tmp_path / "page_texts.json").write_text(json.dumps(texts))
    for i in range(1, 4):
        img = Image.fromarray(np.zeros((480, 640, 3), dtype=np.uint8))
        img.save(tmp_path / f"page_{i:02d}_original.jpg")
    return tmp_path


@pytest.fixture
def sample_video_path(tmp_path):
    out = tmp_path / "test.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", "color=c=blue:size=640x480:duration=2",
        "-c:v", "libx264", str(out)
    ], check=True, capture_output=True)
    return out


@pytest.fixture
def sample_audio_path(tmp_path):
    out = tmp_path / "test.mp3"
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", "anullsrc=duration=10",
        "-c:a", "libmp3lame", str(out)
    ], check=True, capture_output=True)
    return out
