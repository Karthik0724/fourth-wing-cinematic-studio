# backend/tests/test_tts.py
# TTS tests use mocking — edge-tts requires internet + Microsoft servers.
# We verify the function contract: saves a file and returns a positive duration.

import pytest
from unittest.mock import patch, AsyncMock, MagicMock


@pytest.mark.asyncio
async def test_generates_mp3_file(tmp_path):
    out = str(tmp_path / "narration.mp3")

    # Stub out edge_tts.Communicate and AudioFileClip
    mock_communicate = AsyncMock()
    mock_communicate.save = AsyncMock()

    mock_clip = MagicMock()
    mock_clip.duration = 12.5
    mock_clip.close = MagicMock()

    with patch("pipeline.tts.edge_tts.Communicate", return_value=mock_communicate), \
         patch("pipeline.tts.AudioFileClip", return_value=mock_clip) as _:
        from pipeline.tts import generate_narration
        duration = await generate_narration("Once upon a time.", out)

    mock_communicate.save.assert_called_once_with(out)
    assert duration == 12.5


@pytest.mark.asyncio
async def test_uses_fallback_text_on_empty_input(tmp_path):
    out = str(tmp_path / "narration.mp3")

    mock_communicate = AsyncMock()
    mock_communicate.save = AsyncMock()
    mock_clip = MagicMock()
    mock_clip.duration = 3.0
    mock_clip.close = MagicMock()

    captured = {}

    def capture_communicate(text, **kwargs):
        captured["text"] = text
        return mock_communicate

    with patch("pipeline.tts.edge_tts.Communicate", side_effect=capture_communicate), \
         patch("pipeline.tts.AudioFileClip", return_value=mock_clip):
        from pipeline.tts import generate_narration, FALLBACK_TEXT
        await generate_narration("   ", out)

    assert captured["text"] == FALLBACK_TEXT
