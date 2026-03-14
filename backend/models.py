# backend/models.py
from pydantic import BaseModel
from typing import List, Optional


class PagePrompt(BaseModel):
    page_number: int
    scene_description: str          # 2-sentence cinematic description
    character_motion: str           # specific movement for each visible character
    camera_movement: str            # one of: slow_zoom_in | gentle_pan_left |
                                    #  gentle_pan_right | static | slow_push_in
    style_keywords: List[str]       # e.g. ["watercolor", "soft light", "dreamy"]
    scene_type: str                 # indoor | outdoor | forest | underwater | night | magic
    color_palette: List[str]        # 3 hex values e.g. ["#F5E6C8", "#7EC8A0", "#3A6B8A"]
    sound_atmosphere: str           # 1-sentence description for ambient audio selection
    full_video_prompt: str          # assembled final prompt string for video model


class PageManifest(BaseModel):
    page_number: int
    original_image_url: str         # URL path served by FastAPI static mount
    video_url: str                  # URL path to assembled mp4
    narration_url: str              # URL path to narration mp3
    narration_duration_ms: int      # duration of narration in milliseconds
    background_color: str           # dominant hex color from page (from color_palette[0])
    page_text: str                  # original page text for display overlay
    scene_type: str                 # used by frontend to select ambient audio


class BookManifest(BaseModel):
    title: str
    book_id: str
    total_pages: int
    pages: List[PageManifest]


class PipelineStatus(BaseModel):
    book_id: str
    title: str = ""
    status: str                     # queued | running | complete | failed
    current_step: str
    pages_complete: int
    total_pages: int
    error: Optional[str] = None


class CharacterDescription(BaseModel):
    name: str
    visual_description: str         # detailed repeatable visual description for T2I prompts


class CharacterBible(BaseModel):
    """Generated once per book. Anchors character appearance across all page images."""
    art_style: str                  # e.g. "soft watercolor, children's book illustration"
    style_keywords: List[str]       # e.g. ["watercolor", "pastel", "storybook"]
    seed: int                       # fixed seed for style consistency (always 42)
    characters: List[CharacterDescription]


class ImageGenerationPrompt(BaseModel):
    page_number: int
    t2i_prompt: str                 # full assembled prompt for FLUX / IP-Adapter
