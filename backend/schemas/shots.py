from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ShotCreate(BaseModel):
    shot_number: int = Field(ge=1)
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    shot_type: str | None = Field(default=None, max_length=80)
    camera_angle: str | None = Field(default=None, max_length=80)
    camera_movement: str | None = Field(default=None, max_length=80)
    composition: str | None = None
    duration_seconds: float | None = Field(default=None, gt=0, le=3600)
    focal_length_mm: float | None = Field(default=None, gt=0, le=1000)
    lens_notes: str | None = None

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Shot title cannot be blank.")
        return value.strip()


class ShotUpdate(BaseModel):
    shot_number: int | None = Field(default=None, ge=1)
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    shot_type: str | None = Field(default=None, max_length=80)
    camera_angle: str | None = Field(default=None, max_length=80)
    camera_movement: str | None = Field(default=None, max_length=80)
    composition: str | None = None
    duration_seconds: float | None = Field(default=None, gt=0, le=3600)
    focal_length_mm: float | None = Field(default=None, gt=0, le=1000)
    lens_notes: str | None = None

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Shot title cannot be blank.")
        return value.strip() if value is not None else None


class ShotRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    scene_id: UUID
    shot_number: int
    title: str
    description: str | None
    shot_type: str | None
    camera_angle: str | None
    camera_movement: str | None
    composition: str | None
    duration_seconds: float | None
    focal_length_mm: float | None
    lens_notes: str | None
    created_at: datetime
    updated_at: datetime
