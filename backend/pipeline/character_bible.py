# backend/pipeline/character_bible.py
# Uses Gemini 2.5 Flash to analyze all page texts and produce a CharacterBible —
# a consistent visual description of every named character in the story.
#
# Called ONCE per book before image generation begins.
# Result is cached to book_dir/character_bible.json so re-runs are free.
#
# The character bible is embedded verbatim into every T2I prompt, which is
# the primary mechanism for visual consistency across pages.

import json
from pathlib import Path

import google.generativeai as genai

from config import settings
from models import CharacterBible, CharacterDescription
from utils.logger import get_logger
from utils.retry import with_retry

logger = get_logger("character_bible")
genai.configure(api_key=settings.gemini_api_key)
_model = genai.GenerativeModel("gemini-2.5-flash")

_BIBLE_PROMPT = """
You are a character designer for a children's animated storybook.
Analyze the provided story page texts and extract every named character.
Return ONLY a JSON object. No markdown, no code fences, raw JSON only.

Return this exact structure:
{
  "art_style": "one consistent art style description (e.g. 'soft watercolor, children's picture book, warm pastel colors, gentle lighting')",
  "style_keywords": ["keyword1", "keyword2", "keyword3", "keyword4"],
  "seed": 42,
  "characters": [
    {
      "name": "character name",
      "visual_description": "3-4 sentence detailed visual description: species/type, body colors, clothing with specific colors and details, size relative to other characters, any unique distinguishing features. Must be specific enough to reproduce consistently across many images."
    }
  ]
}

Rules:
- art_style must be child-friendly, warm, suitable for 3-7 year olds
- Each visual_description must use concrete visual language (colors, materials, sizes)
  Example GOOD: "small brown rabbit, fluffy white tail, wearing a bright blue jacket with brass buttons and brown leather shoes, slightly smaller than a garden cat"
  Example BAD: "a cute rabbit in nice clothes"
- Include ALL named characters that appear in the story
- seed must always be 42
- style_keywords: 4-5 terms that capture the illustration style (e.g. "watercolor", "soft", "storybook", "pastel", "vintage")
- Never describe scary, violent, or disturbing content
"""


@with_retry(max_attempts=3, wait_seconds=5)
async def generate_character_bible(page_texts: list[str], book_dir: Path) -> CharacterBible:
    """
    Generates a CharacterBible from all page texts.
    Result is cached at book_dir/character_bible.json — subsequent calls load from cache.
    """
    cache_path = book_dir / "character_bible.json"
    if cache_path.exists():
        logger.info("character_bible_cache_hit", path=str(cache_path))
        data = json.loads(cache_path.read_text())
        return CharacterBible(**data)

    combined = "\n\n".join(f"Page {i + 1}: {t}" for i, t in enumerate(page_texts))
    user_prompt = f"{_BIBLE_PROMPT}\n\nStory text:\n{combined}"

    response = _model.generate_content(user_prompt)
    raw = response.text.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]

    data = json.loads(raw)
    bible = CharacterBible(**data)

    cache_path.write_text(bible.model_dump_json(indent=2))
    logger.info(
        "character_bible_generated",
        art_style=bible.art_style,
        characters=[c.name for c in bible.characters],
        num_characters=len(bible.characters),
    )
    return bible
