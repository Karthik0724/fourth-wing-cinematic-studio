from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SceneCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    scene_number: int = Field(ge=1)
    summary: str | None = None
    location: str | None = Field(default=None, max_length=200)
    mood: str | None = Field(default=None, max_length=100)

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Scene title cannot be blank.")
        return value.strip()


class SceneUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    scene_number: int | None = Field(default=None, ge=1)
    summary: str | None = None
    location: str | None = Field(default=None, max_length=200)
    mood: str | None = Field(default=None, max_length=100)

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Scene title cannot be blank.")
        return value.strip() if value is not None else None


class SceneRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    chapter_id: UUID
    title: str
    scene_number: int
    summary: str | None
    location: str | None
    mood: str | None
    created_at: datetime
    updated_at: datetime
