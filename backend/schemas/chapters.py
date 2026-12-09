from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ChapterCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    chapter_number: int = Field(ge=1)
    summary: str | None = None


class ChapterUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    chapter_number: int | None = Field(default=None, ge=1)
    summary: str | None = None


class ChapterRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    project_id: UUID
    title: str
    chapter_number: int
    summary: str | None
    created_at: datetime
    updated_at: datetime
