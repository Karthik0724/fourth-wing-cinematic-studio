import pytest
import json
from unittest.mock import patch, MagicMock

MOCK_RESPONSE = json.dumps({
    "scene_description":  "A rabbit runs through a garden.",
    "character_motion":   "Peter hops quickly between lettuce rows.",
    "camera_movement":    "slow_zoom_in",
    "style_keywords":     ["watercolor", "soft light", "dreamy"],
    "scene_type":         "outdoor",
    "color_palette":      ["#7EC8A0", "#F5E6C8", "#3A6B8A"],
    "sound_atmosphere":   "Birds chirping, leaves rustling.",
    "full_video_prompt":  "A rabbit runs through a garden. slow_zoom_in camera. Warm, gentle, child-friendly atmosphere. Safe for children.",
})


@pytest.mark.asyncio
async def test_returns_page_prompt(tmp_book_dir):
    mock = MagicMock()
    mock.text = MOCK_RESPONSE
    with patch("pipeline.gemini_client.model.generate_content", return_value=mock):
        from pipeline.gemini_client import analyze_page
        result = await analyze_page(1, str(tmp_book_dir / "page_01_original.jpg"), "Peter runs.")
        assert result.page_number == 1
        assert result.scene_type  == "outdoor"
        assert len(result.color_palette) == 3


@pytest.mark.asyncio
async def test_strips_markdown_fences(tmp_book_dir):
    mock = MagicMock()
    mock.text = f"```json\n{MOCK_RESPONSE}\n```"
    with patch("pipeline.gemini_client.model.generate_content", return_value=mock):
        from pipeline.gemini_client import analyze_page
        result = await analyze_page(1, str(tmp_book_dir / "page_01_original.jpg"), "Peter runs.")
        assert result.scene_type == "outdoor"
