# backend/tests/test_character_bible.py
import json
import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from models import CharacterBible, CharacterDescription


SAMPLE_BIBLE = {
    "art_style": "soft watercolor, children's picture book, warm pastel colors",
    "style_keywords": ["watercolor", "pastel", "storybook", "vintage"],
    "seed": 42,
    "characters": [
        {
            "name": "Peter Rabbit",
            "visual_description": (
                "small brown rabbit with fluffy white tail, "
                "wearing a bright blue jacket with brass buttons and no shoes"
            ),
        }
    ],
}


@pytest.fixture
def mock_gemini_response():
    response = MagicMock()
    response.text = json.dumps(SAMPLE_BIBLE)
    return response


@pytest.mark.asyncio
async def test_generate_character_bible(tmp_path, mock_gemini_response):
    """Gemini response is parsed into a CharacterBible and cached to disk."""
    with patch("pipeline.character_bible._model") as mock_model:
        mock_model.generate_content.return_value = mock_gemini_response

        from pipeline.character_bible import generate_character_bible

        page_texts = [
            "Once upon a time there was a rabbit named Peter.",
            "Peter wore his blue jacket into Mr. McGregor's garden.",
        ]
        bible = await generate_character_bible(page_texts, tmp_path)

    assert isinstance(bible, CharacterBible)
    assert bible.art_style == SAMPLE_BIBLE["art_style"]
    assert bible.seed == 42
    assert len(bible.characters) == 1
    assert bible.characters[0].name == "Peter Rabbit"

    # Cache file written
    cache = tmp_path / "character_bible.json"
    assert cache.exists()
    cached = json.loads(cache.read_text())
    assert cached["seed"] == 42


@pytest.mark.asyncio
async def test_generate_character_bible_uses_cache(tmp_path):
    """Second call uses cache; Gemini is NOT called again."""
    cache = tmp_path / "character_bible.json"
    cache.write_text(json.dumps(SAMPLE_BIBLE))

    with patch("pipeline.character_bible._model") as mock_model:
        from pipeline.character_bible import generate_character_bible

        bible = await generate_character_bible(["any text"], tmp_path)
        mock_model.generate_content.assert_not_called()

    assert bible.characters[0].name == "Peter Rabbit"


@pytest.mark.asyncio
async def test_generate_character_bible_strips_markdown(tmp_path, mock_gemini_response):
    """Gemini sometimes wraps JSON in markdown fences despite instructions."""
    mock_gemini_response.text = f"```json\n{json.dumps(SAMPLE_BIBLE)}\n```"

    with patch("pipeline.character_bible._model") as mock_model:
        mock_model.generate_content.return_value = mock_gemini_response
        from pipeline.character_bible import generate_character_bible

        bible = await generate_character_bible(["text"], tmp_path)

    assert bible.seed == 42
